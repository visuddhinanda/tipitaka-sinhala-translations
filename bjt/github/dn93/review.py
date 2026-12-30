"""Generate an offline bilingual review from the two local snapshots."""

import collections
import csv
import json
import re
from bisect import bisect_right

from paths import WORK
from source import B, E, O, W, idx


def load(n):
    return json.load(open(WORK / (n + ".json")))


mapping = load("map")
audit = [
    [
        "DN",
        "row0",
        "end_exclusive",
        "paragraph",
        "word_start",
        "last_paragraph",
        "last_word_end",
        "kind",
        "source_chars",
        "source_first",
        "source_last",
    ]
]
rows = []
for u, x, y, v, mode in mapping:
    if mode == "merged":
        continue
    first = W[u]
    last = W[v - 1] if v else first
    dn = bisect_right(idx, u)
    if x is None:
        kind = "empty"
    elif first["paragraph"] != last["paragraph"]:
        kind = "cross"
    elif y - x >= 2000:
        kind = "long"
    elif v - u > 1:
        kind = "merged"
    else:
        kind = "single"
    origin = ""
    if x is not None:
        start = ":".join(map(str, E[bisect_right(O, x) - 1]))
        end = ":".join(map(str, E[bisect_right(O, y - 1) - 1]))
        origin = f"{start} → {end} · [{x}, {y})"
    if kind != "single":
        audit.append(
            [
                dn,
                u,
                v or u + 1,
                first["paragraph"],
                first["word_start"],
                last["paragraph"],
                last["word_end"],
                kind,
                0 if x is None else y - x,
                start if origin else "",
                end if origin else "",
            ]
        )
    target = W[u : v or u + 1]
    raw = [
        re.sub(r"<code>.*?</code>|<[^>]*>", "", r["content"]).strip() for r in target
    ]
    rows.append(
        [
            dn,
            u,
            kind,
            origin,
            [
                [f"{r['paragraph']}:{r['word_start']}–{r['word_end']}", s]
                for r, s in zip(target, raw)
            ],
            B[x:y] if x is not None else "",
        ]
    )
with open(WORK / "review.csv", "w", newline="") as f:
    csv.writer(f).writerows(audit)
template = """<!doctype html><html lang=zh><meta charset=utf-8><title>DN 1–13 对齐复核</title>
<style>body{font:16px/1.7 system-ui;margin:0 auto;color:#26352f;max-width:1200px;padding:0 3%}h1{font-size:24px}nav{background:white;padding:12px 0;position:sticky;top:0;border-bottom:2px solid #235744}select,input{padding:.4rem;font-size:16px}header{background:#ecf3ef;padding:.4rem 1rem;font-size:14px}section{display:grid;grid-template-columns:1fr 1fr;gap:20px;overflow-wrap:anywhere}article{padding:12px 0}p{margin:.6em 0}small{color:#466e62;margin-right:1em}aside{white-space:pre-wrap;margin-top:.5em}@media(max-width:700px){section{display:block}}</style>
<h1>长部第一册 · 巴僧对齐复核</h1><p>WikiPali 93 · Buddha Jayanti Tripitaka · <a href="https://tipitaka.lk">Tipitaka.lk</a> dbc3a84 · <a href="https://creativecommons.org/licenses/by-nd/4.0/">CC BY-ND 4.0</a> · 本地快照</p>
<nav><select id="dn"></select> <select id="kind"><option value="">全部</option><option value="cross">跨段合并</option><option value="long">长条目</option><option value="merged">段内合并</option><option value="empty">无独立译文</option><option value="single">单句</option></select> <input type=search id="query" placeholder="段号或经文检索"> <small id="count"></small></nav><main></main>
<script>
const rows=DATA;
const get=id=>document.getElementById(id), dn=get('dn'),kind=get('kind'),q=get('query'),main=document.querySelector('main');
for(let i=0;i<=13;i++)dn.add(new Option(i?'DN '+i:'全册',String(i)));
dn.value='1';
function add(parent,tag,text){let el=document.createElement(tag);el.textContent=text||'';parent.append(el);return el}
function render(){main.replaceChildren();let total=0;
 for(const [s,u,t,o,p,b] of rows){
 if(+dn.value&&s!=+dn.value||kind.value&&t!=kind.value)continue;
 if(q.value&&!b.includes(q.value)&&!p.some(([a,x])=>a.startsWith(q.value+':')||x.includes(q.value)))continue;
 total++;
 let el=add(main,'article');add(el,'header','DN '+s+' · #'+u+' · '+Array.from(kind.options).find(x=>x.value==t).text+' · '+o);
 let panel=add(el,'section'),col=add(panel,'div');
 for(let [a,x]of p){let line=add(col,'p');add(line,'small',a);line.append(x)}
 add(panel,'aside',b).lang='si';
 }get('count').textContent=total+' 组'}
for(let el of [dn,kind,q])el.oninput=render;render()</script></html>"""
(WORK / "review.html").write_text(
    template.replace(
        "DATA", json.dumps(rows, ensure_ascii=False).replace("<", r"\u003c")
    )
)
print(len(rows), collections.Counter(r[7] for r in audit[1:]))
