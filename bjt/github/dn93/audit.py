import collections
import json
import sys

from paths import WORK
from rapidfuzz.fuzz import ratio
from source import P, T, sh

M = json.load(open(WORK / sys.argv[1]))
print(len(M), collections.Counter((min(3, j - i), min(5, b - a)) for i, j, a, b in M))
for i, j, a, b in M:
    x = "".join(P[i:j])
    y = "".join(T[a:b])
    sc = ratio(x, y)
    if sc < 80 or j - i > 5 or b - a > 20:
        print(i, j - i, a, b - a, int(sc), len(x), len(y), sh(x, 7), sh(y, 7))
