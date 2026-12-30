"""Check local Markdown links, sample hashes and exclusion from Git."""

import hashlib
import re
import subprocess
from pathlib import Path
from urllib.parse import unquote, urlsplit

ROOT = Path(__file__).resolve().parents[1]
samples = 0
for doc in ROOT.rglob("*.md"):
    if {".tmp", ".git"} & set(doc.relative_to(ROOT).parts):
        continue
    if doc.parent.name == "samples" and doc.name != "README.md":
        continue
    text = doc.read_text(encoding="utf-8")
    if doc.parent.name == "samples":
        for file in doc.parent.iterdir():
            if file == doc:
                continue
            with file.open("rb") as stream:
                digest = hashlib.file_digest(stream, "sha256").hexdigest()
            if digest not in text:
                raise ValueError(f"Unregistered sample or hash mismatch: {file}")
            subprocess.run(["git", "check-ignore", "-q", file], cwd=ROOT, check=True)
            samples += 1
    for link in re.findall(r"\]\(([^)]+)\)", text):
        url = urlsplit(link)
        if (
            not url.scheme
            and not url.netloc
            and not (doc.parent / unquote(url.path)).exists()
        ):
            raise ValueError(f"{doc}: broken link {link}")
print(f"{samples} samples verified")
