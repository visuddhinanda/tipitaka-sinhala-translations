import collections
import csv
import hashlib
import html
import json
from pathlib import Path

from base import archive, data, groups, out, ratio, roman, show, wp
from dp import dp
from paths import STUDY

if (
    hashlib.sha256(Path(archive).read_bytes()).hexdigest()
    != "caf1db837c4dd1aee1c0045959babb9a3e841be0e5a9b4bbf23aeae4ad4e7655"
    or hashlib.sha256(json.dumps(wp, sort_keys=True).encode()).hexdigest()
    != "cdaa631b369356e5f3fcf672f08e46c2a11810d62f6e6c227f4043e93bdcdedc"
):
    raise ValueError("Input changed. Recheck choices against the new fragments.")
choices = {
    int(k): [int(i) if i != "-" else None for i in v]
    for k, *v in (l.split() for l in (STUDY / "choices").open())
}
assert choices.keys() == {n for n, v in data.items() if len(v[2]) > 1}
stat = collections.Counter()
bounds = [
    [
        "paragraph",
        "after_row",
        "dp_fragment",
        "hybrid_fragment",
        "dp_offset",
        "hybrid_offset",
        "reference_offset",
        "result",
        "space_fragment",
        "space_offset",
    ]
]
spans = [
    [
        "method",
        "paragraph",
        "first_row",
        "last_row",
        "word_start",
        "word_end",
        "offset",
        "end_exclusive",
        "source_slices",
        "status",
    ]
]
review = [
    "<meta charset=utf-8><style>body{font:17px/1.65 sans-serif}table{width:100%;table-layout:fixed}td,th{vertical-align:top;border:1px solid #bbb;white-space:pre-wrap}mark{background:#ffe1bc}</style><h1>DN 1 丨候选对齐</h1>"
]
for n, (s, cuts, orig) in data.items():
    h = choices.get(n, [])
    d = dp(s, cuts, orig)
    control = dp(s, cuts, orig, bonus=4)
    assert d is not None and len(d) == len(h) == len(orig) - 1
    stat["rows"] += len(orig)
    stat["multi" if h else "single"] += 1
    g = groups[n]
    refs = {}
    for j in range(1, len(g)) if h else []:
        a = "".join(roman(t[2]) for t in g[:j])
        b = "".join(roman(t[2]) for t in g[j:])
        scores = [
            min(ratio(a, "".join(orig[:i])), ratio(b, "".join(orig[i:])))
            for i in range(1, len(orig))
        ]
        i = scores.index(max(scores))
        offset = sum(len(t[3]) for t in g[:j])
        if max(scores) < 0.90 or (
            len(scores) > 1 and max(scores) - sorted(scores)[-2] < 0.03
        ):
            continue
        assert i not in refs
        refs[i] = offset
        stat["joins_without_space"] += int(
            not s[offset - 1].isspace() and not s[offset].isspace()
        )
    stat["ref_paras"] += bool(refs)
    stat["refs"] += len(refs)
    for i, (x, y) in enumerate(zip(d, h)):
        u, v = cuts[x - 1], cuts[y - 1] if y else None
        result = "agree" if x == y else "differ" if y else "merged"
        stat[result] += 1
        w = cuts[control[i] - 1]
        stat["control_agrees_hybrid"] += int(w == v)
        if i in refs:
            stat["control_matches"] += int(w == refs[i])
            stat["dp_matches"] += int(u == refs[i])
            stat["hybrid_matches"] += int(v == refs[i])
        bounds.append([n, i + 1, x, y, u, v, refs.get(i), result, control[i], w])
    review.append(
        f"<h2>§{n}</h2><table><tr><th>WikiPali</th><th>程序</th><th>混合</th><th>程序＋空格</th></tr>"
    )
    cells = [
        [f"<td>{i + 1}. " + html.escape(show(r["content"])) + "</td>"]
        for i, r in enumerate(wp[n])
    ]
    singles = []
    for method, path in [("dp", d), ("hybrid", h), ("space", control)]:
        c = [x for x in path if x is not None]
        assert c == sorted(set(c)) and all(0 < i <= len(cuts) for i in c)
        edges = (
            [(0, 0)]
            + [(i + 1, cuts[x - 1]) for i, x in enumerate(path) if x]
            + [(len(orig), len(s))]
        )
        pieces = []
        one = set()
        for (i, a), (j, b) in zip(edges, edges[1:]):
            pos = 0
            parts = []
            piece = ""
            for key, _, _, si, _ in g:
                l, r = max(0, a - pos), min(len(si), b - pos)
                if l < r:
                    parts.append(f"{key}:{l}:{r}")
                    piece += si[l:r]
                pos += len(si)
            assert piece == s[a:b] and piece.strip()
            pieces.append(piece)
            if i + 1 == j:
                one.add((i, a, b))
            else:
                stat[method + "_merged_groups"] += 1
            spans.append(
                [
                    method,
                    n,
                    i + 1,
                    j,
                    wp[n][i]["word_start"],
                    wp[n][j - 1]["word_end"],
                    a,
                    b,
                    "|".join(parts),
                    "candidate" if i + 1 == j else "review",
                ]
            )
            val = html.escape(piece)
            if j > i + 1:
                val = "<mark>" + val + "</mark>"
            cells[i].append(f'<td rowspan="{j - i}">' + val + "</td>")
        assert "".join(pieces).encode() == s.encode()
        singles.append(one)
        stat[method + "_one"] += len(one)
    stat["same_one"] += len(singles[0] & singles[1])
    stat["all_three"] += len(set.intersection(*singles))
    review.extend("<tr>" + "".join(row) + "</tr>" for row in cells)
    review.append("</table>")
for name, rows in [("groups", spans), ("boundaries", bounds)]:
    with (out / (name + ".csv")).open("w", newline="") as f:
        csv.writer(f).writerows(rows)
(out / "review.html").write_text("\n".join(review))
(out / "stats.json").write_text(json.dumps(stat, indent=2))
print(stat)
