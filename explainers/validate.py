import json, re, sys
ICONS = set("person people laptop code git pipeline cloud server database shield lock key doc check alert chart chat clock gear search mail phone globe building money robot flag list eye bug".split())
MARK = re.compile(r"\[\[([a-z0-9-]+)\|([^\]]+)\]\]")

def body_strings(d):
    out = []
    w = d["what"]; out += [w["answer"], w["category"], w.get("analogy", ""), w.get("analogy_breaks", "")]
    y = d["why"]; out += [y["answer"], *y["paragraphs"], *y["gains"], *y["costs"], y.get("before", ""), y.get("after", "")]
    out.append(d["who"]["answer"])
    for p in d["who"]["personas"]: out += [p["interaction"], p["cares"]]
    h = d["how"]; out += [h["answer"], *h["walk"], *h.get("edge_cases", [])]
    n = d["when"]; out += [n["answer"], *n["fit"], *n["nofit"], n["alternative"]]
    e = d["example"]; out += [e["answer"], *e["story"]]
    return out

def check(path):
    errs = []
    try:
        d = json.load(open(path))
    except Exception as e:
        return [f"JSON does not parse: {e}"]
    for k in ["nid", "name", "what", "context", "why", "who", "how", "when", "example", "glossary", "sources", "source_note"]:
        if k not in d: errs.append(f"missing {k}")
    if errs: return errs
    try:
        bs = body_strings(d)
    except KeyError as e:
        return [f"missing field {e}"]
    if not 3 <= len(d["context"]["boxes"]) <= 5: errs.append("context.boxes must be 3 to 5")
    for b in d["context"]["boxes"]:
        if len(b["label"]) > 24: errs.append(f"context label too long: {b['label']}")
        if b.get("side") not in ("left", "right"): errs.append("context box side must be left or right")
    if len(d["context"]["center"]) > 26: errs.append("context.center too long")
    ps = d["who"]["personas"]
    if not 3 <= len(ps) <= 5: errs.append("need 3 to 5 personas")
    for p in ps:
        if p["icon"] not in ICONS: errs.append(f"bad icon {p['icon']}")
    h = d["how"]
    if not 2 <= len(h["zones"]) <= 4: errs.append("need 2 to 4 zones")
    if not 4 <= len(h["steps"]) <= 10: errs.append("need 4 to 10 steps")
    if len(h["walk"]) != len(h["steps"]): errs.append("walk must have one line per step")
    for i, s in enumerate(h["steps"]):
        if s["icon"] not in ICONS: errs.append(f"bad icon {s['icon']}")
        if not 0 <= s["zone"] < len(h["zones"]): errs.append(f"step {i+1} zone out of range")
        if len(s["title"]) > 20: errs.append(f"step {i+1} title too long: {s['title']}")
        if len(s["detail"]) > 36: errs.append(f"step {i+1} detail too long: {s['detail']}")
        if len(s.get("arrow", "")) > 18: errs.append(f"step {i+1} arrow too long")
        if len(s.get("person", "") or "") > 22: errs.append(f"step {i+1} person label too long")
    for t in d["example"]["timeline"]:
        if len(t["when"]) > 14: errs.append(f"timeline when too long: {t['when']}")
        if len(t["what"]) > 44: errs.append(f"timeline what too long: {t['what']}")
    gl = {g["slug"] for g in d["glossary"]}
    used = set()
    for s in bs:
        for m in MARK.finditer(s): used.add(m.group(1))
        if "\u2014" in s or "\u2013" in s: errs.append("dash character found: " + s[:60])
    for u in sorted(used - gl): errs.append(f"marked term has no glossary entry: {u}")
    for g in sorted(gl - used): errs.append(f"glossary entry never marked in body: {g}")
    words = sum(len(MARK.sub(lambda m: m.group(2), s).split()) for s in bs)
    if words < 600 or words > 1300: errs.append(f"body is {words} words; aim for 700 to 1,100")
    if not d["sources"]: errs.append("no sources")
    return errs

if __name__ == "__main__":
    import glob, os
    bad = 0
    paths = sys.argv[1:] or sorted(glob.glob(os.path.join(os.path.dirname(__file__), "content", "*.json")))
    for p in paths:
        e = check(p)
        if e or sys.argv[1:]:
            print(p, "OK" if not e else "\n  " + "\n  ".join(e))
        bad += bool(e)
    print(f"{len(paths)} explainers checked, {bad} with errors")
    sys.exit(1 if bad else 0)
