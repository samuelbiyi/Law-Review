"""Decide whether the initial backfill is finished. If sources still have unfetched material, start
another run straight away (workflow_dispatch), up to MAX_CHAIN runs in a row. Writes data/backfill.json."""
import os
from common import DATA, load_json, save_json

MAX_CHAIN = int(os.environ.get("MAX_CHAIN", "12"))
st = load_json(DATA / "backfill.json", {"chain": 0, "complete": False, "history": []})
cases = load_json(DATA / "cases.json", {}).get("more", False)
inv = load_json(DATA / "inventory.json", {}).get("remaining", 0)
plac_failed = "PLAC LFN" not in open(DATA / "run_log.txt").read() if (DATA / "run_log.txt").exists() else True
deep = load_json(DATA / "deep_state.json", {}).get("priority_remaining", 0)
repos = load_json(DATA / "repos_state.json", {}).get("more", False)
fast = sum(load_json(DATA / f"{n}_state.json", {}).get("remaining", 0) for n in ("plain", "obligations", "status", "consolidate"))
fast += load_json(DATA / "deep_state.json", {}).get("all_remaining", 0)
try:  # AI work only keeps the chain going while this month's budget has room
    import review
    if review.spent() > review.CAP_OVERRIDE.get(review.month(), review.MONTHLY_CAP) - 1.5:
        fast = 0
except Exception:
    pass
regs = load_json(DATA / "regulators_state.json", {}).get("more", False)
repos = repos or fast > 0 or regs
more = bool(cases or inv or deep or repos)
st["chain"] = st["chain"] + 1 if more else 0
st["complete"] = not more
st["history"] = (st["history"] + [{"cases_more": cases, "inventory_remaining": inv, "deep_remaining": deep, "repositories_more": repos}])[-30:]
go = more and st["chain"] < MAX_CHAIN
save_json(DATA / "backfill.json", st)
print(f"backfill: cases_more={cases} inventory_remaining={inv} deep_remaining={deep} repositories_more={repos} chain={st['chain']} continue={go}")
with open(os.environ.get("GITHUB_OUTPUT", "/dev/null"), "a") as f:
    f.write(f"continue={'true' if go else 'false'}\n")
