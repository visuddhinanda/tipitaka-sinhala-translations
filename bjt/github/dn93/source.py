import html
import json
import re
import unicodedata
import zipfile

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


from itertools import accumulate

from paths import ARCHIVE, WORK

archive = ARCHIVE
z = zipfile.ZipFile(archive)


def read(s):
    return json.loads(z.read("tipitaka.lk-master/" + s))


files = ["dn-1", "dn-1-3", "dn-1-6", "dn-1-11"]
W = sorted(
    json.load(open(WORK / "pali.json")), key=lambda r: (r["paragraph"], r["word_start"])
)
assert len(W) == len(set((r["paragraph"], r["word_start"]) for r in W)) == 4064
E = []
S = []
P = []
A = []
for f in files:
    for i, page in enumerate(read("public/static/text/" + f + ".json")["pages"]):
        for j, (a, b) in enumerate(
            zip(page["pali"]["entries"], page["sinh"]["entries"], strict=True)
        ):
            E.append((f, i, j))
            S.append(b["text"])
            P.append(roman(a["text"]))
            A.append(a["text"])
T = [clean(r["content"]) for r in W]
O = list(accumulate(map(len, S), initial=0))
B = "".join(S)
con.update(dict(zip("ඟඬඳඹෂෆඥඤ", ["ṅg", "ṇḍ", "nd", "mb", "ṣ", "f", "ñ", "ñ"])))
vow.update(dict(zip("ඇඈඒඕඓඌඍ", "äǟēōiūr")))
sign.update(dict(zip("ැෑේෝෛෞෘ", "äǟēōiur")))


def tr(t):
    t = t.replace("\u200d", "")
    return "".join(
        con[c] + sign.get(t[i + 1 : i + 2], "a")
        if c in con
        else ""
        if c in sign
        else vow.get(c, c)
        for i, c in enumerate(t)
    )


def short(s, m):
    return s[:m] + "…" + s[-m:] if len(s) > m * 2 + 4 else s


def sh(s, n=15):
    return s if len(s) <= n * 2 else s[:n] + "~" + s[-n:]


starts = (
    [0]
    + [
        E.index((f, i, 0))
        for f, i in zip(
            [files[0]] + [files[1]] * 3 + [files[2]] * 5 + [files[3]] * 3,
            [40, 0, 36, 49, 0, 12, 16, 32, 57, 0, 28, 55],
        )
    ]
    + [len(E)]
)
idx = (
    [0]
    + [
        next(i for i, r in enumerate(W) if r["paragraph"] == n)
        for n in (217, 369, 469, 544, 661, 692, 698, 762, 852, 915, 965, 992)
    ]
    + [len(W)]
)
if __name__ == "__main__":
    print(starts, idx, len(B), B.count("<"), B.count("&"))
    for i in starts[:-1]:
        print(i, P[i : i + 2], sh(tr(S[i])), sh(tr(S[i + 1])))
    for i in [*range(2, 7), *range(len(E) - 6, len(E))]:
        print(i, sh(P[i]), sh(tr(S[i])))


def punct(s):
    # candidates are ends of punctuation runs, including closing marks and following whitespace
    return [
        m.end()
        for m in re.finditer(r'(?:[.!?;:,…–—।෴]|[”’")\[\]«»/\-])+\s*', s)
        if m.end() < len(s) and not s[: m.end()].strip().rstrip(".").isdigit()
    ]


def chunks(s, cuts):
    return [s[a:b] for a, b in zip([0] + cuts, cuts + [len(s)])]
