import sys

from base import chunks, con, data, show, sign, vow, wp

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


if __name__ == "__main__":
    for n, (s, cuts, orig) in data.items():
        if len(orig) < 2 or not int(sys.argv[4]) <= n <= int(sys.argv[5]):
            continue
        print(n, "|".join(short(show(r["content"]), 7) for r in wp[n]))
        print(
            "".join(
                short(tr(t), 6) + str(i + 1) + " "
                for i, t in enumerate(chunks(s, cuts))
            )
        )
