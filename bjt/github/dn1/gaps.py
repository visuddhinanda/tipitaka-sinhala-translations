import re

from base import data, show, wp
from dp import dp
from paths import STUDY
from show import tr

for line in open(STUDY / "choices"):
    if "-" not in line:
        continue
    n, *v = line.split()
    n = int(n)
    s, cuts, orig = data[n]
    c = dp(s, cuts, orig, bonus=4)
    edges = (
        [(0, 0)]
        + [(i + 1, cuts[int(x) - 1]) for i, x in enumerate(v) if x != "-"]
        + [(len(orig), len(s))]
    )
    for (i, a), (j, b) in zip(edges, edges[1:]):
        if j - i < 2:
            continue
        print(n, i + 1, "|".join(show(r["content"]) for r in wp[n][i:j]))
        print(
            " ".join(
                str(k)
                + tr(m[0].strip())
                + ("*" if a + m.end() in [cuts[t - 1] for t in c[i : j - 1]] else "")
                for k, m in enumerate(re.finditer(r"\S+\s*", s[a:b]), 1)
            )
        )
