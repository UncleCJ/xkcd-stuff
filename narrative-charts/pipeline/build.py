#!/usr/bin/env python3
"""Build the viewer's data for one film.

    python3 pipeline/build.py lww  annotations/lww_beats.json  sources/lww.txt  [annotations/lww_relations.json]

Writes data/<film>/lines.json, scenes.json, (relations.json) and film.json (copied from
annotations/<film>_film.json if present). The transcript is only read for scene lengths and
dialogue counts; it is never copied into data/.
"""
import json, os, shutil, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import layout, relations

def main(film, beats, transcript, rel=None):
    out = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data", film)
    os.makedirs(out, exist_ok=True)
    title, lines, scenes, crossings = layout.run(beats, transcript)
    json.dump(lines, open(os.path.join(out, "lines.json"), "w"), ensure_ascii=False)
    json.dump(scenes, open(os.path.join(out, "scenes.json"), "w"), ensure_ascii=False)
    if rel:
        json.dump(relations.run(beats, rel), open(os.path.join(out, "relations.json"), "w"), ensure_ascii=False, indent=0)
    meta = os.path.join(os.path.dirname(beats), f"{film}_film.json")
    if os.path.exists(meta):
        shutil.copy(meta, os.path.join(out, "film.json"))
    # keep the viewer's film menu up to date
    index = os.path.join(os.path.dirname(out), "films.json")
    films = json.load(open(index)) if os.path.exists(index) else []
    name = json.load(open(meta))["title"] if os.path.exists(meta) else title
    films = [f for f in films if f["id"] != film] + [{"id": film, "title": name}]
    json.dump(films, open(index, "w"), ensure_ascii=False, indent=1)
    print(f"{title}: {len(scenes)} beats, {len(lines)} line points, {crossings} crossings -> {out}", file=sys.stderr)

if __name__ == "__main__":
    if len(sys.argv) < 4:
        sys.exit(__doc__)
    main(*sys.argv[1:5])
