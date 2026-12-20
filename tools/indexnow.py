"""Verify deployed textbook editions and optionally notify IndexNow in one batch.

Run python3 tools/indexnow.py --all to check the published key, sitemap and books.
Use --since <previous SHA> to check only changes. Add --submit to send the batch.
Before resubmitting after an interrupted POST, check the IndexNow report in Bing.
"""

import argparse
import http.client
import json
from pathlib import Path
import re
import subprocess
import time
from xml.etree import ElementTree


ROOT = Path(__file__).resolve().parents[1]
DIST = ROOT / "dist"
HOST = "o2eg.github.io"
PREFIX = "/prompt-and-agent-engineering/"
SITE = "https://" + HOST + PREFIX
BUILD_DATE = re.compile(rb'<time id="buildDate" datetime="[^"]+">[^<]+</time>')


def editions(xml):
    paths = set()
    for loc in ElementTree.fromstring(xml).findall("./{*}url/{*}loc"):
        url = (loc.text or "").strip()
        path = url.removeprefix(SITE)
        if not url.startswith(SITE) or not re.fullmatch(r"[a-zA-Z]{2,8}(?:-[a-zA-Z0-9]{1,8})*/book\.html", path):
            raise ValueError(f"Unexpected textbook URL in sitemap: {url}")
        paths.add(path)
    if not paths:
        raise ValueError("No textbook editions in sitemap")
    return paths


def select_editions(sitemap, before):
    current = {path: (DIST / path).read_bytes() for path in editions(sitemap)}
    if before is None or before == "0" * 40:
        return current
    if not re.fullmatch("[0-9a-f]{40}", before):
        raise ValueError("Expected the full commit SHA before the push")

    def previous(path):
        return subprocess.check_output(["git", "show", f"{before}:dist/{path}"], cwd=ROOT)

    old = editions(previous("sitemap.xml"))
    # Rebuilding all languages updates the clock even in unchanged editions.
    selected = {}
    for path, data in current.items():
        if path not in old or BUILD_DATE.sub(b"", previous(path)) != BUILD_DATE.sub(b"", data):
            selected[path] = data
    for path in old - current.keys():
        if not (DIST / path).exists():
            selected[path] = None
    return selected


def proof_file():
    files = [p for p in DIST.glob("*.txt") if re.fullmatch("[a-f0-9]{32}", p.stem)]
    if len(files) != 1 or files[0].read_bytes() != files[0].stem.encode("ascii"):
        raise ValueError("Expected one matching IndexNow key file in dist/")
    return files[0]


def request(host, path, body=None):
    connection = http.client.HTTPSConnection(host, timeout=15)
    headers = {"User-Agent": f"Textbook-Publish/1.0 (+{SITE})"}
    if body is not None:
        headers["Content-Type"] = "application/json; charset=utf-8"
    try:
        connection.request("GET" if body is None else "POST", path, body=body, headers=headers)
        response = connection.getresponse()
        return response.status, response.read()
    finally:
        connection.close()


def verify_live(expected):
    deadline = time.monotonic() + 360
    pending = dict(expected)
    while pending:
        for path, content in list(pending.items()):
            try:
                status, data = request(HOST, PREFIX + path)
            except (OSError, http.client.HTTPException):
                continue
            if content is None:
                ready = status in (301, 308, 404, 410)
            else:
                ready = status == 200 and data == content
            if ready:
                del pending[path]
        if pending:
            names = ", ".join("key file" if p.endswith(".txt") else p for p in pending)
            if time.monotonic() >= deadline:
                raise SystemExit(f"Could not verify {names} on GitHub Pages. No URLs sent.")
            print(f"Waiting for GitHub Pages to serve {names}", flush=True)
            time.sleep(10)


def notify(before, submit):
    sitemap = (DIST / "sitemap.xml").read_bytes()
    selected = select_editions(sitemap, before)
    if not selected:
        print("No changes to textbook editions. No URLs sent.")
        return
    proof = proof_file()
    verify_live({proof.name: proof.read_bytes(), "sitemap.xml": sitemap, **selected})
    urls = [SITE + path for path in sorted(selected)]
    print("Verified live URLs", *urls, sep="\n", flush=True)
    if not submit:
        return

    payload = json.dumps({
        "host": HOST,
        "key": proof.stem,
        "keyLocation": SITE + proof.name,
        "urlList": urls,
    }).encode("utf-8")
    # Retry only deployment checks. A timeout here may follow a successful submission.
    status, _ = request("api.indexnow.org", "/indexnow", payload)
    if status not in (200, 202):
        raise SystemExit(f"IndexNow returned HTTP {status}")
    result = "accepted" if status == 200 else "received, key verification pending"
    print(f"IndexNow HTTP {status}: {len(urls)} URLs {result}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--since", help="Full commit SHA before the push")
    group.add_argument("--all", action="store_true", help="Check all editions in the sitemap")
    parser.add_argument("--submit", action="store_true", help="Submit the verified batch to IndexNow")
    args = parser.parse_args()
    notify(args.since, args.submit)
