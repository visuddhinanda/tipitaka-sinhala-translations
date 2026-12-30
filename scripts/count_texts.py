from pathlib import Path

work = Path(__file__).resolve().parents[1] / ".tmp/pali"
import collections
import csv
import json
import re
import zipfile

out = csv.writer(open(work / "texts.csv", "w", encoding="utf-8-sig"))
out.writerow(
    [
        "来源",
        "文件",
        "记录数",
        "有巴利字段正文的记录",
        "有僧文或APZ正文的记录",
        "巴利字符数",
        "僧文字符数",
        "地址",
    ]
)
for f in ["repo.zip", "data2.zip"]:
    z = zipfile.ZipFile(work / f)
    print(z.comment, flush=True)
    d = collections.defaultdict(collections.Counter)
    for n in sorted(z.namelist()):
        if not re.search("/static/text(-apz)?/.*json$", n):
            continue
        name = n.split("/")[-1][:-5]
        a = json.loads(z.read(n))
        group = re.sub(r"-[0-9].*", "", name)
        if "text-apz" in n:
            if not d["apz"]:
                print(str(a)[:190])
            group = "apz"

        def count(p, k):
            return sum(
                len(e.get("text", "").strip())
                for e in (p.get(k) or {}).get("entries", [])
                if e
            )

        pages = a.get("pages", []) if isinstance(a, dict) else []
        x = [count(p, "pali") for p in pages]
        y = [count(p, "sinh") for p in pages]
        if group == "apz":
            y = [sum(len(e.strip()) for e in p["entries"] if e) for p in pages]
        if group.startswith("atta") and not all(y):
            print(f, name, [p["pageNum"] for p, j in zip(pages, y) if not j])
        vals = [len(pages), sum(map(bool, x)), sum(map(bool, y)), sum(x), sum(y)]
        out.writerow(
            [
                f,
                n,
                *vals,
                (
                    "https://github.com/pathnirvana/tipitaka.lk/blob/master/"
                    + n.split("/", 1)[1]
                )
                if f == "repo.zip"
                else "https://github.com/pathnirvana/tipitaka.lk/releases/download/v2.0/data.zip",
            ]
        )
        d[group].update(dict(zip("fnpsxy", [1, *vals])))
    for k, v in sorted(d.items()):
        if f == "repo.zip" or v["s"] == 0:
            print(k, *[v[i] for i in "fnpsxy"])
