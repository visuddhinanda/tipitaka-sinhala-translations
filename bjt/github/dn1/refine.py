import re
from pathlib import Path

from base import data
from dp import dp
from paths import STUDY

here = Path(__file__).resolve().parent
choices = {
    int(n): v
    for n, *v in (line.split() for line in (STUDY / "choices").read_text().splitlines())
}


def problems():
    for n, v in choices.items():
        if "-" not in v:
            continue
        s, cuts, orig = data[n]
        edges = (
            [(0, 0)]
            + [(i + 1, cuts[int(x) - 1]) for i, x in enumerate(v) if x != "-"]
            + [(len(orig), len(s))]
        )
        for (i, a), (j, b) in zip(edges, edges[1:]):
            if j - i < 2:
                continue
            t = s[a:b]
            words = [m.end() for m in re.finditer(r"\S+\s*", t)]
            pool = sorted(set(words[:-1]) | {p - a for p in cuts if a < p < b})
            ranking = dp(t, pool, orig[i:j], bonus=4)
            pred = [pool[x - 1] for x in ranking]
            yield n, i, j, a, b, t, words, pred


if __name__ == "__main__":
    for n, i, j, a, b, t, words, pred in problems():
        print(n, i + 1, [words.index(x) + 1 if x in words else "-" for x in pred])
