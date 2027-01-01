# 무한매수법 V4 — 독립 PWA · Android 앱

무한매수법 4.0 계산기(현재 T값·주문표·하방 LOC 사다리·거래내역·차트·시뮬레이션)를 **내 GitHub 저장소 하나만으로**
PWA(웹앱)와 설치형 Android APK로 쓰도록 만든 프로젝트입니다.

- 사이트 주소(이 저장소를 올리면): `https://<내-GitHub-아이디>.github.io/<저장소-이름>/`
- **개인 거래 데이터는 저장소에 전혀 들어 있지 않습니다.** 기본 상태는 빈 기록(T = 0, 거래 0건)이고,
  휴대폰에서 불러온 CSV·추가한 기록·백업은 **그 기기의 브라우저 저장소(localStorage)** 에만 저장됩니다.
- 인터넷이 없어도 계산·주문표·거래기록·분석·CSV/JSON은 100% 동작합니다.

---

## ① 가장 빠른 설치 — GitHub Pages PWA (10초)

1. 이 폴더의 내용을 저장소 `main` 브랜치에 push 합니다.
2. GitHub 저장소 → **Settings → Pages → Build and deployment → Source** 를 **GitHub Actions** 로 한 번만 바꿉니다.
   (무료 계정은 **Public 저장소**여야 Pages·Actions를 무료로 쓸 수 있습니다. 이 프로젝트는 공개돼도 안전하도록 개인 데이터를 담지 않았습니다.)
3. **Actions** 탭에서 `Deploy PWA to GitHub Pages` 워크플로가 초록불이 되면
   `https://<아이디>.github.io/<저장소>/` 에 접속합니다.
4. 휴대폰 Chrome에서 주소를 연 뒤 메뉴 → **앱 설치 / 홈 화면에 추가** 를 누르면
   아이콘(`V4` + 진행바)이 생기고 전체 화면 앱처럼 열립니다. 오프라인에서도 실행됩니다.

> `deploy-pages.yml` 은 push 때마다, 그리고 매시간 15분(UTC)마다 자동 실행되어 최신 종가 스냅샷(`quotes.json`)을 갱신합니다.

## ② Android 설치 파일(APK) 내려받기

1. GitHub 저장소 → **Actions → Build Android APK** → 최근 성공한 실행을 엽니다.
   (push 할 때 자동으로 돌고, **Run workflow** 버튼으로 직접 실행할 수도 있습니다.)
2. 페이지 아래 **Artifacts** 에서 `muhan-v4-apk` 를 내려받아 압축을 풉니다.
   → 안에 **`무한매수법-v4.apk`** 파일이 있습니다.
3. 휴대폰으로 옮겨 설치합니다. (출처를 알 수 없는 앱 설치 허용이 필요할 수 있습니다.)
   - 이 APK는 **디버그 서명(debug)** 빌드입니다. 개인 설치·업데이트에는 문제없지만
     Play 스토어 배포용은 아니며, 나중에 `keystore`를 만들어 release 서명으로 바꿀 수 있습니다.
   - 앱 이름: **무한매수법 V4**, 패키지: `com.muhanv4.app`, 아이콘·스플래시도 이 저장소의 디자인이 들어갑니다.
   - APK 안에서는 CSV/JSON 내보내기 시 파일 저장 대신 **텍스트 복사 시트**가 열립니다(아래 ⑤ 참고).

## ③ 기존 CSV 불러오기 (핵심)

1. 앱에서 **거래내역 탭 → `CSV 가져오기`** 버튼을 누르고
   기존에 쓰던 `muhan4-<종목>_<분할>분할-…-거래내역.csv` 파일을 고릅니다.
   - 기존 사이트 CSV의 12열 형식(`세션, 사이클, 날짜, 종목, 분할, 유형, 매수가, 매수수량, 매도가, 매도수량, T값, 통화`)과
     이전 미니앱의 7열 형식(`날짜, 유형, 매수가, 매수수량, 매도가, 매도수량, T값`)을 **둘 다** 읽습니다.
   - 종목·분할 값(TQQQ, 20 등)도 CSV에서 자동으로 맞춰지고, 마지막 줄의 T값이 현재 T값이 됩니다.
   - **불러온 뒤에는 이 기기 안에만 저장**되고, 앱을 껐다 켜도 유지됩니다.
2. CSV의 첫 기록이 사이클 중간부터 시작한다면(예: 첫 줄이 T=2.5), 그 직전에 이미 갖고 있던 물량·현금이 CSV에 없습니다.
   이때는 **설정(⚙) → 초기 잔고**에 *초기 보유 수량 · 초기 평단 · 초기 잔금 · 초기 실현손익*을 넣고 저장하면
   실제 계좌와 같은 평단·잔금·수익으로 맞춰집니다. (모르면 비워 두세요.)
3. 직접 기록을 추가하려면 오른쪽 아래 **`+ 오늘 기록`** → 날짜·유형·단가·수량·T값을 넣고 저장합니다.
   거래내역 목록의 `✕` 로 잘못 넣은 기록을 지울 수 있습니다.

## ④ 종가(현재가) 가져오기

PWA에는 서버가 없으므로, 앱은 아래 순서로 **동시에** 시도해 가장 먼저 성공한 값을 씁니다. (모두 실패하면 6초 안에 종료)

1. Yahoo Finance 차트 API 직접 요청 (`query1`, `query2`)
2. 공개 리더 프록시 `r.jina.ai` 경유
3. 공개 CORS 프록시 몇 곳 경유 (`allorigins`, `codetabs`, `corsproxy.io`, `cors.workers.dev`)
4. 같은 사이트의 **`quotes.json` 스냅샷** — GitHub Actions가 매시간 갱신 (기본: TQQQ, SOXL, UPRO)

- 성공하면 최근 종가·전일 대비·5일 평균·RSI-14·최근 10거래일 종가 차트가 자동으로 채워집니다.
- 모두 실패하면 종가 카드의 입력칸에 **최근 종가를 직접 입력 → `종가 적용`** 을 누르세요. 입력값은 기기에 저장됩니다.
  (`설정 → 수동 종가 덮어쓰기` 에서도 됩니다. `자동 복귀` 를 누르면 다시 자동 조회로 돌아갑니다.)
- 마지막으로 성공한 종가는 기기에 캐시되어, 오프라인에서도 "저장된 종가"로 표시됩니다.
- 다른 종목을 자주 본다면 `scripts/update_quotes.py` 의 `SYMBOLS`(또는 저장소 변수/환경변수 `MUHAN_SYMBOLS`)에 추가하세요.

## ⑤ 백업 · 복원 · 내보내기

- **설정 → JSON 백업 저장 / JSON 백업 복원**: 설정 + 거래내역 전체를 한 파일로 보관/복원합니다. 기기를 바꿀 때 꼭 백업하세요.
- **거래내역 → CSV 내보내기**: 기존 사이트와 같은 12열 CSV로 저장합니다(다른 곳에서도 다시 불러올 수 있음).
- 브라우저(PWA)에서는 파일이 바로 내려받아집니다.
- **APK(WebView)에서는** 파일 다운로드 대신 내용을 담은 시트가 열립니다 → **`전체 복사`** 후 메모·이메일 등에 붙여넣어 보관하고,
  복원은 같은 시트/파일에 담긴 JSON·CSV 내용을 파일로 저장해 `JSON 백업 복원`/`CSV 가져오기`로 선택하면 됩니다.
- **설정 → 전체 초기화**: 이 앱이 이 기기에 저장한 모든 값(기록·설정·종가 캐시)을 지웁니다.

> ⚠️ 브라우저 저장소를 지우거나 시크릿 모드로 열면 기록이 사라집니다. 정기적으로 JSON 백업을 받아 두세요.

---

## 저장소 구조

```
docs/                          GitHub Pages에 그대로 배포되는 정적 PWA
  index.html                   앱 본체 (단일 파일, CSS/JS 내장)
  manifest.webmanifest         앱 이름 "무한매수법 V4", standalone, 아이콘 192/512
  sw.js                        오프라인 캐시 서비스워커
  icon-192.png, icon-512.png   PWA 아이콘 (maskable 겸용)
scripts/
  update_quotes.py             Yahoo → docs/quotes.json 스냅샷 생성 (표준 라이브러리만)
  copy-docs.js                 docs/ → www/ 복사 (Capacitor 웹 루트)
  make_icons.py                아이콘·스플래시 재생성 (Pillow + numpy, 선택)
android-assets/                Capacitor Android 템플릿에 덮어쓸 런처 아이콘·스플래시·배경색
.github/workflows/
  deploy-pages.yml             GitHub Pages 자동 배포 (+ 매시간 종가 스냅샷 갱신)
  build-apk.yml                Capacitor + Gradle로 debug APK 빌드 → Artifact `muhan-v4-apk`
package.json                   @capacitor/core·cli·android 7.6.11 (버전 고정)
capacitor.config.json          appId com.muhanv4.app, appName 무한매수법 V4, webDir www
```

## 빌드 메모

- **버전 고정**: Capacitor `7.6.11` (Android compileSdk 35, Gradle 8.11.1, AGP 8.7.2, **JDK 21**, Node 20+ 필요).
  `build-apk.yml` 은 Node 22 · Temurin JDK 21 · Android SDK 35로 빌드합니다.
- 빌드 중 만들어지는 `node_modules/`, `android/`, `www/`, `docs/quotes.json` 은 `.gitignore` 로 제외됩니다.
- 아이콘을 바꾸려면 `scripts/make_icons.py` 를 고친 뒤 `python3 scripts/make_icons.py` 를 실행하고 커밋합니다.
- 앱 버전은 `docs/index.html` 의 `APP_VERSION`, `docs/sw.js` 의 `VERSION`, `package.json` 의 `version` 을 함께 올려 주세요.

## 참고 · 주의

- 이 앱은 **계산·기록 보조 도구**입니다. 주문을 자동으로 넣지 않으며, 투자 판단과 손익의 책임은 사용자에게 있습니다.
- 종가 자동 조회는 Yahoo Finance와 공개 프록시에 의존하므로, 외부 서비스 상황에 따라 일시적으로 실패할 수 있습니다.
  그때는 수동 종가 입력을 쓰세요.
- 무한매수법 V4.0의 계산식(별%·별지점, 1회 매수금 = 잔금 ÷ (분할 − T), 큰수 LOC 상한, 리버스모드 등)은
  기존 `mini-apps/muhan-v4` 미니앱의 로직을 그대로 옮긴 것입니다.
