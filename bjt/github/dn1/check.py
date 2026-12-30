"""Validate source offsets and destination coordinates without writing to WikiPali."""

import collections
import csv
import html
import json
import re
import sys
import zipfile
from pathlib import Path

archive, source, out = sys.argv[1:]
out = Path(out)
with zipfile.ZipFile(archive) as z:
    pages = json.loads(z.read("tipitaka.lk-master/public/static/text/dn-1.json"))[
        "pages"
    ]
wp = {r["id"]: r for r in json.loads(Path(source).read_text())}
spans = collections.defaultdict(list)
seen = set()
doc = [
    """<!doctype html><meta charset="utf-8"><title>DN 1 · 本地复核</title>
<style>body{margin:auto;max-width:1060px;padding:2em;font:16px/1.75 system-ui}article{border-top:1px solid #ccc;padding:1em 0}section{display:grid;grid-template-columns:1fr 1fr;gap:2em;white-space:pre-wrap}b{color:#165948}code{display:none}@media(max-width:700px){section{display:block}}</style>
<h1>《梵网经》逐句候选 · 仅供本地复核</h1><p>左列 WikiPali VRI（隐去页码标签），右列 Buddha Jayanti Tripitaka 僧文原片段。下方可展开源巴利条目。分数仅衡量巴利文字串相似度。所有候选均待审核。</p>"""
]
for row in csv.DictReader((out / "candidates.csv").open(encoding="utf-8-sig")):
    coord = tuple(int(row[k]) for k in ("book", "paragraph", "word_start", "word_end"))
    r = wp[row["wiki_id"]]
    assert coord == tuple(r[k] for k in ("book", "paragraph", "word_start", "word_end"))
    assert coord not in seen
    seen.add(coord)
    pi, ei, a, b = [
        int(row[k]) for k in ("page_index", "entry_index", "si_start", "si_end")
    ]
    assert pages[pi]["pageNum"] == int(row["pageNum"])
    src = pages[pi]["sinh"]["entries"][ei]["text"]
    assert 0 <= a < b <= len(src) and src[a:b].strip()
    spans[pi, ei].append((a, b))
    t = html.unescape(re.sub("<code>.*?</code>|<[^>]*>", "", r["content"]))
    pali = pages[pi]["pali"]["entries"][ei]["text"]
    doc.append(
        f"""<article><b>{coord[0]}-{coord[1]}-{coord[2]}-{coord[3]}</b> · 源页 {row["pageNum"]} · 条目 {ei} · [{a},{b}) · {row["pali_similarity"]}<section><p>{html.escape(t)}</p><p lang="si">{html.escape(src[a:b])}</p></section><details><summary>源巴利条目</summary>{html.escape(pali)}</details></article>"""
    )
for (p, i), ranges in spans.items():
    s = pages[p]["sinh"]["entries"][i]["text"]
    assert "".join(s[a:b] for a, b in ranges) == s
print("Unique coordinates:", len(seen), "Lossless source entries:", len(spans))
(out / "local-review.html").write_text("\n".join(doc), encoding="utf-8")
