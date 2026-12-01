"""Step 1 of the pipeline: screenplay/transcript -> raw scenes with characters.
Works on 'Speaker: line' transcripts with 'Scene:' headings."""
import re, json, sys
from collections import Counter, OrderedDict

ALIASES = {
    "Peter": ["Peter"], "Susan": ["Susan"], "Edmund": ["Edmund", "Ed"], "Lucy": ["Lucy"],
    "Mrs. Pevensie": ["Mrs. Pevensie", "Mrs Pevensie"],
    "Professor Kirke": ["Professor Kirke", "Professor"],
    "Mrs. Macready": ["Mrs. Macready", "Mrs Macready", "Macready"],
    "Tumnus": ["Mr. Tumnus", "Mr Tumnus", "Tumnus", "Faun"],
    "Mr. Beaver": ["Mr. Beaver", "Mr Beaver"], "Mrs. Beaver": ["Mrs. Beaver", "Mrs Beaver"],
    "White Witch": ["White Witch", "Witch", "Jadis"],
    "Ginarrbrik": ["Ginarrbrik", "Dwarf"], "Maugrim": ["Maugrim"], "Fox": ["Fox"],
    "Aslan": ["Aslan"], "Father Christmas": ["Father Christmas"],
    "Oreius": ["Oreius"], "Otmin": ["General Otmin", "Otmin"],
}
lookup = {a: c for c, al in ALIASES.items() for a in al}
alias_re = "|".join(sorted(map(re.escape, lookup), key=len, reverse=True))
SPEAKER = re.compile(r"(?:^|(?<=[.!?)\"”] ))(" + alias_re + r")(?: \([^)]*\))?\s*[:;]")
MENTION = re.compile(r"\b(" + alias_re + r")\b")

def stage_text(line):
    """Text that describes action (parentheses, or lines without a speaker)."""
    parts = re.findall(r"\(([^)]*)\)", line)
    if not SPEAKER.search(line) and ":" not in line[:40]:
        parts.append(line)
    return " ".join(parts)

def parse(path):
    scenes, cur = [], None
    for n, line in enumerate(open(path, encoding="utf-8"), 1):
        line = line.strip()
        if not line: continue
        if line.startswith("Scene:"):
            cur = {"title": line[6:].strip(), "line": n, "speakers": Counter(), "present": Counter()}
            scenes.append(cur); continue
        if cur is None: continue
        for m in SPEAKER.finditer(line):
            cur["speakers"][lookup[m.group(1)]] += 1
        for m in MENTION.finditer(stage_text(line)):
            cur["present"][lookup[m.group(1)]] += 1
    return scenes

if __name__ == "__main__":
    for i, s in enumerate(parse(sys.argv[1])):
        print(f"{i:2d} L{s['line']:<5}{s['title'][:45]:45} | speak: {dict(s['speakers'])} | dir: {dict(s['present'])}")
