import json
import subprocess
import sys

from paths import WORK

ch = "804f5e01-f63c-4464-a70a-f26de0ddd755"


def fetch(start, channel=ch, end=1074):
    offset = 0
    rows = []
    while True:
        u = (
            "https://next.wikipali.cc/api/v2/sentence?view=paragraph&book=93&para="
            + ",".join(map(str, range(start, min(end + 1, start + 35))))
            + "&channels="
            + channel
            + "&limit=200&offset="
            + str(offset)
        )
        result = json.loads(
            subprocess.check_output(
                ["curl", "-fsSL", "--retry", "3", "--max-time", "30", u]
            )
        )
        r = result["data"]
        rows += r["rows"]
        offset += len(r["rows"])
        if offset >= r["count"]:
            break
        assert r["rows"]
    return rows


if __name__ == "__main__":
    WORK.mkdir(exist_ok=True, parents=True)
    for dest in sys.argv[1:]:
        if not dest.isidentifier():
            raise ValueError(dest)
        channel = "00b577c0-13b9-11ee-a05a-b7307efd9ee6" if dest == "pali" else ch
        rows = [r for s in range(1, 1075, 35) for r in fetch(s, channel)]
        print(dest, len(rows), list(rows[0]) if rows else "")
        (WORK / (dest + ".json")).write_text(json.dumps(rows, ensure_ascii=False))
