"""Paths shared by the offline DN 1–13 scripts."""

from pathlib import Path

GITHUB = Path(__file__).resolve().parents[1]
WORK = GITHUB.parents[1] / ".tmp/bjt/DN93"
ARCHIVE = GITHUB / "samples/tipitaka.lk-dbc3a84.zip"
