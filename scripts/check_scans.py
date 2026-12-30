from pathlib import Path

work = Path(__file__).resolve().parents[1] / ".tmp/pali"
import csv
import os
import re
import subprocess
import time
import urllib.parse

os.chdir(work)


links = {}
for fn in ["dlurls", "more", "freshlinks", "all", "again"]:
    if not os.path.exists(fn):
        continue
    for u in open(fn):
        if int(re.search("Expires=(\\d+)", u)[1]) < time.time():
            continue
        s = urllib.parse.unquote(u).split("?")[0].split("/")[-1]
        n = int(re.findall(r"{(\d+)}", s)[-1])
        links[n] = [u.strip(), s.split("{")[0]]


def go(n):
    u, title = links[n]
    path = "h" + str(n)
    if not os.path.exists(path) or not open(path, "rb").read(5) == b"%PDF-":
        subprocess.run(
            [
                "curl",
                "-sSL",
                "-r",
                "0-511",
                "--max-time",
                "15",
                "--max-filesize",
                "8192",
                "-o",
                path,
                "-D",
                path + ".hdr",
                u,
            ]
        )
    hdr = open(path + ".hdr").read()
    pdf = os.path.exists(path) and open(path, "rb").read(5) == b"%PDF-"
    size = re.search(r"bytes 0-511/(\d+)", hdr)
    size = int(size[1]) if size else 0
    status = "PDF 文件头" if pdf else "失败"
    if size and pdf:
        end = "tail" + str(n)
        if not os.path.exists(end):
            subprocess.run(
                [
                    "curl",
                    "-sSL",
                    "-r",
                    str(size - 1024) + "-",
                    "--max-time",
                    "20",
                    "--max-filesize",
                    "8192",
                    "-o",
                    end,
                    u,
                ]
            )
        if os.path.exists(end) and b"%%EOF" in open(end, "rb").read():
            status = "PDF 首尾标识通过"
    pages = ""
    for f in [str(n) + ".pdf", str(n) + "new.pdf", "ap629" if n == 629 else ""]:
        if f and os.path.exists(f) and os.stat(f).st_size == size and size:
            p = re.search("Pages: +([0-9]+)", subprocess.getoutput("pdfinfo " + f))
            if p:
                pages = p[1]
                status = "整件下载并解析"
    return [n, title, status, size, pages, "https://tipitaka.lk/library/" + str(n)]


if not links:
    raise SystemExit("No current signed URLs in the cache")
rows = list(map(go, sorted(links)))
w = csv.writer(open(work / "scans.csv", "w", encoding="utf-8-sig"))
w.writerow(["编号", "书名", "实测", "字节", "PDF页数", "书目与下载入口"])
w.writerows(rows)
for a, b in [(102, 150), (268, 326), (629, 644), (1378, 1470)]:
    print(
        a,
        [i for i in range(a, b + 1) if i not in links] if a < 1000 else "",
        len([r for r in rows if a <= r[0] <= b]),
    )
print([r[:2] for r in rows if r[2] == "失败"])
