import csv
import json

from paths import WORK
from rapidfuzz.fuzz import ratio
from source import E, O, P, T, W


def load(name):
    return json.load(open(WORK / (name + ".json")))


def dump(name, data):
    (WORK / (name + ".json")).write_text(json.dumps(data, ensure_ascii=False))


M = load("initial")
for line in load("llm-anchors"):
    seq = list(zip(line[::2], line[1::2]))
    a = next(k for k, m in enumerate(M) if (m[0], m[2]) == seq[0])
    b = next(k for k, m in enumerate(M) if (m[1], m[3]) == seq[-1])
    M[a : b + 1] = [[i, j, l, r] for (i, l), (j, r) in zip(seq, seq[1:])]
N = []
for i, j, a, b in M:
    if a in load("llm-empty"):
        N.append([i, i, a, a + 1])
        a += 1
    N.append([i, j, a, b])
N.append([1916, 1916, 4058, 4064])
assert all(j == ii and b == aa for (i, j, a, b), (ii, jj, aa, bb) in zip(N, N[1:]))
assert all(j >= i and b > a for i, j, a, b in N)
previous = {}
for r in csv.DictReader(open(WORK / "previous.csv", encoding="utf-8-sig")):
    if r["mode"] != "safe":
        continue
    pi, ei, x, y = map(int, r["source_slices"].split("|")[0].split(":"))
    u = next(
        k
        for k, w in enumerate(W)
        if w["paragraph"] == int(r["paragraph"])
        and w["word_start"] == int(r["word_start"])
    )
    previous[u] = O[E.index(("dn-1", pi, ei))] + x
for k in range(1, len(W)):
    if (
        k - 1 in previous
        and k not in previous
        and W[k - 1]["paragraph"] == W[k]["paragraph"]
    ):
        previous[k] = None
if __name__ == "__main__":
    dump("blocks", N)
    print(len(N), len(previous))
    for i, j, a, b in N:
        if (
            j > i
            and b > a + 1
            and (j > i + 1 or ratio("".join(P[i:j]), "".join(T[a:b])) < 80)
        ):
            print(i, j, a, b, end=" / ")
