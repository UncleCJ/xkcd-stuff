# Narrative charts: xkcd #657-style storyline charts generated from scripts.
# Put the (non-distributable) scripts in sources/ as plain text first; see sources/README.md.

PY ?= uv run python

default: all

all: data/lww/lines.json data/hhgg/lines.json

data/lww/lines.json: annotations/lww_beats.json annotations/lww_relations.json annotations/lww_film.json sources/lww.txt pipeline/*.py
	$(PY) pipeline/build.py lww annotations/lww_beats.json sources/lww.txt annotations/lww_relations.json

data/hhgg/lines.json: annotations/hhgg_beats.json annotations/hhgg_film.json sources/hhgg.txt pipeline/*.py
	$(PY) pipeline/build.py hhgg annotations/hhgg_beats.json sources/hhgg.txt

# raw extraction, to start annotating a new script
extract-%: sources/%.txt
	@if grep -q '^Scene:' $<; then $(PY) pipeline/extract_transcript.py $<; else $(PY) pipeline/extract_screenplay.py $<; fi

serve:
	@echo "Open http://localhost:8000/viewer/?film=lww"
	$(PY) -m http.server -d . 8000

.PHONY: default all serve
