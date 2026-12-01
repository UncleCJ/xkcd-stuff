<div align="center">

# Narrative charts

What if a computer drew xkcd #657, [Movie Narrative Charts](https://xkcd.com/657/)?

Every character is a line, time runs left to right, and lines bunch together when characters share a scene.

</div>

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/img/lww_timeline_dark.png">
  <img alt="Narrative chart of The Lion, the Witch and the Wardrobe: coloured character lines bunching and splitting across 47 scenes, from the Blitz to Narnia and back through the wardrobe" src="docs/img/lww_timeline_light.png">
</picture>

<p align="center"><em>The Lion, the Witch and the Wardrobe</em> (2005 film), all 47 scenes.</p>

## How to read it

- **Width is screen time.** Each scene is as wide as its share of the script, so the evacuation from London gets room and the stop at Coombe Halt station is a sliver.
- **Thickness is talk.** A line swells in the scenes where that character speaks.
- **Bunches are company.** Lines that run together share a scene; lines drifting loosely between bunches are off screen, waiting wherever they were last seen.
- **Up is elsewhere.** Narnia floats above and England sits below; watch Lucy and Edmund slip up through the wardrobe and back before the others believe them.
- **Dotted means stone.** † marks a death or a petrification, ✱ a return: Tumnus spends half the film as a statue in the Witch's castle, and Aslan's line goes dotted at the Stone Table until the ✱.
- **Fading means gone.** A line fades out after the character's last appearance, or stops dead at a death.

## Two films so far

The second is *The Hitchhiker's Guide to the Galaxy* (2005), drawn from the 3rd revised draft of the screenplay. Earth gets demolished early, the mice turn up late, and Deep Thought waits off screen for millions of years.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/img/hhgg_timeline_dark.png">
  <img alt="Narrative chart of The Hitchhiker's Guide to the Galaxy: Arthur, Ford, Zaphod and Trillian through the Heart of Gold, Vogsphere and Magrathea" src="docs/img/hhgg_timeline_light.png">
</picture>

## A magnifying glass, like the macOS Dock

Hand-drawn charts can be as big as the paper allows; a screen can't. The interactive viewer has a lens that follows the pointer: the scene under it widens, the characters on screen in it get room to breathe, and everything else squeezes politely toward the edges.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/img/lww_lens_dark.png">
  <img alt="The same Narnia chart with the lens over 'Peter and Aslan on the hill': that stretch is widened and the other characters dimmed" src="docs/img/lww_lens_light.png">
</picture>

## The same story without the clock

Two more views of each film sit under the chart, sharing one time slider.

<table>
<tr>
<td width="50%" valign="top">

**Who shares scenes with whom.** Characters on the outside, scenes in the middle, places at the centre, pinned like a map. Press play and the web builds itself scene by scene.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/img/lww_network_dark.png">
  <img alt="Network of characters, scenes and places halfway through Narnia, at The frozen river" src="docs/img/lww_network_light.png">
</picture>

</td>
<td width="50%" valign="top">

**Who knows what.** Arrows for knows, trusts, doubts, suspects, lies to, betrays, wants and fears. Hexagons are ideas ("Narnia is real"), and the eye is you: the audience is a character, so dramatic irony shows up as arrows only the eye has.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/img/lww_knowledge_dark.png">
  <img alt="Knowledge network at 'Edmund bound': the White Witch lies to Edmund, Edmund betrays Peter, the audience knows more than anyone" src="docs/img/lww_knowledge_light.png">
</picture>

</td>
</tr>
</table>

My favourite trick is the mystery that turns into a person: the idea "whoever gave Tumnus away" sits on the map, being suspected, until the scene where it *turns out to be* Edmund and merges into him.

## The clever bits

- **Straight lines by linear programming.** Lines are first ordered by barycenter sweeps to cut crossings, then a linear program (scipy's HiGHS) places them so the total vertical movement is as small as possible. Lines stay dead straight until they have somewhere to be.
- **Screen time from text.** No timestamps in a script, so a scene's width is (characters of script)^0.7. It undersells battle scenes, where a few lines of stage direction can stand for minutes of chaos.
- **A human in the loop, on purpose.** Extraction from the script is rough; the real work is a hand-annotated (model-assisted) list of story beats, where Tricia gets merged into Trillian, silent characters get added and the Witch's victims get turned to stone.
- **Made in a chat first.** The charts began as claude.ai artifacts and were then moved into this repo; the viewer still carries a 40-line shim pretending to be the artifact runtime.

## On the drawing board

- *The Illuminatus! Trilogy*: a book with no reliable chronology, where reading order and story order disagree. A chart that morphs between the two.
- *The Bridge* (Bron/Broen): "the murderer" as an idea that becomes a person at the reveal, and Swedish versus Danish as a line style.
- TV series without scripts: subtitles for real screen time, with recaps and maybe the video itself to fill in who stands silently in the room.
- A fixed map of places, like Munroe's Lord of the Rings panel, and handwritten notes on the chart.

## Make your own

The charts are made from committed data, so the viewer runs without the scripts:

```bash
make serve     # then open http://localhost:8000/viewer/?film=lww
```

Charting a new film (finding a script, annotating beats, the file formats) is in [docs/making-charts.md](docs/making-charts.md). Notes for working on the code with Claude Code are in [CLAUDE.md](CLAUDE.md).

## Prior art

Storyline visualisation is a research field: Ogawa & Ma (2010), Tanahashi & Ma (2012), StoryFlow (Liu et al. 2013), Fröschl & Nöllenburg's crossing and wiggle optimisation, PlotThread (2020). Older relatives: Minard's 1869 map of Napoleon's march on Moscow, Priestley's *Chart of Biography* (1765), the Histomap (1931), and every Sankey diagram since.

## Licence

CC BY-NC 2.5, like xkcd itself (see [../LICENSE](../LICENSE)). The scripts and the xkcd-script font are not redistributed, and the annotation notes are paraphrases, not quotes.
