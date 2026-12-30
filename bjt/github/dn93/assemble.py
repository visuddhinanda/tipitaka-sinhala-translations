import collections
import csv
import hashlib
from bisect import bisect_right

from blocks import N as original_blocks
from blocks import dump, load
from fetch import ch
from paths import WORK
from source import B, E, O, T, W, idx, sh, tr

D = load("candidates")
prior = load("prior")
C = load("cases")
manual = load("llm-cuts")
special = load("llm-extra")
for name in ["strong", "mid", "weak"]:
    vv = {int(x): v for x, *v in (l.split() for l in open(WORK / ("llm-" + name)))}
    assert vv.keys() <= set(C[name])
    for k in C[name]:
        a = str(k)
        i, j, b, c, s = D[a]
        mask = vv.get(k, ["*"])
        manual[a] = [
            c.index(x) + 1 if mask == ["*"] or str(n) in mask else 0
            for n, x in enumerate(s, 1)
        ]
assert set(manual) == set(D)
for k, v in special.items():
    assert k in manual
    manual[k] = v
merge = set(load("llm-merge")) | {587, 592, 597, 602, 607, 612}
pos = {}
mapping = []
pending = []
N = [
    m
    for v in original_blocks
    for m in (
        [[1429, 1429, 3206, 3207], [1429, 1454, 3207, 3208]] if v[2] == 3206 else [v]
    )
]
for i, j, a, b in N:
    q = str(a)
    base = O[i]
    if i == j:
        for u in range(a, b):
            mapping.append([u, None, None, None, "empty"])
        continue
    if b - a == 1:
        path = []
        mode = "anchor"
    elif q in prior:
        path = prior[q]
        mode = "previous"
    else:
        _, _, _, c, s = D[q]
        m = manual[q]
        mode = "position"
        path = (
            [None] * (b - a - 1)
            if not m
            else s
            if m == [-1]
            else [c[x - 1] if x else None for x in m]
        )
    assert len(path) == b - a - 1, (a, b, path)
    edges = (
        [(a, base)]
        + [(u, x + base) for u, x in enumerate(path, a + 1) if x and u - 1 not in merge]
        + [(b, O[j])]
    )
    for (u, x), (v, y) in zip(edges, edges[1:]):
        assert y > x and B[x:y].strip(), (a, b, u, x, y)
        pos[u] = [x, y]
        mapping.append([u, x, y, v, mode])
        mapping.extend([k, None, None, u, "merged"] for k in range(u + 1, v))
assert [m[0] for m in mapping] == list(range(len(W)))
assert "".join(B[x:y] for x, y in pos.values()).encode() == B.encode()
dump("llm-positions", pos)
dump("map", mapping)
dump("entries", [[*e, O[k], O[k + 1]] for k, e in enumerate(E)])
with open(WORK / "alignment.csv", "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(
        [
            "row0",
            "DN",
            "paragraph",
            "word_start",
            "word_end",
            "from",
            "to",
            "group_end_exclusive_or_parent",
            "type",
            "sha256",
        ]
    )
    for u, x, y, v, mode in mapping:
        r = W[u]
        w.writerow(
            [
                u,
                bisect_right(idx, u),
                r["paragraph"],
                r["word_start"],
                r["word_end"],
                x,
                y,
                v,
                mode,
                hashlib.sha256(B[x:y].encode()).hexdigest() if x is not None else "",
            ]
        )
for u, (x, y) in pos.items():
    r = W[u]
    pending.append(
        dict(
            book_id=93,
            paragraph=r["paragraph"],
            word_start=r["word_start"],
            word_end=r["word_end"],
            channel_uid=ch,
            content="<span>" + B[x:y] + "</span>",
            content_type="html",
        )
    )
dump("upload", pending)
if __name__ == "__main__":
    print(
        len(pos),
        collections.Counter(m[-1] for m in mapping),
        sum(v == u + 1 for u, x, y, v, m in mapping if x is not None),
        max(y - x for x, y in pos.values()),
    )
    for u, (x, y) in pos.items():
        t = B[x:y]
        if (
            len(t.strip()) < 12
            or t.strip().endswith("]")
            or t.lstrip().startswith(("යි ", "යි.", "යනු ", "යැයි ", "යී "))
        ) and x not in O:
            print(u, sh(tr(t), 10), sh(T[u], 8))
