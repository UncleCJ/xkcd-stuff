# sources/

Local copies of the scripts the charts are built from. They are copyrighted, so they are
git-ignored and never copied into `data/`: the pipeline only reads them for scene lengths
and dialogue counts.

The pipeline wants plain UTF-8 text:

| file | what | from |
|---|---|---|
| `lww.txt` | fan transcript of *The Lion, the Witch and the Wardrobe* (2005), `Scene:` headings and `Name: line` dialogue | `the-lion-the-witch-and-the-wardrobe-script_pdf.rtf` |
| `hhgg.txt` | *The Hitchhiker's Guide to the Galaxy* screenplay, 3rd revised draft (8/8/03), numbered scenes, speaker names in capitals | `hhgg_pdf.rtf` |
| `illuminatus.md` | *The Illuminatus! Trilogy* (Shea & Wilson), one paragraph per line, `#` books, `##` trips and appendices | a 470-page PDF printed from a web page; `pdftotext` then `pipeline/clean_pdftotext.py raw.txt "Illuminatus! Trilogy"` |

Converting the RTFs, any of these works:

    pandoc -t plain --wrap=none file.rtf -o lww.txt     # pandoc
    unrtf --text file.rtf > lww.txt                     # unrtf (strip its header)
    textutil -convert txt file.rtf -output lww.txt      # macOS

Keep the screenplay's line layout (scene numbers at line starts, speaker cues on their own
lines); `pandoc --wrap=none` does.
