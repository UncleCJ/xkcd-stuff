# Narrative charts

Generated versions of xkcd #657, [Movie Narrative Charts](https://xkcd.com/657/): every character
is a line, time runs left to right, and lines run together when characters share a scene. Plus two
networks of the same story: who shares scenes with whom (characters, scenes and places, with a time
slider), and who knows what (knowledge, belief and intent, with the audience as an actor).

Charts so far: *The Lion, the Witch and the Wardrobe* (2005 film, fan transcript) and *The
Hitchhiker's Guide to the Galaxy* (2005 film, 3rd revised draft screenplay, 2003).

## Quick start

    pip install -r requirements.txt
    # put the scripts in sources/ as text (see sources/README.md), the font in fonts/ (fonts/README.md)
    make            # rebuild data/ from annotations/ + sources/
    make serve      # then open http://localhost:8000/viewer/?film=lww

`data/` is committed, so `make serve` works without the sources.

## Pipeline

    sources/<film>.txt ──extract──▶ raw scenes ──(hand annotation)──▶ annotations/<film>_beats.json
                                                                             │
                                          annotations/<film>_relations.json  │
                                                         │                   ▼
                                                         └──────▶ pipeline/build.py ──▶ data/<film>/*.json ──▶ viewer/

1. **Extract** (`pipeline/extract_transcript.py`, `pipeline/extract_screenplay.py`): scenes, and who
   speaks or is named in each. Transcripts with `Scene:` headings and `Name: line` dialogue, or proper
   screenplays with numbered scenes and capitalised speaker cues. `make extract-<film>` prints them.
2. **Annotate** (by hand, model-assisted): turn raw scenes into story beats, a list of groups
   (place + who) per beat. This is where scenes get split or merged, silent characters added,
   aliases merged (Tricia is Trillian), deaths and petrifications marked. Format below.
3. **Layout** (`pipeline/layout.py`): off-screen characters wait together by place; barycenter
   sweeps order the lines to cut crossings (Narnia/space above England/Earth, groups at the same
   place kept adjacent); a linear program (scipy HiGHS) places them to minimise total vertical
   movement, so lines stay straight between moves. Also computes each beat's length (characters of
   script, used as screen time) and dialogue per character per beat (line thickness).
4. **Relations** (`pipeline/relations.py`, optional): turns a relation list into the
   "who knows what" network's rows.
5. **View** (`viewer/index.html`): a single static page with d3, reading `data/<film>/`.

## Annotation formats

`annotations/<film>_beats.json`

```json
{
  "title": "...",
  "codes": {"L": "Lucy", "T": "Tumnus"},
  "realms": {"England": ["London", "The Professor's house"]},   // lower realm, drawn at the bottom
  "upper_realm": "Narnia",
  "beats": [
    {"scene": 4, "title": "Lucy meets Tumnus",                     // scene id(s) in the source
     "groups": [["Lantern Waste", "L T"], ["The Professor's house", "P S E"]],
     "share": 0.75,                                                // part of a scene split over beats
     "state": {"T": "stone"},  "dies": "M",  "exit": "MP",         // optional events
     "moves": {"Heart of Gold": "Z T"},                            // off-screen relocation
     "note": "Flashback: ..."}                                     // text on top of the chart
  ]
}
```

Places like `Witch's castle (outside)` count as the same place as `Witch's castle` for ordering.
A line ends after the character's last appearance (fading out), or sharply at a death.

`annotations/<film>_relations.json`

```json
{
  "ideas": {"N": "Narnia is real", "BT": "Whoever gave Tumnus away", "AU": "The audience"},
  "relations": [["E", "betrays", "T", 7, 21, "paraphrased evidence"]],   // from beat, to beat (null = end)
  "merges": [["BT", "E", 21, "Whoever gave Tumnus away turns out to be Edmund"]]
}
```

Relation kinds: knows, trusts, doubts, suspects, lies to, betrays, wants, fears. `AU` is the audience.

`annotations/<film>_film.json`: title, intro and "how it was made" text for the viewer.

## Background

Storyline visualisation research: Ogawa & Ma (2010), Tanahashi & Ma (2012), StoryFlow (Liu et al.
2013), Fröschl & Nöllenburg's crossing/wiggle optimisation, PlotThread (2020). Relatives: Minard's
1869 map of Napoleon's Russian campaign, Sankey and alluvial diagrams, Priestley's *Chart of
Biography* (1765), the Histomap (1931).

## Licences

Same as the repo: CC BY-NC (see ../LICENSE). The scripts in `sources/` and the font in `fonts/` are
not distributed. Annotation notes are paraphrases, not quotes.
