import json
import sys

from paths import WORK
from source import B, O, T, sh, tr

D = json.load(open(WORK / "candidates.json"))
cases = json.load(open(WORK / "cases.json"))
for arg in sys.argv[1:]:
    if arg in cases:
        keys = cases[arg]
    else:
        keys = list(map(int, arg.split(",")))
    for a in keys:
        i, j, b, cuts, sug = D[str(a)]
        print(
            str(a),
            " ".join(sh(v, 5) for v in T[a:b]),
            "/",
            " ".join(
                sh(tr(B[O[i] + x : O[i] + y]), 5)
                for x, y in zip([0] + sug, sug + [O[j] - O[i]])
            ),
        )
