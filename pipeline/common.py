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


def apply_consolidation(lid, law):
    """Overlay verified amendments (data/consolidated/<lid>.json) on a law's sections, keeping the original wording
    in text_original. Idempotent; returns True if anything changed."""
    store = load_json(DATA / "consolidated" / f"{lid}.json", {})
    if not store.get("sections"):
        return False
    changed = False
    have = {s["num"]: s for s in law.get("sections", [])}
    for num, c in store["sections"].items():
        s = have.get(num)
        if s is None:
            if c["action"] == "repealed":
                continue
            s = {"num": num, "heading": "", "text": "", "inserted": True}
            law["sections"].append(s); have[num] = s
            changed = True
        if "text_original" not in s and not s.get("inserted"):
            s["text_original"] = s["text"]
        new = c["text"] or "[Repealed]"
        if s["text"] != new or s.get("amended_by") != c["by_law"]:
            s["text"], s["amended_by"], s["amended_year"], s["amend_action"] = new, c["by_law"], c.get("year"), c["action"]
            changed = True
    if changed:
        def key(s):
            m = re.match(r"(\d+)([A-Z]*)", s["num"])
            return (0, int(m.group(1)), m.group(2)) if m else (1, 0, s["num"])
        law["sections"].sort(key=key)
        law["consolidated"] = store.get("by", [])
    return changed


_STATUS = None


def workable(lid):
    """Analyse a law's issues only once it is confirmed in force (pipeline/status.py)."""
    global _STATUS
    if _STATUS is None:
        _STATUS = load_json(DATA / "status_check.json", {})
    return (_STATUS.get(lid) or {}).get("final") == "in_force"
