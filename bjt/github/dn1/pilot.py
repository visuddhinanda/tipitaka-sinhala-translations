"""Read-only pilot for DN 1. Input: tipitaka.lk source ZIP + WikiPali rows JSON."""

import collections
import csv
import difflib
import hashlib
import html
import json
import re
import sys
import unicodedata
import zipfile
from pathlib import Path

archive, source, out = sys.argv[1:]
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


def split(t, speech=False):
    # Retain punctuation and spaces; don't split a leading paragraph number.
    starts = [0] + [
        m.end()
        for m in re.finditer(
            r"(?<!\d)[.?!][”’]*\s+(?=\S)".replace(
                "[.?!]", "[.?!:]" if speech else "[.?!]"
            ),
            t,
        )
    ]
    return list(zip(starts, starts[1:] + [len(t)]))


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


def writer(name, cols):
    w = csv.writer((out / name).open("w", encoding="utf-8-sig", newline=""))
    w.writerow(cols.split())
    return w


audit = writer(
    "paragraphs.csv", "book paragraph wiki_rows bjt_entries pali_similarity status"
)
cand = writer(
    "candidates.csv",
    "book paragraph word_start word_end wiki_id pageNum page_index entry_index si_start si_end pali_similarity status",
)
c = collections.Counter()
lines = collections.Counter()
for n, rows in sorted(wp.items()):
    g = groups[n]
    orig = [clean(r["content"]) for r in rows]
    score = ratio("".join(roman(t) for _, _, t, _, _ in g), "".join(orig))
    parts = []
    for k, p, t, s, conf in g:
        ps, ss = split(t), split(s)
        if not s.strip() or len(ps) != len(ss):
            parts = []
            break
        for (i, j), (a, b) in zip(ps, ss):
            parts.append((k, p, a, b, roman(t[i:j])))
    # If WikiPali has one sentence and BJT one entry, preserve that entire entry.
    if len(rows) == 1 and len(g) == 1 and g[0][3].strip():
        k, p, t, s, _ = g[0]
        parts = [(k, p, 0, len(s), roman(t))]
    # Second pass for speech introductions ending with a colon.
    elif len(parts) != len(rows):
        parts = []
        for k, p, t, s, _ in g:
            ps, ss = split(t, True), split(s, True)
            if not s.strip() or len(ps) != len(ss):
                parts = []
                break
            for (i, j), (a, b) in zip(ps, ss):
                parts.append((k, p, a, b, roman(t[i:j])))
    if n in bad:
        status = "cross-or-exception"
    elif not g:
        status = "no-anchor"
    elif score < 0.9:
        status = "pali-review"
    elif len(parts) != len(rows):
        status = "boundary-review"
    else:
        scores = [ratio(part[-1], o) for part, o in zip(parts, orig)]
        if min(scores) < 0.9:
            status = "pali-review"
        else:
            status = "candidate"
            for (k, p, a, b, _), r, v in zip(parts, rows, scores):
                cand.writerow(
                    [
                        93,
                        n,
                        r["word_start"],
                        r["word_end"],
                        r["id"],
                        p,
                        *k.split(":"),
                        a,
                        b,
                        round(v, 4),
                        "needs-Sinhala-review",
                    ]
                )
    c[status] += 1
    lines[status] += len(rows)
    audit.writerow(
        [93, n, len(rows), " ".join(x[0] for x in g), round(score, 4), status]
    )
print(c, lines, collections.Counter(reason for _, reason in skipped))
