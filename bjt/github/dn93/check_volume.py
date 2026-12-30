"""Read-only check. Requires the source archive and the numeric result files."""

import csv
import hashlib
import json
import sys
import zipfile
from pathlib import Path

from paths import ARCHIVE, WORK


def load(n):
    return json.loads((WORK / (n + ".json")).read_text())


def sha(s):
    return hashlib.sha256(s.encode()).hexdigest()


archive = Path(sys.argv[1]) if len(sys.argv) > 1 else ARCHIVE
assert (
    hashlib.sha256(archive.read_bytes()).hexdigest()
    == "caf1db837c4dd1aee1c0045959babb9a3e841be0e5a9b4bbf23aeae4ad4e7655"
)
names = ["dn-1", "dn-1-3", "dn-1-6", "dn-1-11"]
texts = []
source = []
offset = 0
with zipfile.ZipFile(archive) as z:
    for name in names:
        pages = json.loads(
            z.read("tipitaka.lk-master/public/static/text/" + name + ".json")
        )["pages"]
        for i, p in enumerate(pages):
            for j, r in enumerate(p["sinh"]["entries"]):
                s = r["text"]
                texts.append(s)
                source.append([name, i, j, offset, offset + len(s)])
                offset += len(s)
assert source == load("entries")
full = "".join(texts)
m = load("map")
pos = load("llm-positions")
assert len(m) == 4064 and len(pos) == 2830
assert pos == {str(u): [x, y] for u, x, y, v, t in m if x is not None}
grid = list(csv.DictReader(open(WORK / "alignment.csv")))
assert len(grid) == len(m)
last = (0, 0, 0)
end = 0
head = None
skip = -1
coordinates = {}
for i, (row, (u, x, y, v, t)) in enumerate(zip(grid, m)):
    assert int(row["row0"]) == i == u and row["type"] == t
    key = tuple(int(row[k]) for k in ["paragraph", "word_start", "word_end"])
    assert key > last
    last = key
    if t == "merged":
        assert v == head and i < skip and x == y is None
        continue
    assert i >= skip
    if t == "empty":
        assert x == y == v is None
        continue
    assert x == end and x < y and v > i and v <= len(m)
    assert (
        int(row["from"]) == x
        and int(row["to"]) == y
        and sha(full[x:y]) == row["sha256"]
    )
    assert grid[v - 1]["DN"] == row["DN"]
    end = y
    skip = v
    head = i
    coordinates[key] = sha("<span>" + full[x:y] + "</span>")
assert end == len(full) and len(coordinates) == len(pos)
print("source", len(texts), len(full), len(full.encode()), sha(full))
report = [
    [
        "DN",
        "target_rows",
        "one_to_one",
        "merged_groups",
        "merged_blank",
        "no_separate_source",
        "written",
        "characters",
    ]
]
for dn in range(1, 14):
    picked = [r for r in m if int(grid[r[0]]["DN"]) == dn]
    heads = [r for r in picked if r[1] is not None]
    singles = sum(r[3] == r[0] + 1 for r in heads)
    report.append(
        [
            dn,
            len(picked),
            singles,
            len(heads) - singles,
            sum(r[-1] == "merged" for r in picked),
            sum(r[-1] == "empty" for r in picked),
            len(heads),
            sum(r[2] - r[1] for r in heads),
        ]
    )
report.append(
    ["Total"] + [sum(line[i] for line in report[1:]) for i in range(1, len(report[0]))]
)
print(report[-1])
with open(WORK / "summary.csv", "w", newline="") as f:
    csv.writer(f).writerows(report)
verified = []
actual = []
for first in range(1, 1075, 35):
    p = WORK / f"verify/{first}.json"
    if not p.exists():
        break
    rows = json.loads(p.read_text())
    assert {tuple(r[:3]) for r in rows} == {
        key for key in coordinates if first <= key[0] < first + 35
    }
    for r in rows:
        assert (
            coordinates[tuple(r[:3])] == r[-1]
            and r[-2] == "cbe8deb8-8a46-48c5-acae-9ed14ff00bc1"
        )
    verified.extend(rows)
    t = p.with_suffix(".text")
    if t.exists():
        actual.append(t.read_text())
print("verified", len(verified))
if len(verified) == len(pos):
    assert len(set(r[3] for r in verified)) == len(pos)
    if actual:
        assert "".join(actual).encode() == full.encode()
    if actual:
        print("remote", sha("".join(actual)))
else:
    print("Verification incomplete")
    sys.exit(1)
