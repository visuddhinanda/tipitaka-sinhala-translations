import collections
from bisect import bisect_left


def align(x, y):
    # Longest increasing chain of exact substrings
    L = 11
    ix = collections.defaultdict(list)
    for j in range(len(y) - L + 1):
        ix[y[j : j + L]].append(j)
    best = []
    nodes = []
    for i in range(0, len(x) - L + 1, 3):
        for j in reversed(ix.get(x[i : i + L], [])):
            k = bisect_left(best, j)
            if k < len(best) and best[k] == j:
                continue
            link = (i, j, nodes[k - 1] if k else None)
            best[k : k + 1] = [j]
            nodes[k : k + 1] = [link]
    chain = []
    node = nodes[-1]
    while node:
        i, j, node = node
        chain.append((i + 5, j + 5))
    return chain[::-1]
