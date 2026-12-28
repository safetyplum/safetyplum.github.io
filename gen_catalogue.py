#!/usr/bin/env python3
# files.json 을 읽어 catalogue.html(검색엔진용 전체 자료목록)을 다시 만든다.
import json, os, html, datetime
from urllib.parse import quote

BASE = "https://safetyplum.github.io/"
ROOT = os.path.dirname(os.path.abspath(__file__))
items = json.load(open(os.path.join(ROOT, "files.json"), encoding="utf-8"))

HEAD_PATH = os.path.join(ROOT, "catalogue.html")
head = open(HEAD_PATH, encoding="utf-8").read().split("</head>")[0] + "</head>"

def url_of(it):
    f = it.get("file")
    if f:
        d, _, n = f.rpartition("/")
        return BASE + (d + "/" if d else "") + quote(n)
    l = (it.get("link") or "").strip()
    if l.startswith("http"):
        return l
    if l:
        return BASE + l
    return None

groups, order = {}, []
for it in items:
    c = (it.get("category") or "기타").strip()
    if c not in order: order.append(c); groups[c] = []
    groups[c].append(it)

def key(it): return str(it.get("date") or "")

out = [head, "<body>",
       f'<h1>세이프티플럼 AI 안전관리자 자료실 — 전체 자료목록</h1>',
       f'<p>전체 {len(items)}건 (갱신 {datetime.date.today().isoformat()}). '
       f'자료실 첫 화면은 <a href="/">safetyplum.github.io</a> 입니다.</p>']

for c in order:
    g = sorted(groups[c], key=key, reverse=True)
    out.append(f"<h2>{html.escape(c)} ({len(g)}건)</h2><ul>")
    for it in g:
        u = url_of(it)
        t = html.escape(it.get("title") or "")
        meta = " · ".join(x for x in [it.get("date"), it.get("industry"), it.get("type"), it.get("no")] if x)
        desc = html.escape(it.get("desc") or "")
        link = f'<a href="{html.escape(u)}">{t}</a>' if u else t
        ex = ""
        for x in (it.get("extra") or []):
            xf = x.get("file") or ""
            if xf:
                dd, _, nn = xf.rpartition("/")
                xu = BASE + (dd + "/" if dd else "") + quote(nn)
                ex += f' · <a href="{html.escape(xu)}">{html.escape(x.get("label") or "다운로드")}</a>'
        out.append(f'<li>{link}{ex} <span class="meta">({html.escape(meta)})</span>'
                   + (f"<br>{desc}" if desc else "") + "</li>")
    out.append("</ul>")

out.append('<script data-goatcounter="https://safetyplum.goatcounter.com/count" async src="//gc.zgo.at/count.js"></script>')
out.append("</body></html>")
open(os.path.join(ROOT, "catalogue.html"), "w", encoding="utf-8").write("\n".join(out) + "\n")
print(f"catalogue.html 생성 완료 — {len(items)}건 / 분류 {len(order)}개")
