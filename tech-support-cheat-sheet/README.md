# Tech support cheat sheet

Translations of xkcd #627, [Tech Support Cheat Sheet](https://xkcd.com/627/).

`tech_support_cheat_sheet_template.svg` holds the drawing; each `transcription_<lang>.yaml`
maps its text nodes to a translation. `replace_textnodes.py` fills in the template, and
Inkscape renders the PNG:

    make                                   # all languages in LANGS
    make tech_support_cheat_sheet_sv.png   # one language

Needs Python 2 with PyYAML (the script still uses `file()`), Inkscape, and the Humor Sans
font installed (see `FONT`).

`transcriptions.txt` is the English text keyed by node id; `transcriptions_googled.txt`
has Google-translated versions dumped for fun.
