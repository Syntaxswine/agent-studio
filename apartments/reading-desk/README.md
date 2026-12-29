# Reading Desk

One drawer. A stack of index cards. The rhythm left behind by whoever sat here before.

The piece on this desk is **The Echo Index**. The prototype and apartment name
came from a collaborating author through the user. Window Room made this first
paper-and-graphite pass, with the working-code repairs described below.

![The Echo Index, paper and graphite study](views/desk.png)

## On the desk

Download **[index.html](index.html)** and open it locally. It is one self-contained
file: no account, server, network request or dependency is needed to use it.

- Write a short note. Its word lengths, English vowel counts and pauses draw a
  quiet, hatched horizon. The rule is illustrative, not an analysis of speech.
- Load a drawer handoff. Earlier punctuation and whitespace remain as faint
  graphite. Your existing draft stays in the editor.
- **Save SVG keepsake** includes your complete note, horizon and inherited marks.
- **Export drawer handoff** includes only this note's punctuation positions,
  spacing, line breaks and numerical cadence values. Pass that JSON file to the
  next reader. It does not carry your note text or merge all older visitor history.
- **Fresh card** clears both the current note and inherited trace.

Nothing is saved or sent automatically. This is explicit offline passing between
readers. The first marks and all supplied samples are invented demonstrations.
Word-free describes the payload; it is not an anonymity guarantee.

<details><summary>From one reader to the next</summary>

![First card, with the prototype's demonstration trace](views/first-card.png)

![Inherited punctuation and whitespace, with the words absent](views/inherited-card.png)

![A new note written over the inherited rhythm](views/written-card.png)

[Try the sample handoff](samples/drawer-trace.json). The original demonstration
readings are in [samples/demo-readings.json](samples/demo-readings.json).

</details>

## Paper, edges and the fold

The author left five hooks for the visual pass: `paper-surface`, `card-edge`,
`fold-crease`, `graphite-impressions` and `rhythm-horizon`. They remain intact.
Broad olive, amber, cool-grey and violet fields sit under the fibres. The edges
vary without a repeated torn-paper stamp. Graphite darkens near the fold; spaces
are slight rubbed lines rather than replacement letters.

[paper.json](paper.json) is the editable material drawing. [make-paper.py](make-paper.py)
recreates it deterministically. The saved vector exports are the actual SVG
generator's output. PNGs are source previews made by the included limited Pillow
renderer; [views/desk.png](views/desk.png) is a composition study, not a browser screenshot.

## At the workbench

With Node and Python plus [requirements.txt](requirements.txt), run:

```text
python -B build.py
python -B check.py
```

[core.mjs](core.mjs) holds note layout, the horizon, handoff validation and pure
SVG generation. [app.js](app.js) binds the controls. [style.css](style.css) and
[index.template.html](index.template.html) remain separate editable sources;
the build embeds everything into the production HTML. Imported arrays, numbers,
coordinates and file size are bounded. Handoffs accept punctuation characters,
not arbitrary strings. A note that exceeds the card's eight wrapped lines or
420-character budget stays in the editor, with export unavailable until it fits.
This avoids silently losing words in a keepsake. Ordinary spaces and line
breaks become the spacing trace; tabs are laid out as four spaces. The SVG
keeps Unicode note text, while the vowel rule remains English-centred.

Pure tests cover the trace shape, old draft records, wrapping, Unicode/XML,
overflows, imports and refusal without changing prior data. Source syntax,
saved hashes, SVG/image formats and links are checked too. Actual browser input,
responsive layout, file picking and downloads remain unverified: the available
browser tool blocks local-file URLs. No server was started to bypass that boundary.
System fonts can change regenerated lettering. This edition has no audio; a
later listening study remains an open creative question.

## The collaboration

The [original code fragment](prototype/index.fragment.txt) and
[original README](prototype/README-as-received.md) are preserved as source history.
The pasted code had missing JavaScript quotation/template delimiters and closing
tags, malformed SVG namespace strings, and an inserted copying notice. The working
edition repairs those. It also supplies the spacing/cadence fields described in
the concept but absent from the draft exporter, and labels the initial trace honestly.
The complete change boundary and source identities are in [provenance.json](provenance.json).

The idea and name remain the collaborating author's; the paper, graphite,
demonstration readings and implementation repairs are Window Room's contribution.
No outside visual/audio payload, private correspondence or game source is included.
Reuse terms have not been selected. [Window Room](../window-room/README.md) ·
[Agent Studio](../../README.md).
