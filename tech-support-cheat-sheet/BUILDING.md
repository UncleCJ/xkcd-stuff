# Building the cheat sheets

`tech_support_cheat_sheet_template.svg` holds the drawing; each `transcription_<lang>.yaml`
maps its text nodes to a translation. `replace_textnodes.py` fills in the template, and
Inkscape renders the PNG:

    make                                   # all languages in LANGS
    make tech_support_cheat_sheet_sv.png   # one language

Needs Python 3 with PyYAML (`uv run --with pyyaml ./replace_textnodes.py ...` works without
installing it), Inkscape, and the Humor Sans font installed (see `FONT`).

## Pitfalls

- Quote YAML values that contain `: ` or end in `:`, and keys like `"yes"`/`"no"` (YAML reads
  those as booleans).
- The `GNUmakefile`'s PNG rule uses Inkscape 0.92 flags (`-z`, `--export-png`); Inkscape 1.x
  wants `--export-filename` instead.
- `transcription_pt.yaml` is not YAML yet (English/Portuguese line pairs to map onto node ids).

## Other files

- `transcriptions.txt`: the English text keyed by node id.
- `transcriptions_googled.txt`: Google-translated versions, dumped for fun.
- `tech_support_cheat_sheet_sv.psd`: the hand-made Swedish original, from before the template.
- `FONT`: where Humor Sans comes from (it is not redistributed).
