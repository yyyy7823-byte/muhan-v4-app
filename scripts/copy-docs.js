#!/usr/bin/env node
/* docs/ 폴더를 Capacitor 웹 루트(www/)로 복사한다. Node 내장 모듈만 사용. */
const fs = require("fs");
const path = require("path");

const root = path.resolve(__dirname, "..");
const src = path.join(root, "docs");
const dest = path.join(root, "www");

function copyDir(from, to) {
  fs.mkdirSync(to, { recursive: true });
  for (const entry of fs.readdirSync(from, { withFileTypes: true })) {
    const s = path.join(from, entry.name);
    const d = path.join(to, entry.name);
    if (entry.isDirectory()) copyDir(s, d);
    else fs.copyFileSync(s, d);
  }
}

fs.rmSync(dest, { recursive: true, force: true });
copyDir(src, dest);
console.log("docs/ -> www/ 복사 완료");
