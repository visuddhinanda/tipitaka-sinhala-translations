import math
from itertools import accumulate

from blocks import N, dump, previous
from rapidfuzz.fuzz import ratio
from source import B, O, P, T, punct


def pick(i, j, a, b):
    s = B[O[i] : O[j]]
    cuts = sorted(set(punct(s) + [x - O[i] for x in O[i + 1 : j]]))
    # penalize short speaker tags, unclosed parentheses, mismatched quotes
    cand = [0] + cuts + [len(s)]
    seg = [s[u:v] for u, v in zip(cand, cand[1:])]
    lens = list(
        accumulate((max(0, sum(c.isalpha() for c in t)) for t in seg), initial=0)
    )
    scale = lens[-1] / max(1, sum(len(t) for t in T[a:b]))
    paths = {0: (0, [])}
    if (b - a) > len(seg) or j - i > 5 or scale == 0:
        return cuts, []
    for k in range(a, b):
        nxt = {}
        for q in range(k - a + 1, len(cand) - (b - 1 - k)):
            if k == b - 1 and q < len(cand) - 1:
                continue
            x = cand[q]
            prefix = s[:x].rstrip()
            last = prefix.rstrip('”’"’)')
            tail = s[x:].lstrip()
            pen = (
                0
                if last.endswith((".", "?", "!"))
                else 0.27
                if last.endswith((":", ";", "–", "-"))
                else 0.85
                if last.endswith(",")
                else 1.7
            )
            if prefix.endswith("]") or tail.startswith(("යි ", "යැයි ", "යී ", "යනු ")):
                pen += 4
            if prefix.count("(") > prefix.count(")"):
                pen += 2.8
            if x + O[i] in O[i + 1 : j]:
                pen -= 3
            if tail.startswith(("“", "‘", "[", "”")):
                pen -= 0.35
            if len(T[k]) > 0 and T[k].endswith("ti") and last.endswith("?"):
                pen += 0.25
            for p, (score, route) in paths.items():
                if p >= q or lens[q] <= lens[p]:
                    continue
                loss = (
                    score
                    + math.log((lens[q] - lens[p]) / (max(1, len(T[k])) * scale)) ** 2
                    + pen
                )
                if q not in nxt or nxt[q][0] > loss:
                    nxt[q] = (loss, route + [x])
        paths = nxt
    return cuts, paths.get(len(cand) - 1, (0, []))[1][:-1]


D = {}
prior = {}
cases = {}
for i, j, a, b in N:
    if j == i or b - a == 1:
        continue
    if (
        all(k in previous for k in range(a, b))
        and previous[a] == O[i]
        and (b not in previous or previous[b] == O[j])
    ):
        prior[a] = [
            previous[k] - O[i] if previous[k] is not None else None
            for k in range(a + 1, b)
        ]
        continue
    cuts, sug = pick(i, j, a, b)
    D[a] = [i, j, b, cuts, sug]
    if j - i > 1 or ratio("".join(P[i:j]), "".join(T[a:b])) < 80:
        case = "multi"
    elif not sug:
        case = "few"
    else:
        parts = [B[O[i] + x : O[i] + y] for x, y in zip([0] + sug, sug + [O[j] - O[i]])]
        ratios = [len(t) / max(1, len(u)) for t, u in zip(parts, T[a:b])]
        quality = max(ratios) / min(ratios)
        if quality < 1.9 and all(
            t.rstrip().endswith((".", "?", "!", "”", "’", ":")) for t in parts[:-1]
        ):
            case = "strong"
        elif quality < 2.5:
            case = "mid"
        else:
            case = "weak"
    cases.setdefault(case, []).append(a)
if __name__ == "__main__":
    dump("candidates", D)
    dump("prior", prior)
    dump("cases", cases)
    print("prior", len(prior), sum(len(v) for v in prior.values()))
    for name, vals in cases.items():
        print(name, len(vals), sum(D[a][2] - a for a in vals))
