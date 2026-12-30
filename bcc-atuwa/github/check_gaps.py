import collections
import csv
import json
import zipfile
from pathlib import Path

root = Path(__file__).resolve().parents[2]
out = root / ".tmp/bcc-atuwa"
out.mkdir(exist_ok=True, parents=True)
for f in [
    "bjt/github/samples/tipitaka.lk-dbc3a84.zip",
    "bjt/releases/samples/data.zip",
]:
    z = zipfile.ZipFile(root / f)
    rows = []
    counts = collections.Counter()
    for n in sorted(z.namelist()):
        if "/static/text/atta-" not in n:
            continue
        for p in json.loads(z.read(n))["pages"]:
            a, b = (p[k]["entries"] for k in ("pali", "sinh"))
            counts["pages"] += 1
            counts["different"] += len(a) != len(b)
            empty = not any(e.get("text", "").strip() for e in b)
            if len(a) != len(b):
                continue
            for i, (x, y) in enumerate(zip(a, b)):
                if not x.get("text", "").strip():
                    continue
                counts["pali"] += 1
                if not y.get("text", "").strip():
                    counts["blank"] += 1
                    counts["whole"] += empty
                    rows.append(
                        (
                            n.split("/")[-1],
                            p["pageNum"],
                            i,
                            x["type"],
                            len(x["text"].strip()),
                            "整页" if empty else "局部",
                        )
                    )
    print(
        counts,
        len(set((a, b) for a, b, *_ in rows)),
        len(set(a for a, *_ in rows)),
        collections.Counter(r[3] for r in rows),
    )
    if f.startswith("bjt/github"):
        w = csv.writer(
            open(out / "entry-gaps.csv", "w", encoding="utf-8-sig", newline=""),
            lineterminator="\n",
        )
        w.writerow(
            [
                "文件",
                "pageNum",
                "entries下标（从0起）",
                "巴利条目类型",
                "巴利字符数",
                "空栏范围",
            ]
        )
        w.writerows(rows)
        base = rows
    else:
        print("identical places", set(r[:3] for r in base) == set(r[:3] for r in rows))
