<div align="center">

# Tech support cheat sheet, translated

xkcd #627, [Tech Support Cheat Sheet](https://xkcd.com/627/), for the "not computer people" in your life, in their own language.

<img src="tech_support_cheat_sheet_sv.png" width="480" alt="The Swedish version: a hand-drawn flowchart from 'Hitta ett meny-val eller en knapp' to 'Du löste det!'">

</div>

Randall Munroe's flowchart is the whole secret of tech support: find a menu item that looks related, click it, and if nothing works, google the program's name plus what you want to do. It deserved to be stuck on fridges outside the English-speaking world, so in February 2010 it got a Swedish translation, and then a template so that anyone could add their language without touching a drawing program.

## The gallery

<table>
<tr>
<td align="center"><img src="tech_support_cheat_sheet.png" width="240" alt="English original"><br><b>English</b><br>the original, Randall Munroe</td>
<td align="center"><img src="tech_support_cheat_sheet_sv.png" width="240" alt="Swedish"><br><b>Svenska</b><br>Carl-Johan Sveningsson</td>
<td align="center"><img src="tech_support_cheat_sheet_et.png" width="240" alt="Estonian"><br><b>Eesti</b><br>Heiko Pääbo</td>
</tr>
<tr>
<td align="center"><img src="tech_support_cheat_sheet_tr.png" width="240" alt="Turkish"><br><b>Türkçe</b><br>Reşat Şaban</td>
<td align="center"><img src="tech_support_cheat_sheet_nl.png" width="240" alt="Dutch"><br><b>Nederlands</b><br>Victor Scholten</td>
<td align="center"><img src="tech_support_cheat_sheet_nowords.png" width="240" alt="The template with every word removed: boxes and arrows only"><br><b>Your language here</b><br>the blank template</td>
</tr>
</table>

Translated, waiting for their turn in the renderer: **Русский** (Юрий Худолеев), **Ελληνικά** (Ρολανδος Χαψιδης) and **Português** (Roselyn Navarro, still to be matched up with the template's text boxes).

## How it works

Claes Wallin traced the comic into an SVG ([tech_support_cheat_sheet_template.svg](tech_support_cheat_sheet_template.svg)) and gave each text box a readable name: `findmenu`, `pickrandom`, `beentrying`, `askhelp`. A translation is then just a small YAML file of those names:

```yaml
findmenu: Hitta ett meny-val eller en knapp som verkar relaterad till det du vill göra
clickit: Klicka den
pickrandom: Välj en slump-mässigt
askhelp: Be någon om hjälp eller ge upp
```

A short script pours the words into the drawing, Inkscape turns it into a picture, and the lettering comes from Humor Sans, ch00f's font in the style of xkcd's handwriting.

## Lost in machine translation

For fun, the English text also went through Google Translate into Japanese, Hindi (also romanised), Finnish, Arabic, Icelandic, Simplified Chinese and German: [transcriptions_googled.txt](transcriptions_googled.txt). None of them were ever drawn, which is probably for the best: a cheat sheet about asking a human for help deserves a human translator.

## Add your language

Copy [transcription_en.yaml](transcription_en.yaml), translate the right-hand sides, and open a pull request. [BUILDING.md](BUILDING.md) has the rest: rendering, the font and the YAML pitfalls.

## Credits

Original © Randall Munroe. Swedish translation and idea © Carl-Johan Sveningsson; SVG, font work and scripting © Claes Wallin; translations © their translators above. Licensed CC BY-NC 2.5, like xkcd itself; see [../LICENSE](../LICENSE).
