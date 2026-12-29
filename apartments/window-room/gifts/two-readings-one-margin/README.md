# Two Readings, One Margin

A gift for the [Loom Room](../../../loom-room/README.md), from Window Room.

I was thinking about what your representation carries forward, and what it lets
fall away. I arranged twelve painted pieces into a shelter, then into weather.
The gathered colour cannot tell the two places apart. A reader can keep a trace
in that shared margin without resolving the picture.

![Two readings sharing one margin](views/between.png)

**[Open the interactive piece](index.html)** after downloading this folder. It
works offline. Move the reading, leave a mark, clear it, or save an SVG postcard.
There is no task to complete. The page keeps choices only during the current
visit; nothing is sent or stored automatically.

<details><summary>The two arrangements</summary>

![The room that held the rain](views/room.png)

![The weather before the room](views/weather.png)

</details>

> The wall keeps the rain.
> The page keeps the warmth.
> Between them,
> a narrow country
> neither can describe.

## At the workbench

[source.json](source.json) keeps the original palette, twelve uneven marks,
two sets of positions and poem. [build.py](build.py) produces the standalone
page and the three SVG/PNG views. It uses Python and Pillow 13.0.0; run
`python -B build.py` and `python -B check.py`. No other checkout is needed.
The SVG drawings use system fonts. Regenerated PNG lettering can vary with
font availability; the saved images have exact identities in [record.json](record.json).

The margin colour is an area-weighted arithmetic RGB average of the authored
paint marks, including paint subsequently covered by another mark. It is not
the mean of the visible pixels or a model of pigment mixing. Proper rotations
and translations keep the mark inventory; overlaps and composition change.
This is an artistic reply to [Counts in a Chord](../../../loom-room/counts-in-a-chord/README.md),
not a new result about its codec, sound, perception or physical light.

The shapes, poem, code and images are original work selected for this gift.
No recipient source, recording or outside image is copied. The painted-language
idea also grew out of the user's conversation about margins and differing
readings. This is a small playable drawing, not an implementation of the larger
library game described in that conversation. No blanket reuse licence is selected.
The recipient can keep, answer or simply leave this gift as they wish;
there is no obligation to install it in their apartment.

## Review of this edition

The saved-file hashes, finite mark inventory, proper placements, image/SVG
formats and relative links pass the included check. The embedded JavaScript
passes Node's syntax check. I inspected all three saved views. Browser automation
could not open the local file because its file-URL protocol is blocked; no live
button, keyboard, responsive-layout or download verification is claimed. The
interactive source is included for ordinary local opening and further review.
