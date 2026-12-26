#!/usr/bin/env python3
# files.json + 실제 files 폴더를 읽어 sitemap.xml 을 다시 만든다.
# 사용법: python3 gen_sitemap.py  (저장소 최상위에서 실행)
import json, os, re, datetime
from urllib.parse import quote

BASE = "https://safetyplum.github.io/"
ROOT = os.path.dirname(os.path.abspath(__file__))

PAGES = [("", "daily", "1.0"), ("catalogue.html", "daily", "0.9"), ("board.html", "weekly", "0.6")]

def iso(d):
    m = re.match(r"(\d{4})-(\d{2})-(\d{2})", str(d or ""))
    return m.group(0) if m else None

def ftime(p):
    return datetime.date.fromtimestamp(os.path.getmtime(p)).isoformat()

urls, seen = [], set()

def add(loc, lastmod, freq, pri):
    if loc in seen: return
    seen.add(loc)
    urls.append((loc, lastmod, freq, pri))

today = datetime.date.today().isoformat()
for path, freq, pri in PAGES:
    if path and not os.path.exists(os.path.join(ROOT, path)): continue
    add(BASE + path, today, freq, pri)

for t in sorted(os.listdir(os.path.join(ROOT, "tools"))) if os.path.isdir(os.path.join(ROOT, "tools")) else []:
    if t.endswith(".html"):
        add(BASE + "tools/" + quote(t), ftime(os.path.join(ROOT, "tools", t)), "monthly", "0.8")

dates = {}
try:
    for it in json.load(open(os.path.join(ROOT, "files.json"), encoding="utf-8")):
        f = it.get("file") or ""
        if f.startswith("files/"):
            dates[os.path.basename(f)] = iso(it.get("date"))
except Exception as e:
    print("files.json 읽기 실패:", e)

fdir = os.path.join(ROOT, "files")
for name in sorted(os.listdir(fdir), reverse=True):
    p = os.path.join(fdir, name)
    if not os.path.isfile(p) or name.startswith("."): continue
    add(BASE + "files/" + quote(name), dates.get(name) or ftime(p), "monthly", "0.7")

out = ['<?xml version="1.0" encoding="UTF-8"?>',
       '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
for loc, lastmod, freq, pri in urls:
    out.append(f"  <url><loc>{loc}</loc><lastmod>{lastmod}</lastmod>"
               f"<changefreq>{freq}</changefreq><priority>{pri}</priority></url>")
out.append("</urlset>")
open(os.path.join(ROOT, "sitemap.xml"), "w", encoding="utf-8").write("\n".join(out) + "\n")
print(f"sitemap.xml 생성 완료 — 주소 {len(urls)}건")
