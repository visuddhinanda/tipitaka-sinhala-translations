import sys

from bs4 import BeautifulSoup as B

for f in sys.argv[1:]:
    s = B(open(f, "rb"), "html.parser")
    s = s.find("article") or s
    print(s.get_text(" ", strip=True)[:3500])
    for a in s.select("a[href]"):
        if "archive.org" in a["href"] or f == "git":
            print(a.text.strip()[:60], a["href"])
