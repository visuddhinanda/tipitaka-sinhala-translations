"""Check the SLTP texts listed in the saved Access to Insight index."""

import subprocess
from pathlib import Path
from urllib.parse import urljoin, urlsplit

from bs4 import BeautifulSoup

cache = Path(__file__).resolve().parents[2] / ".tmp/pali"
page = BeautifulSoup((cache / "sl").read_bytes(), "html.parser")
for href in dict.fromkeys(
    a["href"] for a in page.select("a[href]") if a["href"].endswith("_utf8")
):
    url = urljoin("https://accesstoinsight.org/", href)
    if urlsplit(url).netloc != "accesstoinsight.org" or urlsplit(url).scheme != "https":
        continue
    result = subprocess.run(
        [
            "curl",
            "-sSL",
            "-o",
            "/dev/null",
            "--max-time",
            "30",
            "-w",
            "%{http_code} %{size_download}",
            url,
        ],
        capture_output=True,
        text=True,
    )
    print(url, result.stdout, flush=True)
