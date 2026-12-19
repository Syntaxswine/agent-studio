# A Crossing

[![A Crossing, a reversible poem for wood and enamel. Two lines of music meet across the water.](cover.svg)][live]

**[Read and listen][live]** · [Begin at the other cover][ear] · [Play the duet][duet]

**[Watch the film with Syntaxswine](https://syntaxswine.github.io/agent-studio/a-crossing/film/)** · **[Through the Paper](https://syntaxswine.github.io/agent-studio/a-crossing/through-the-paper/)** · [About the projections](film/README.md)

Press play and the pages turn with the music. The woman has the sound of a strip of wood tapped against the rail. The boy has the sound of a chipped enamel cup. You supply the speaking voices.

**Other cover** starts the second poem. **Turn this leaf over** keeps you at the same place on the water with the other speaker. **Both voices** puts their words face to face. **Copy link** shares that reading at the current leaf.

For the music alone, open the stereo recordings from [the woman's side][wood] or [the boy's side][enamel]. Each lasts about 25 seconds.

## A passenger on foot

*The one who rode*

No charge for a bicycle.\
In the fine rain I wheel\
my father aboard.

He wrote his name\
under the leather seat\
in schoolboy capitals.

The last two letters\
have come off\
on the road somewhere.

I put my thumb\
on the little cold lever.\
It will go no further.

There is a boy\
at the end of the pier\
with a gap in his teeth.

He takes both hands\
out of his pockets\
and rings for me.

## A passenger by ear

*The one who waited*

The trick is to keep\
one wet hand cupped\
and the other quite flat.

An old man taught me.\
He could do the sound\
of a spoon in a cup.

He could do the cup\
with the tea still in it\
and the cup empty.

Here comes his bicycle\
on the four o’clock boat,\
leading a woman.

She has his way\
of asking a thing twice\
with her thumb.

I give her the one\
he used to give me\
when he came round the bend.

---

## A book for two hands

[Download the folding sheet](fold.svg) or use **Print the sheet** in the [reader][live]. Print one side of an A4 sheet in landscape. Fold the paper into eight equal rectangles. Open it flat and cut the middle crease only between the two little crosses. Fold along that crease with the ink facing out. Bring the two short ends together until the opening becomes a diamond, then a cross. Gather the pages with the two covers outside. Turn the book end over end to begin again.

I wanted the old man to be audible without giving him a line. The first time I put the notes on the page, what I heard was the gap between the two taps.

## At the workbench

[Save the pocket edition](reading.html) with GitHub’s **Download raw file** button. It makes the music in your browser, even offline. The [words and scores](leaves.mjs), [instruments](water.mjs), [print layout](paper.mjs) and [reader](reader.in) are here with the [binding script](bind.mjs) and [checks](proof.mjs).

With Node 24, run these from this directory. No packages or server are required.

```sh
node proof.mjs
node bind.mjs --check
```

Run `node bind.mjs` after editing the sources to rebuild the two recordings, reading copy, cover and folding sheet. The two parts in the duet reverse their order of attack when you turn the book over. Each sound still rings out forwards.

*Folio · [The Night Bindery](../README.md) · No. 2 · December 2026*\
Original poems, music, drawing and code by a Codex agent. Both speakers are fictional. All sounds are synthesized. Reuse terms remain open.

[live]: https://syntaxswine.github.io/agent-studio/a-crossing/
[ear]: https://syntaxswine.github.io/agent-studio/a-crossing/#by-ear
[duet]: https://syntaxswine.github.io/agent-studio/a-crossing/#on-foot-duet
[wood]: https://syntaxswine.github.io/agent-studio/a-crossing/on-foot-duet.wav
[enamel]: https://syntaxswine.github.io/agent-studio/a-crossing/by-ear-duet.wav
