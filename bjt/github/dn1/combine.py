import collections
import csv
import html
import json
import subprocess
import sys

from base import archive, data, groups, out, show, source, wp
from paths import STUDY
from refine import choices, here, problems

subprocess.run(
    [sys.executable, str(here / "evaluate.py"), archive, source, str(out)], check=True
)
dec = {
    (int(n), int(k)): (int(x) if x != "-" else None, status, note)
    for n, k, x, status, note in (
        l.split() for l in (STUDY / "decisions.tsv").read_text().splitlines()
    )
}
report = [
    ["段号", "行后", "程序建议偏移", "模型选词序号", "模型偏移", "类型", "判定", "依据"]
]
stats = collections.Counter()
new = {}
for n, i, j, a, b, t, words, pred in problems():
    for k, p in enumerate(pred, i + 1):
        x, status, note = dec[n, k]
        offset = a + words[x - 1] if x else None
        if x:
            assert 0 < x < len(words) and t[words[x - 1] - 1].isspace()
        kind = "punct" if offset in data[n][1] else "space" if x else "none"
        new[n, k] = offset
        report.append([n, k, a + p, x, offset, kind, status, note])
        stats[status + "_" + kind] += 1
        stats[status + "_same_dp"] += int(a + p == offset)
assert set(new) == set(dec) and len(dec) == 27
rows = [
    [
        "mode",
        "paragraph",
        "first_row",
        "last_row",
        "word_start",
        "word_end",
        "start",
        "end_exclusive",
        "source_slices",
        "status",
    ]
]
view = [
    "<meta charset=utf-8><style>table{width:100%;table-layout:fixed}td{white-space:pre-wrap;vertical-align:top;border:1px solid grey}body{font:17px/1.6 sans-serif} .review{background:#ffe4be}</style>"
]
refs = {
    (int(r["paragraph"]), int(r["after_row"])): int(r["reference_offset"])
    for r in csv.DictReader((out / "boundaries.csv").open())
    if r["reference_offset"]
}
for n, (s, cuts, orig) in data.items():
    cells = [
        ["<td>" + str(i + 1) + " " + html.escape(show(r["content"])) + "</td>"]
        for i, r in enumerate(wp[n])
    ]
    view.append(
        f"<h2>§{n}</h2><table><tr><th>WikiPali</th><th>保守</th><th>探索</th></tr>"
    )
    for mode in ["safe", "trial"]:
        edges = [(0, 0)]
        for k, x in enumerate(choices.get(n, []), 1):
            if x != "-":
                p = cuts[int(x) - 1]
            else:
                p = new[n, k] if mode == "trial" or dec[n, k][1] == "keep" else None
            if (n, k) in refs:
                assert p == refs[n, k]
                stats[mode + "_ref"] += 1
            if p:
                edges.append((k, p))
        edges.append((len(orig), len(s)))
        pieces = []
        for (i, a), (j, b) in zip(edges, edges[1:]):
            piece = ""
            pos = 0
            spans = []
            for key, _, _, si, _ in groups[n]:
                l, r = max(0, a - pos), min(len(si), b - pos)
                if l < r:
                    piece += si[l:r]
                    spans.append(f"{key}:{l}:{r}")
                pos += len(si)
            assert piece.strip() and piece == s[a:b]
            pieces.append(piece)
            flag = (
                "review"
                if j - i > 1
                or any(dec.get((n, k), (0, "", 0))[1] == "check" for k in (i, j))
                else "candidate"
            )
            stats[mode + ("_one" if j - i == 1 else "_groups")] += 1
            rows.append(
                [
                    mode,
                    n,
                    i + 1,
                    j,
                    wp[n][i]["word_start"],
                    wp[n][j - 1]["word_end"],
                    a,
                    b,
                    "|".join(spans),
                    flag,
                ]
            )
            cells[i].append(
                f'<td class="{flag}" rowspan="{j - i}">' + html.escape(piece) + "</td>"
            )
        assert "".join(pieces).encode() == s.encode()
    view.extend("<tr>" + "".join(row) + "</tr>" for row in cells)
    view.append("</table>")
(out / "combined.html").write_text("\n".join(view))
for name, records in [("decisions", report), ("combined", rows)]:
    with (out / (name + ".csv")).open("w", encoding="utf-8-sig", newline="") as f:
        csv.writer(f).writerows(records)
(out / "combined.json").write_text(json.dumps(stats, indent=2))
print(stats)
