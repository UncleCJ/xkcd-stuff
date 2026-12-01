"""Step 1 for proper screenplays: numbered scene headings, ALL-CAPS speaker cues.
Lines like '12  INT. VOGON BRIDGE - NIGHT  12'; 'CONTINUED' lines are not new scenes."""
import re, sys
from collections import Counter

HEAD = re.compile(r"^\s*(\d+)[A-Z]?\s+(?!CONTINUED)(\S.*?)(?:\s+\d+[A-Z]?\s*)?$")
CUE = re.compile(r"^\s*([A-Z][A-Z0-9 .'\-]{1,30}?)\s*(\((?:V\.O\.|O\.S\.|CONT'D|O\.C\.|[^)]*)\))*\s*$")
NOT_CUES = {"CONTINUED", "CUT TO", "FADE IN", "FADE OUT", "THE END", "CONTINUED:", "BACK TO SCENE"}

def parse(path, aliases=None):
    aliases = aliases or {}
    scenes, cur, last_num = [], None, None
    for n, raw in enumerate(open(path, encoding="utf-8"), 1):
        line = raw.replace("\t", " ").rstrip()
        if not line.strip():
            continue
        m = HEAD.match(line)
        if m and not CUE.match(line):
            num = int(m.group(1))
            if num != last_num:                    # a repeated number is the same scene
                cur = {"num": num, "title": m.group(2).strip(), "line": n, "chars": 0,
                       "speakers": Counter(), "mentions": Counter()}
                scenes.append(cur); last_num = num
            continue
        if cur is None:
            continue
        cur["chars"] += len(line.strip())
        c = CUE.match(line)
        if c and c.group(1).strip() not in NOT_CUES and len(line.strip()) < 45:
            name = aliases.get(c.group(1).strip(), c.group(1).strip())
            cur["speakers"][name] += 1
        else:
            for a, name in aliases.items():
                if re.search(r"\b" + re.escape(a.title()) + r"\b", line) or re.search(r"\b" + re.escape(a) + r"\b", line):
                    cur["mentions"][name] += 1
    return scenes

ALIASES = {"ARTHUR": "Arthur", "FORD": "Ford", "ZAPHOD": "Zaphod", "TRILLIAN": "Trillian", "MARVIN": "Marvin",
    "SLARTIBARTFAST": "Slartibartfast", "SLARTI": "Slartibartfast", "HUMMA KAVULA": "Humma Kavula", "HUMMA": "Humma Kavula",
    "QUESTULAR": "Questular", "JELTZ": "Jeltz", "KWALTZ": "Kwaltz", "DEEP THOUGHT": "Deep Thought",
    "LUNKWILL": "Lunkwill", "FOOK": "Fook", "BENJY MOUSE": "Benjy", "BENJY": "Benjy", "FRANKIE MOUSE": "Frankie",
    "FRANKIE": "Frankie", "FRANKY MOUSE": "Frankie", "FRANKY": "Frankie", "FRAHKY MOUSE": "Frankie",
    "TRICIA": "Trillian", "HUMKA KAVULA": "Humma Kavula", "EDDIE": "Eddie", "PROSSER": "Mr. Prosser", "MR. PROSSER": "Mr. Prosser", "BARMAN": "Barman"}

if __name__ == "__main__":
    for s in parse(sys.argv[1], ALIASES):
        sp = {k: v for k, v in s["speakers"].items() if k in ALIASES.values()}
        other = {k: v for k, v in s["speakers"].items() if k not in ALIASES.values()}
        mn = {k: v for k, v in s["mentions"].items() if k not in sp}
        print(f"{s['num']:3d} L{s['line']:<5} {s['chars']:5d} {s['title'][:40]:40} | {sp} | +{mn} | other {dict(other)}"[:330])
