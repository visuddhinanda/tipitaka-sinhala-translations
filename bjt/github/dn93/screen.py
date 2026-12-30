import json
import sys
import unicodedata

from paths import WORK
from source import B, O, T, tr

D = json.load(open(WORK / "candidates.json"))
C = json.load(open(WORK / "cases.json"))


def asci(t):
    return "".join(x for x in unicodedata.normalize("NFD", t.lower()) if x.isascii())


for a in C[sys.argv[1]][int(sys.argv[2]) : int(sys.argv[3])]:
    i, j, b, cuts, sug = D[str(a)]
    s = B[O[i] : O[j]]
    print(
        a,
        " ".join(
            asci(T[k])[:4] + "-" + asci(tr(s[x:y].strip())).strip()[:4]
            for k, x, y in zip(range(a, b), [0] + sug, sug + [len(s)])
        ),
    )
