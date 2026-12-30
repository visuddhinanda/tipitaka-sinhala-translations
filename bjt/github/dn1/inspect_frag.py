import sys

from base import chunks, data, show, wp
from show import short, tr

for a in sys.argv[4:]:
    n, i, j = map(int, a.split(":"))
    s, cuts, _ = data[n]
    print(
        n,
        " ".join(
            str(k + 1) + tr(t) for k, t in enumerate(chunks(s, cuts)) if i <= k + 1 <= j
        ),
    )
    print(" | ".join(short(show(r["content"]), 25) for r in wp[n]))
