import json
import math
import unicodedata

from base import data, out


def dp(s, cuts, orig, bonus=0):
    edges = [0] + cuts + [len(s)]
    # length measured in letters and marks, excludes markup and punctuation
    lens = [sum(unicodedata.category(c)[0] in "LM" for c in s[:p]) for p in edges]
    if len(edges) <= len(orig):
        return None
    scale = lens[-1] / sum(map(len, orig))
    paths = {0: (0, [])}
    for k, t in enumerate(orig):
        nxt = {}
        for j in range(k + 1, len(edges) - (len(orig) - 1 - k)):
            if k == len(orig) - 1 and j != len(edges) - 1:
                continue
            p = edges[j]
            end = s[:p].rstrip().rstrip('”’")')
            pen = (
                0
                if end.endswith((".", "?", "!"))
                else 0.18
                if end.endswith((":", ";", "–"))
                else 0.6
                if end.endswith(",")
                else 1.25
            )
            if p < len(s) and not s[p - 1].isspace() and not s[p].isspace():
                pen -= bonus
            if s[:p].count("(") > s[:p].count(")"):
                pen += 1.5
            for i, (old, path) in paths.items():
                if i >= j or lens[j] <= lens[i]:
                    continue
                cost = old + math.log((lens[j] - lens[i]) / (len(t) * scale)) ** 2 + pen
                if j not in nxt or cost < nxt[j][0]:
                    nxt[j] = (cost, path + [j])
        paths = nxt
    return paths[len(edges) - 1][1][:-1] if paths else None


if __name__ == "__main__":
    json.dump({n: dp(*a) for n, a in data.items()}, open(out / "dp.json", "w"))
