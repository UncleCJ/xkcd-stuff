"""Step 2 of the pipeline: annotated beats -> storyline layout (xkcd-style).

Input : beats JSON (each beat = list of groups of characters at a location)
Output: one row per (character, beat) with a y position, plus one row per beat.

Layout = 1) who is where (off-screen characters wait together, by place),
         2) ordering by barycenter sweeps to reduce crossings,
         3) y positions by a linear program that minimizes total vertical movement
            (L1, so lines stay dead straight between moves), plus a little compactness.
Optionally the transcript gives each beat a length (characters of text), used as
a stand-in for screen time when the chart sizes its columns."""
import json, sys, itertools, re
import numpy as np
from scipy.optimize import linprog
from scipy.sparse import lil_matrix

GAP, STEP = 2.4, 1.0          # space between groups / between lines in a group
STEP_OFF = 1.4                # off-screen characters sit loosely, not bundled

def load(path):
    d = json.load(open(path, encoding="utf-8"))
    codes = d["codes"]
    realms = d.get("realms", {})                  # {lower realm name: [places]}; drawn below the rest
    lower_name = next(iter(realms), "Below")
    england = set(realms.get(lower_name, []))
    names = (d.get("upper_realm", "Elsewhere"), lower_name)
    beats = []
    for b in d["beats"]:
        groups = [{"at": at, "who": [codes[c] for c in who.split()]} for at, who in b["groups"]]
        beats.append({**b, "groups": groups,
                      "exit": [codes[c] for c in b.get("exit", "").split()],
                      "dies": [codes[c] for c in b.get("dies", "").split()],
                      "moves": {codes[c]: at for at, who in b.get("moves", {}).items() for c in who.split()},
                      "state": {codes[c]: s for c, s in b.get("state", {}).items()}})
    return d["title"], beats, england, names

def columns(beats, england):
    """Per beat: list of groups incl. 'offscreen' groups of characters not shown.
    A line ends at the character's last on-screen beat (or an explicit exit)."""
    last_seen = {}
    for t, b in enumerate(beats):
        for g in b["groups"]:
            for c in g["who"]:
                last_seen[c] = t
    alive, last_group, state, cols = set(), {}, {}, []
    for t, b in enumerate(beats):
        col = []
        for c, at in b["moves"].items():           # off-screen relocation ("meanwhile, they left Earth")
            if c in last_group:
                last_group[c] = (last_group[c][0], at)
        for gi, g in enumerate(b["groups"]):
            gid = f"{t}.{gi}"
            for c in g["who"]:
                alive.add(c); last_group[c] = (gid, g["at"])
            col.append({"id": gid, "at": g["at"], "who": list(g["who"]), "on": True})
        shown = {c for g in b["groups"] for c in g["who"]}
        off = {}
        for c in sorted(alive - shown):
            at = last_group[c][1]          # off-screen characters wait together, by place
            off.setdefault(at, {"id": f"{t}.off.{at}", "at": at, "who": [], "on": False})["who"].append(c)
        col += off.values()
        for g in col:
            g["england"] = g["at"] in england
        events = {c: "dies" for c in b["dies"]}
        for c, st in b["state"].items():
            if st == "dead": events[c] = "dies"
            elif st == "stone": events[c] = "stone"
            elif st == "alive" and state.get(c) in ("dead", "stone"): events[c] = "returns"
        state.update(b["state"])
        cols.append({"groups": col, "state": dict(state), "events": events})
        alive -= set(b["exit"]) | {c for c, last in last_seen.items() if last == t}
    return cols

def ranks(col):
    return {c: i for i, c in enumerate(c for g in col["groups"] for c in g["who"])}

def place_of(at):
    """'Witch's castle (outside)' and 'Witch's castle' are the same place for ordering."""
    return re.sub(r"\s*\(.*?\)\s*$", "", at)

def order_column(col, ref):
    """Barycenter ordering against a reference ranking; Narnia above England,
    and groups at the same place (incl. those waiting off screen there) kept adjacent."""
    big = 1e6
    def bary(cs):
        r = [ref[c] for c in cs if c in ref]
        return sum(r) / len(r) if r else big
    for g in col["groups"]:
        g["who"].sort(key=lambda c: ref.get(c, big))
    by_place = {}
    for g in col["groups"]:
        by_place.setdefault(place_of(g["at"]), []).extend(g["who"])
    place_bary = {p: bary(who) for p, who in by_place.items()}
    col["groups"].sort(key=lambda g: (g["england"], place_bary[place_of(g["at"])], place_of(g["at"]), bary(g["who"])))

def crossings(cols):
    n = 0
    for a, b in zip(cols, cols[1:]):
        ra, rb = ranks(a), ranks(b)
        common = [c for c in ra if c in rb]
        n += sum(1 for x, y in itertools.combinations(common, 2)
                 if (ra[x] - ra[y]) * (rb[x] - rb[y]) < 0)
    return n

def sweep(cols, iters=8):
    best, best_n = json.dumps(cols), crossings(cols)
    for _ in range(iters):
        for t in range(1, len(cols)):
            order_column(cols[t], ranks(cols[t - 1]))
        for t in range(len(cols) - 2, -1, -1):
            order_column(cols[t], ranks(cols[t + 1]))
        n = crossings(cols)
        if n < best_n:
            best, best_n = json.dumps(cols), n
    return json.loads(best), best_n

def pav(targets, weights):
    """Weighted isotonic (non-decreasing) regression, pool-adjacent-violators."""
    blocks = []
    for y, w in zip(targets, weights):
        blocks.append([y * w, w, 1])
        while len(blocks) > 1 and blocks[-2][0] / blocks[-2][1] > blocks[-1][0] / blocks[-1][1]:
            s, w2, n = blocks.pop()
            blocks[-1][0] += s; blocks[-1][1] += w2; blocks[-1][2] += n
    out = []
    for s, w, n in blocks:
        out += [s / w] * n
    return out

def place(col, neighbours):
    """Positions of a column's groups, as close as allowed to neighbours' y."""
    offs, cum, targets, weights = [], 0.0, [], []
    for g in col["groups"]:
        offs.append(cum)
        step = STEP if g["on"] else STEP_OFF
        ys = [nb[c] - i * step for nb in neighbours for i, c in enumerate(g["who"]) if c in nb]
        targets.append(sum(ys) / len(ys) - cum if ys else None)
        weights.append(len(ys) or 1e-3)
        cum += (len(g["who"]) - 1) * step + GAP
    known = [t for t in targets if t is not None]
    fill = sum(known) / len(known) if known else 0.0
    q = pav([fill if t is None else t for t in targets], weights)
    ys = {}
    for g, o, qq in zip(col["groups"], offs, q):
        for i, c in enumerate(g["who"]):
            ys[c] = qq + o + i * (STEP if g["on"] else STEP_OFF)
    return ys

def positions(cols, iters=20):
    y = [place(c, []) for c in cols]
    for _ in range(iters):
        for t in range(len(cols)):
            nb = [y[t - 1]] if t else []
            nb += [y[t + 1]] if t + 1 < len(cols) else []
            y[t] = place(cols[t], nb)
    lo = min(v for col in y for v in col.values())
    return [{c: round(v - lo, 3) for c, v in col.items()} for col in y]


def positions_lp(cols, w_on=1.0, w_off=2.0, compact=0.3):
    """Group tops p minimizing sum |y(c,t+1) - y(c,t)| (off-screen weighted more) + compact*height."""
    gvar, offs, heights, order = {}, {}, {}, []
    for t, col in enumerate(cols):
        for g in col["groups"]:
            k = (t, g["id"]); gvar[k] = len(gvar); order.append(k)
            step = STEP if g["on"] else STEP_OFF
            for i, c in enumerate(g["who"]):
                offs[(t, c)] = (k, i * step, g["on"])
            heights[k] = (len(g["who"]) - 1) * step
    pairs = []
    for t in range(len(cols) - 1):
        for (tt, c), (k, o, on) in list(offs.items()):
            if tt == t and (t + 1, c) in offs:
                k2, o2, on2 = offs[(t + 1, c)]
                pairs.append((k, o, k2, o2, w_on if (on and on2) else w_off))
    nP, nE = len(gvar), len(pairs)
    H = nP + nE                                   # index of the height variable
    cost = np.zeros(nP + nE + 1); cost[nP:nP + nE] = [p[4] for p in pairs]; cost[H] = compact * len(cols)
    rows = []                                     # A_ub x <= b_ub
    for j, (k, o, k2, o2, w) in enumerate(pairs):
        d = o2 - o                                # y2 - y1 = p2 - p1 + d
        rows.append(({gvar[k2]: 1, gvar[k]: -1, nP + j: -1}, -d))
        rows.append(({gvar[k2]: -1, gvar[k]: 1, nP + j: -1}, d))
    for t, col in enumerate(cols):
        ks = [(t, g["id"]) for g in col["groups"]]
        for a, b in zip(ks, ks[1:]):              # p_b >= p_a + h_a + GAP
            rows.append(({gvar[a]: 1, gvar[b]: -1}, -(heights[a] + GAP)))
        rows.append(({gvar[ks[-1]]: 1, H: -1}, -heights[ks[-1]]))
    A = lil_matrix((len(rows), nP + nE + 1)); b = np.zeros(len(rows))
    for r, (coef, rhs) in enumerate(rows):
        for v, x in coef.items(): A[r, v] = x
        b[r] = rhs
    res = linprog(cost, A_ub=A.tocsr(), b_ub=b, bounds=[(0, None)] * (nP + nE + 1), method="highs")
    if not res.success:
        raise RuntimeError(res.message)
    p = res.x
    ys = []
    for t, col in enumerate(cols):
        ys.append({c: round(float(p[gvar[k]] + o), 3) for (tt, c), (k, o, on) in offs.items() if tt == t})
    return ys

def scene_sizes(transcript):
    """{scene id: characters of text}. Screenplays (numbered scenes) use their scene numbers,
    'Scene:' transcripts their running index."""
    text = open(transcript, encoding="utf-8").read()
    if "Scene:" in text:
        import extract_transcript as extract
        scenes = extract.parse(transcript)
        lines = text.split("\n")
        starts = [s["line"] for s in scenes] + [len(lines) + 1]
        return {i: sum(len(l) for l in lines[a - 1:b - 1]) for i, (a, b) in enumerate(zip(starts, starts[1:]))}
    import extract_screenplay
    out = {}
    for s in extract_screenplay.parse(transcript):
        out[s["num"]] = out.get(s["num"], 0) + s["chars"]
    return out

def scene_speakers(transcript):
    """{scene id: Counter(character -> lines of dialogue)}, from the same extractors."""
    text = open(transcript, encoding="utf-8").read()
    if "Scene:" in text:
        import extract_transcript as extract
        return {i: s["speakers"] for i, s in enumerate(extract.parse(transcript))}
    import extract_screenplay
    out = {}
    for s in extract_screenplay.parse(transcript, extract_screenplay.ALIASES):
        out.setdefault(s["num"], __import__("collections").Counter()).update(s["speakers"])
    return out

def beat_speech(beats, transcript):
    """{(beat, character): lines spoken}, counted only for characters on screen in that beat;
    a scene split over several beats is shared by its 'share' weights."""
    spk = scene_speakers(transcript)
    ids = lambda b: b["scene"] if isinstance(b["scene"], list) else [b["scene"]]
    users = {}
    for b in beats:
        for i in ids(b):
            users.setdefault(i, []).append(b)
    out = {}
    for t, b in enumerate(beats):
        here = {c for g in b["groups"] for c in g["who"]}
        for i in ids(b):
            share = b.get("share", 1 / len(users[i]))
            for c, n in spk.get(i, {}).items():
                if c in here:
                    out[(t, c)] = out.get((t, c), 0) + n * share
    return {k: round(v, 1) for k, v in out.items()}

def beat_lengths(beats, transcript):
    """Characters of transcript text per beat; a split scene is shared by its 'share' weights."""
    size = scene_sizes(transcript)
    ids = lambda b: b["scene"] if isinstance(b["scene"], list) else [b["scene"]]
    users = {}
    for b in beats:
        for i in ids(b):
            users.setdefault(i, []).append(b)
    out = []
    for b in beats:
        total = 0
        for i in ids(b):
            share = b.get("share", 1 / len(users[i]))
            total += size.get(i, 0) * share
        out.append(round(total))
    return out

def run(path, transcript=None):
    title, beats, england, (upper_name, lower_name) = load(path)
    cols, n = sweep(columns(beats, england))
    ys = positions_lp(cols)
    lengths = beat_lengths(beats, transcript) if transcript else [1] * len(beats)
    speech = beat_speech(beats, transcript) if transcript else {}
    lines, scenes = [], []
    for t, (b, col) in enumerate(zip(beats, cols)):
        for g in col["groups"]:
            for c in g["who"]:
                lines.append({"character": c, "beat": t, "y": ys[t][c], "group": g["id"],
                              "location": g["at"], "onscreen": g["on"],
                              "realm": lower_name if g["england"] else upper_name,
                              "state": col["state"].get(c, "alive"),
                              "event": col["events"].get(c, ""),
                              "spoken": speech.get((t, c), 0) if g["on"] else 0})
        scenes.append({"beat": t, "title": b["title"],
                       "script_scene": ", ".join(map(str, b["scene"])) if isinstance(b["scene"], list) else b["scene"],
                       "locations": " / ".join(g["at"] for g in b["groups"]),
                       "length": lengths[t], "note": b.get("note", "")})
    return title, lines, scenes, n

if __name__ == "__main__":
    title, lines, scenes, n = run(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else None)
    print(f"{title}: {len(scenes)} beats, {len(lines)} line points, {n} crossings", file=sys.stderr)
    json.dump({"lines": lines, "scenes": scenes}, sys.stdout, ensure_ascii=False)
