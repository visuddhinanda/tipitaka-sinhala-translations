from pathlib import Path

work = Path(__file__).resolve().parents[1] / ".tmp/pali"
import collections
import csv
import re

r = list(csv.reader(open(work / "texts.csv")))[1:]
for t in ["/text-apz/", "/text/"]:
    print(
        collections.Counter(
            re.sub("-[0-9].*", "", "".join(i[1].split("/")[-1:])[:-5])
            for i in r
            if i[0] == "repo.zip" and t in i[1] and "atta-" not in i[1]
        )
    )
