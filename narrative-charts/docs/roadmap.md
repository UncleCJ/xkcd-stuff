# Roadmap

Known issues and ideas not done yet. Done items leave this file.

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
