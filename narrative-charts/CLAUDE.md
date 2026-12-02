# CLAUDE.md: narrative-charts/

Notes for working on this directory with Claude Code. Started in a claude.ai chat (Dec 2026) where
the charts were published as claude.ai artifacts; this is the migrated, standalone version.

## Commands

    uv sync                  # deps from pyproject.toml + uv.lock; direnv (.envrc) does it on cd
    make                     # rebuild data/ (needs sources/*.txt)
    make extract-lww         # raw scene/speaker list for a script
    make serve               # http://localhost:8000/viewer/?film=lww  (fetch needs http, not file://)

The pipeline steps and annotation formats are in `docs/making-charts.md`. README.md is the
showcase for visitors, not a manual: keep usage there to a couple of lines. After a visible change
to the viewer, refresh its screenshots with `docs/screenshots.py` (instructions in its docstring).

## Layout of the code

- `pipeline/extract_transcript.py`: `Scene:` + `Name: line` transcripts (Narnia). ALIASES map names.
- `pipeline/extract_screenplay.py`: numbered-scene screenplays (Hitchhiker's). Repeated scene numbers
  (CONTINUED pages) are one scene. ALIASES include misspellings found in the draft (FRAHKY, HUMKA).
- `pipeline/layout.py`: `run(beats_path, transcript)` -> (title, lines, scenes, crossings).
  `columns` (who is where, off-screen grouping, events), `sweep` (barycenter ordering),
  `positions_lp` (the LP; `positions` is the older PAV smoother, unused), `beat_lengths`, `beat_speech`.
- `pipeline/relations.py`: relations annotation -> rows.
- `pipeline/build.py`: writes `data/<film>/{lines,scenes,relations,film}.json` and `data/films.json`.
- `viewer/index.html`: one page, three sections, each a "drawing":
  `chart` (timeline), `network` (characters–scenes–places with slider), `knowledge` (who knows what).
  The JS was written for the claude.ai artifact runtime (`dash.draw(name, {mount, update, unmount})`,
  `dash.data(id)`); a ~40-line shim at the bottom of the page provides those over the JSON files.
  Feel free to refactor into modules; nothing depends on the shim's shape except the page.
  The timeline has a dock-style lens (`LENS` constants): a fisheye in x with its fixed point under
  the pointer, plus one global y-mapping that gives rows of characters on screen in beats f-1..f+1
  more room and squeezes the rest to the edges (dimmed). `draw` builds elements once and registers
  `later(fn)` updaters that re-position them from the current geometry on each animation frame.
  The sections talk over `window.ncBus` events: `beat` (network -> timeline cursor, knowledge),
  `seek` (timeline click / knowledge slider -> network), `focus` (highlight a character everywhere).

## Data contracts (data/<film>/)

- `lines.json`: one row per character per beat: character, beat, y, group, location, onscreen,
  realm, state (alive/stone/dead), event (dies/stone/returns/""), spoken (lines of dialogue).
- `scenes.json`: beat, title, script_scene, locations, length (chars of script), note.
- `relations.json`: subject, relation, object, from, to, note, subject_kind, object_kind
  (character/idea/audience). Merges are rows with relation "turns out to be".

## Claude builds the tool; the tool reads the works

The general principle is in the repo-root `CLAUDE.md`. For this project:
- Producing a chart for a work (scenes, cast, beats, profiles, relations) is usage. The hand-written
  `annotations/lww_*.json` and `hhgg_*.json` were bootstrapping; from now on treat them as gold
  data for evaluating the extractor, not as a pattern to repeat for new works.
- Where judgement is needed, the pipeline calls a model through the API as one bounded stage:
  deterministic parsing first (cues, headings), then cheap per-chunk extraction (presence, place,
  one-line summary, first description of new characters), then a few synthesis calls (aliases,
  beats, spoiler-free profiles, deaths/returns). Its output is the annotation JSON: cached,
  reviewable, hand-editable; everything after it stays deterministic.
- In dev sessions, read only small excerpts of a source to design or debug a parser or prompt
  (e.g. checking a screenplay's character-introduction format); don't ingest whole works.
- Character profiles (hover text): first description at first appearance, no spoilers about the
  arc. Screenplays introduce characters in caps in action lines (e.g. hhgg.txt:153), which per-chunk
  extraction can pick up.

## Conventions and decisions

- Never commit sources (copyrighted scripts) or the font; data/ holds only derived numbers,
  titles and paraphrases.
- Annotation is the human-in-the-loop step: extraction is approximate on purpose.
- Off-screen characters are drawn at full strength but spaced loosely; tight bundles mean "together".
- † = death or petrification, * = return to life. Lines fade after a character's last appearance.
- Column width ~ (characters of script)^0.7: text is a proxy for screen time (undersells action).
- The network pins places to a whole-story layout ("home" positions) so motion stays calm.

## Known issues

- One label overlap in the timeline that a checker kept flagging; likely angled scene titles'
  bounding boxes, possibly a name/location label pair.
- Network labels can collide in busy windows ("everything so far").
- Hitchhiker's has no relations file yet; the knowledge section hides itself.

## Ideas not done yet

- Subtitle files (.srt) for real screen time instead of script length.
- Fixed geography for the timeline (place order as a soft prior), like Munroe's LotR chart.
- Earth/England tint and a broken time axis for the "years pass" jumps.
- xkcd-style handwritten annotations from a list in the beats file.
- Relations for Hitchhiker's; The Bridge (owner's existing notes; "the murder" and "the unknown
  murderer" as ideas, merged into the culprit at the reveal).
- TV series without scripts or books (e.g. Reacher): SDH subtitles as the backbone. They give
  screen time, rough scene breaks (gaps, sound cues), sometimes places (on-screen captions),
  partial speakers (labels only when off-screen/ambiguous; BBC-style colour per speaker is
  nearly complete), names in dialogue as presence hints, `[gunshot]`-style event hints. Gaps:
  silent characters and places. Fill from (cheapest first) fan transcripts/wiki recaps,
  scene-by-scene review recaps, real scripts where they exist (awards-season pilots, BBC
  Writersroom for UK shows), or the video itself, locally: shot detection (PySceneDetect),
  diarisation (pyannote) + Whisper alignment, face clustering (InsightFace) named once via
  subtitles. A model drafts beats from subtitles + recap; human corrects. Code: new
  `pipeline/extract_srt.py` (time spans, labelled speakers, mentions, sound cues), beat lengths
  in seconds, `scene` as time ranges or cue indices. Open questions: season-long x axis with
  episode breaks, threshold for one-episode characters, cold opens/recaps/flashbacks. Pilot:
  one episode of The Bridge (bilingual subtitles could mark Swedish/Danish as a line style),
  measure how much of the beats file gets drafted before building video tooling.
- Illuminatus!: segment-level annotation (sentence spans), discourse vs story time, partial order
  of story time (Allen relations), conflicting versions; views: story curve, morph between reading
  order and chronology.
