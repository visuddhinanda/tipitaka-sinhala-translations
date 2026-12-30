"""Read-only pilot for DN 1. Input: tipitaka.lk source ZIP + WikiPali rows JSON."""

import collections
import difflib
import hashlib
import html
import json
import re
import sys
import unicodedata
import zipfile
from pathlib import Path

archive, source, out = sys.argv[1:4]
out = Path(out)
out.mkdir(exist_ok=True, parents=True)
z = zipfile.ZipFile(archive)


def read(s):
    return json.loads(z.read("tipitaka.lk-master/" + s))


pages = read("public/static/text/dn-1.json")["pages"]
mp = read("dev/cst-map/dn-1.json")["entries"]
wp = collections.defaultdict(list)
for r in json.loads(Path(source).read_text()):
    if r["book"] == 93 and 4 <= r["paragraph"] <= 216:
        wp[r["paragraph"]].append(r)
assert set(wp) == set(range(4, 217))
for rows in wp.values():
    rows.sort(key=lambda r: r["word_start"])
assert (
    len({r["id"] for rows in wp.values() for r in rows})
    == sum(map(len, wp.values()))
    == 576
)
con = dict(
    zip(
        "කඛගඝඞචඡජඣඤටඨඩඪණතථදධනපඵබභමයරලවශසහළ",
        "k kh g gh ṅ c ch j jh ñ ṭ ṭh ḍ ḍh ṇ t th d dh n p ph b bh m y r l v ś s h ḷ".split(),
    )
)
vow = dict(zip("අආඉඊඋඌඑඔං", "aāiīuūeoṃ"))
sign = dict(zip("ාිීුූෙෝ", ["ā", "i", "ī", "u", "ū", "e", "o", ""]))


def roman(s):
    s = unicodedata.normalize("NFC", s)
    return "".join(
        con[c] + sign.get(s[i + 1 : i + 2], "a") if c in con else vow.get(c, "")
        for i, c in enumerate(s)
    )


def clean(s):
    s = re.sub(r"<code>.*?</code>|<[^>]+>|\[[^]]*\]", "", html.unescape(s))
    return "".join(c for c in s.lower().replace("ṁ", "ṃ") if c.isalpha())


def ratio(a, b):
    return difflib.SequenceMatcher(None, a, b, autojunk=False).ratio() if a and b else 0


groups = collections.defaultdict(list)
bad = set()
skipped = []
for pi, p in enumerate(pages[:40]):
    for ei, (pa, si) in enumerate(
        zip(p["pali"]["entries"], p["sinh"]["entries"], strict=True)
    ):
        key = f"{pi}:{ei}"
        if pi == 0 and ei < 4:
            continue
        if key not in mp:
            skipped.append((key, "no-map"))
            continue
        v = mp[key]
        assert hashlib.sha1(pa["text"].encode()).hexdigest()[:12] == v[0]
        # DN1 only. Validate offset hypothesis by comparing actual Pali below.
        ns = {int(n) + 1 for n in re.findall(r"s0101m\.mul#(\d+)", v[2] + " " + v[3])}
        if len(ns) != 1 or len(v) > 5 or not ns.issubset(wp):
            bad.update(ns)
            skipped.append((key, "cross-or-exception"))
            continue
        groups[next(iter(ns))].append((key, p["pageNum"], pa["text"], si["text"], v[1]))


def show(s):
    return re.sub(r"<code>.*?</code>|<[^>]+>|\[[^]]*\]", "", html.unescape(s)).strip()


def punct(s):
    # candidates are ends of punctuation runs, including closing marks and following whitespace
    return [
        m.end()
        for m in re.finditer(r'(?:[.!?;:,…–—।෴]|[”’")\[\]«»/\-])+\s*', s)
        if m.end() < len(s) and not s[: m.end()].strip().rstrip(".").isdigit()
    ]


def chunks(s, cuts):
    return [s[a:b] for a, b in zip([0] + cuts, cuts + [len(s)])]


data = {}
for n, rows in sorted(wp.items()):
    g = groups[n]
    orig = [clean(r["content"]) for r in rows]
    score = ratio("".join(roman(t) for _, _, t, _, _ in g), "".join(orig))
    if n in bad or not g or score < 0.9:
        continue
    # No separator added. Hide entry boundaries from both solvers.
    s = "".join(i[3] for i in g)
    assert all(i[3].strip() for i in g)
    cuts = punct(s)
    data[n] = (s, cuts, orig)
