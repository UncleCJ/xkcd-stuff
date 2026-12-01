"""Turn `pdftotext` output of a prose book into Markdown: one paragraph per line, headings as #.

    pdftotext book.pdf raw.txt
    python3 pipeline/clean_pdftotext.py raw.txt "Illuminatus! Trilogy" > sources/illuminatus.md

The PDF this was written for (a browser print of a web page) has no blank lines or indents
between paragraphs, so a paragraph ends where a line is clearly shorter than the full width.
That misses paragraphs whose last line happens to be full, and splits nothing else: good
enough for segmenting, not for typesetting.
"""

import re
import sys

HEADINGS = [
    (re.compile(r"^BOOK [A-Z]+: "), "#"),
    (re.compile(r"^THE [A-Z]+ TRIP, OR "), "##"),
    (re.compile(r"^APPENDIX [A-Z]+: "), "##"),
]


def heading(line):
    for pattern, marks in HEADINGS:
        if pattern.match(line):
            return f"{marks} {line}"
    return None


def clean(text, page_header):
    lines = []
    for page in text.split("\f"):
        page_lines = page.split("\n")
        if page_lines and page_lines[0].strip() == page_header:
            page_lines = page_lines[1:]
        lines.extend(page_lines)

    width = sorted(len(l) for l in lines if l)[int(0.9 * sum(1 for l in lines if l))]
    short = width - 12

    paragraphs, current = [], []

    def flush():
        if current:
            paragraphs.append(" ".join(current))
            current.clear()

    for raw in lines:
        line = raw.strip()
        if not line:
            flush()
            continue
        h = heading(line)
        if h:
            flush()
            paragraphs.append(h)
            continue
        if current and current[-1].endswith("-") and line[:1].islower():
            current[-1] = current[-1][:-1] + line
        else:
            current.append(line)
        if len(raw) < short:
            flush()
    flush()
    return "\n\n".join(paragraphs) + "\n"


if __name__ == "__main__":
    path, page_header = sys.argv[1], sys.argv[2]
    with open(path, encoding="utf-8") as f:
        sys.stdout.write(clean(f.read(), page_header))
