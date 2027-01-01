#!/usr/bin/env python3
"""최신 종가 스냅샷(docs/quotes.json)을 만드는 스크립트.

- Yahoo Finance chart API(무료, 키 불필요)에서 일별 종가를 가져와
  PWA와 같은 도메인에서 CORS 없이 읽을 수 있는 quotes.json으로 저장한다.
- GitHub Actions(deploy-pages.yml / build-apk.yml)에서 배포 직전에 실행된다.
- 표준 라이브러리만 사용한다.

종목을 바꾸려면 아래 SYMBOLS를 고치거나 환경변수 MUHAN_SYMBOLS="TQQQ,SOXL"로 넘긴다.
"""
import json
import os
import sys
import tempfile
import time
import urllib.request
from datetime import datetime, timedelta, timezone

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT_PATH = os.path.join(ROOT, "docs", "quotes.json")
DEFAULT_SYMBOLS = ["TQQQ", "SOXL", "UPRO"]
HEADERS = {"User-Agent": "Mozilla/5.0 (compatible; MuhanV4Quotes/1.0)"}
ET_OFFSET = timedelta(hours=-5)  # 앱(app.py)과 같은 표시용 날짜 기준
HOSTS = ["https://query1.finance.yahoo.com", "https://query2.finance.yahoo.com"]


def calc_rsi14(closes):
    if len(closes) < 15:
        return None
    gains = []
    losses = []
    for i in range(1, len(closes)):
        diff = closes[i] - closes[i - 1]
        gains.append(diff if diff > 0 else 0.0)
        losses.append(-diff if diff < 0 else 0.0)
    avg_gain = sum(gains[:14]) / 14.0
    avg_loss = sum(losses[:14]) / 14.0
    for i in range(14, len(gains)):
        avg_gain = (avg_gain * 13.0 + gains[i]) / 14.0
        avg_loss = (avg_loss * 13.0 + losses[i]) / 14.0
    if avg_loss == 0:
        return 100.0
    rs = avg_gain / avg_loss
    return round(100.0 - (100.0 / (1.0 + rs)), 1)


def fetch_chart(symbol):
    last_err = "unknown"
    for host in HOSTS:
        url = "%s/v8/finance/chart/%s?range=3mo&interval=1d" % (host, symbol)
        try:
            req = urllib.request.Request(url, headers=HEADERS)
            with urllib.request.urlopen(req, timeout=12) as res:
                if res.status != 200:
                    last_err = "http_%d" % res.status
                    continue
                return json.loads(res.read().decode("utf-8"))
        except Exception as exc:  # noqa: BLE001
            last_err = str(exc)[:80]
    raise RuntimeError(last_err)


def parse_quote(symbol, data):
    result = data["chart"]["result"][0]
    meta = result.get("meta", {})
    timestamps = result.get("timestamp", []) or []
    raw_closes = (result.get("indicators", {}).get("quote", [{}])[0].get("close") or [])

    series = []
    for t, c in zip(timestamps, raw_closes):
        if c is None:
            continue
        dt = datetime.fromtimestamp(t, tz=timezone.utc) + ET_OFFSET
        series.append({"date": dt.strftime("%Y-%m-%d"), "close": round(float(c), 4)})
    if not series:
        raise RuntimeError("empty_series")

    price = meta.get("regularMarketPrice")
    if price is None:
        price = series[-1]["close"]
    price = round(float(price), 2)

    market_ts = meta.get("regularMarketTime")
    if market_ts:
        market_date = (datetime.fromtimestamp(market_ts, tz=timezone.utc) + ET_OFFSET).strftime("%Y-%m-%d")
    else:
        market_date = series[-1]["date"]

    if len(series) >= 2 and series[-1]["date"] == market_date:
        prev_close = round(series[-2]["close"], 2)
    elif series[-1]["date"] != market_date:
        prev_close = round(series[-1]["close"], 2)
    else:
        prev_close = round(float(meta.get("previousClose") or meta.get("chartPreviousClose") or price), 2)

    change = round(price - prev_close, 2)
    change_pct = round((change / prev_close) * 100.0, 2) if prev_close else 0.0
    close_vals = [x["close"] for x in series]
    last5 = close_vals[-5:]
    avg5 = round(sum(last5) / len(last5), 2)

    return {
        "ok": True,
        "symbol": symbol,
        "price": price,
        "prev_close": prev_close,
        "change": change,
        "change_pct": change_pct,
        "currency": meta.get("currency", "USD"),
        "market_date": market_date,
        "avg5": avg5,
        "rsi14": calc_rsi14(close_vals),
        "closes": [{"date": x["date"], "close": round(x["close"], 2)} for x in series[-10:]],
    }


def main():
    env_symbols = os.environ.get("MUHAN_SYMBOLS", "").strip()
    symbols = [s.strip().upper() for s in env_symbols.split(",") if s.strip()] if env_symbols else DEFAULT_SYMBOLS

    quotes = {}
    now = int(time.time())
    for sym in symbols:
        try:
            q = parse_quote(sym, fetch_chart(sym))
            q["fetched_at"] = now
            quotes[sym] = q
            print("%s: $%.2f (%s)" % (sym, q["price"], q["market_date"]))
        except Exception as exc:  # noqa: BLE001
            print("skip %s: %s" % (sym, exc), file=sys.stderr)

    if not quotes:
        print("종가를 하나도 가져오지 못했습니다.", file=sys.stderr)
        return 1

    payload = {
        "generated_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "source": "Yahoo Finance chart API",
        "quotes": quotes,
    }
    os.makedirs(os.path.dirname(OUT_PATH), exist_ok=True)
    fd, tmp = tempfile.mkstemp(prefix="quotes-", suffix=".json", dir=os.path.dirname(OUT_PATH))
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            json.dump(payload, f, ensure_ascii=False, separators=(",", ":"))
        os.chmod(tmp, 0o644)
        os.replace(tmp, OUT_PATH)
    finally:
        if os.path.exists(tmp):
            os.remove(tmp)
    print("wrote %s (%d symbols)" % (OUT_PATH, len(quotes)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
