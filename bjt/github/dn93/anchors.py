import collections
import json
from bisect import bisect_right
from itertools import accumulate

from paths import WORK
from source import P, T, idx, starts

M = []
for h, (u, v, l, r) in enumerate(zip(starts, starts[1:], idx, idx[1:]), 1):
    if h == 1:
        M.extend([(0, 4, 0, 3), (4, 6, 3, 4)])
        u, l = 6, 4
    else:
        M.append((u, u + 2, l, l + 1))
        u += 2
        l += 1
    if h == 13:
        r -= 6
    x = "".join(P[u:v])
    y = "".join(T[l:r])
    p = list(accumulate(map(len, P[u:v]), initial=0))
    q = list(accumulate(map(len, T[l:r]), initial=0))
    from links import align

    links = collections.Counter()
    for i, j in align(x, y):
        links[bisect_right(p, i) - 1, bisect_right(q, j) - 1] += 3
    # identify entry junctions with support on either side
    edge = [(u, l)]
    for i in range(1, v - u):
        ls = [(j, n) for (k, j), n in links.items() if k == i - 1 and n >= 3]
        rs = [(j, n) for (k, j), n in links.items() if k == i and n >= 3]
        if not ls or not rs:
            continue
        a = ls[-1][0]
        b = rs[0][0]
        if a >= b:
            continue
        # orphan target headings get their own empty segment
        if a + 1 < b:
            edge.append((u + i, l + a + 1))
        if edge[-1][1] < l + b:
            edge.append((u + i, l + b))
    edge.append((v, r))
    M.extend((i, j, a, b) for (i, a), (j, b) in zip(edge, edge[1:]))
json.dump(M, open(WORK / "initial.json", "w"))
