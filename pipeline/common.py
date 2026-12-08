"""Shared paths and helpers."""
import hashlib, json, os, re, time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
LAWS = DATA / "laws"          # one JSON per law: meta + sections
RAW = DATA / "raw"            # raw text as fetched
SITE = ROOT / "site"
for p in (DATA, LAWS, RAW):
    p.mkdir(parents=True, exist_ok=True)


def slugify(s: str) -> str:
    s = re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-")
    return s[:120]


def sha(s: str) -> str:
    return hashlib.sha256(s.encode()).hexdigest()[:16]


def load_json(p, default=None):
    p = Path(p)
    if not p.exists():
        return default
    return json.loads(p.read_text())


def save_json(p, obj):
    Path(p).write_text(json.dumps(obj, indent=1, ensure_ascii=False))


def http_get(url, tries=5, timeout=60, **kw):
    """GET with exponential backoff for transient failures."""
    import requests
    headers = {"User-Agent": "NigeriaLawAudit/0.1 (research; contact via repo)"}
    last = None
    for i in range(tries):
        try:
            r = requests.get(url, headers=headers, timeout=timeout, **kw)
            if r.status_code in (429, 500, 502, 503, 504):
                raise RuntimeError(f"HTTP {r.status_code}")
            r.raise_for_status()
            return r
        except Exception as e:  # noqa
            last = e
            time.sleep(min(60, 2 ** i * 3))
    raise RuntimeError(f"GET failed {url}: {last}")


def registry():
    return load_json(DATA / "registry.json", {})


def save_registry(reg):
    save_json(DATA / "registry.json", dict(sorted(reg.items())))
