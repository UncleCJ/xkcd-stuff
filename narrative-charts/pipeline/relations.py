"""Step 3 (optional): an annotated relation list -> rows for the 'who knows what' network.
Each relation holds from beat 'from' to beat 'to' (inclusive; null = to the end).
A merge turns an abstract node into a character from a given beat (the reveal)."""
import json, sys

def run(beats_path, rel_path):
    beats = json.load(open(beats_path, encoding="utf-8"))
    rel = json.load(open(rel_path, encoding="utf-8"))
    names = {**beats["codes"], **rel["ideas"]}
    kind = lambda c: "audience" if c == "AU" else ("idea" if c in rel["ideas"] else "character")
    last = len(beats["beats"]) - 1
    rows = []
    for s, r, o, a, b, note in rel["relations"]:
        rows.append({"subject": names[s], "relation": r, "object": names[o], "from": a, "to": last if b is None else b,
                     "note": note, "subject_kind": kind(s), "object_kind": kind(o)})
    for x, y, at, note in rel.get("merges", []):
        rows.append({"subject": names[x], "relation": "turns out to be", "object": names[y], "from": at, "to": last,
                     "note": note, "subject_kind": kind(x), "object_kind": kind(y)})
    return rows

if __name__ == "__main__":
    json.dump(run(sys.argv[1], sys.argv[2]), sys.stdout, ensure_ascii=False)
