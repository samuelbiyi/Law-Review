"""Shared runner for budget-paced batch jobs: finish batches left from earlier runs, then submit new work."""
from common import DATA, load_json, save_json
import review
from review import submit, collect, fit_budget, parse_json


def run(name, build, apply, limit):
    """build(state, limit) -> list of (custom_id, params, meta); apply(meta, json) -> bool."""
    if not review.KEY:
        print(f"{name}: no API key"); return
    path = DATA / f"{name}_state.json"
    st = load_json(path, {"pending": {}, "done": []})
    got = 0
    for bid, meta in list(st["pending"].items()):
        res = collect(bid)
        if res is None:
            continue
        for cid, text in res.items():
            j = parse_json(text)
            if j is not None and cid in meta and apply(meta[cid], j):
                got += 1
        st["done"] += [m.get("key") for m in meta.values() if m.get("key")]
        del st["pending"][bid]
        save_json(path, st)
    if not st["pending"]:
        work, seen = [], set()
        for c, p, m in build(st, limit):  # batch ids must be unique; output capped at the model limit
            base, k = c[:56], 1
            while c in seen:
                c = f"{base}-{k}"; k += 1
            seen.add(c)
            p["max_tokens"] = min(p.get("max_tokens", 4000), 16000)
            work.append((c, p, m))
        reqs = fit_budget([{"custom_id": c, "params": p} for c, p, _ in work])
        metas = {c: m for c, _, m in work}
        if reqs:
            bid = submit(reqs)
            meta = {r["custom_id"]: metas[r["custom_id"]] for r in reqs}
            print(f"{name}: submitted {len(reqs)} requests")
            res = collect(bid)
            if res is None:
                st["pending"][bid] = meta
            else:
                for cid, text in res.items():
                    j = parse_json(text)
                    if j is not None and apply(meta.get(cid, {}), j):
                        got += 1
                st["done"] += [m.get("key") for m in meta.values() if m.get("key")]
    save_json(path, st)
    print(f"{name}: +{got} results")
    return got
