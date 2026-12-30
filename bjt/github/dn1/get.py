from paths import WORK

WORK.mkdir(parents=True, exist_ok=True)
import json
import subprocess

rows = []
for start in range(1, 226, 45):
    offset = 0
    while True:
        u = (
            "https://www.wikipali.cc/api/v2/sentence?view=paragraph&book=93&para="
            + ",".join(map(str, range(start, start + 45)))
            + "&channels=00b577c0-13b9-11ee-a05a-b7307efd9ee6&limit=200&offset="
            + str(offset)
        )
        r = json.loads(
            subprocess.check_output(
                ["curl", "-fsSL", "--retry", "2", "--max-time", "25", u]
            )
        )["data"]
        rows += r["rows"]
        offset += len(r["rows"])
        print(start, offset, r["count"])
        if offset >= r["count"]:
            break
        assert r["rows"]
json.dump(
    [
        {
            k: a[k]
            for k in ["id", "book", "paragraph", "word_start", "word_end", "content"]
        }
        for a in rows
    ],
    open(WORK / "wp.json", "w"),
)
