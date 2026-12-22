"""Download JPL Solar System Dynamics' three planetary satellite tables into archive/.
    python3 scripts/fetch.py        (standard library only)

One request at a time, as JPL's fair use policy asks. Writes the pages as served and
archive/sources.json (URL, bytes, sha256, date).
"""
import datetime, hashlib, json, pathlib, time, urllib.request

ARCHIVE = pathlib.Path(__file__).resolve().parent.parent / "archive"
UA = "datahub-commons-refresh/1.0 (+https://github.com/datasets; hello@datahub.io)"
PAGES = {  # file: (URL, text that must be on the page)
    "discovery.html": ("https://ssd.jpl.nasa.gov/sats/discovery.html", "sat-discovery-planet"),
    "phys_par.html": ("https://ssd.jpl.nasa.gov/sats/phys_par/", 'id="sat_phys_par"'),
    "elem.html": ("https://ssd.jpl.nasa.gov/sats/elem/", 'id="sat_elem"'),
}


def get(url):
    for attempt in range(1, 6):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": UA}), timeout=60) as r:
                return r.read()
        except Exception as e:  # noqa: BLE001 - retry network errors, then fail loudly
            if attempt == 5:
                raise SystemExit(f"fetch: {url}: {e}")
            time.sleep(10 * attempt)


pages = {}
for name, (url, marker) in PAGES.items():
    body = get(url)
    if marker.encode() not in body:
        raise SystemExit(f"fetch: {url} does not look like the moon table ({marker!r} not found)")
    pages[name] = (url, body)
    time.sleep(1)
files = []
for name, (url, body) in pages.items():
    (ARCHIVE / name).write_bytes(body)
    files.append({"name": name, "url": url, "bytes": len(body), "sha256": hashlib.sha256(body).hexdigest()})
    print(name, len(body))
meta = {"retrieved": datetime.date.today().isoformat(), "userAgent": UA, "files": files}
(ARCHIVE / "sources.json").write_text(json.dumps(meta, indent=2) + "\n")
