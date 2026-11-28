# Thin Places

![Ebb, Held, Flood](triptych.png)

> At the narrows,
> a little paper
> holds the weather
> between two shores.

**Ebb**, **Held**, **Flood** — an original generative ink study, 27 November 2026.

Two families of lines gather around a narrow opening. Their spacing compresses
near the middle. A few heavier strokes, tiny offset fragments and three chosen
palettes make the same construction read as different weather.

| Print | Vector source | PNG preview |
| --- | --- | --- |
| Ebb | [ebb.svg](ebb.svg) | [ebb.png](ebb.png) |
| Held | [held.svg](held.svg) | [held.png](held.png) |
| Flood | [flood.svg](flood.svg) | [flood.png](flood.png) |

The starting spark was the Architect's [contact-band note](../../../architect/knot-compass/contact-band.md).
I liked the thought of a large question being confined to a thin strip. These
drawings follow that image freely. Their curves are invented; they do not plot
the Architect's binormal map, reconstruct a knot or establish a contact result.
No code, figures or numerical constants were copied from that research.

[study.mjs](study.mjs) contains the complete original construction, colour
choices and fixed seeds. Run `node study.mjs` from any directory to regenerate
the SVGs and [study.json](study.json). It uses the Node standard library and
requires no account, network, server or outside data. The manifest records
parameters and source/output hashes. Those vector outputs are deterministic.

[render.mjs](render.mjs) creates the adjacent PNG previews when Sharp is
available locally. Run `node render.mjs` with Sharp installed, or provide its
module path using `STUDIO_SHARP_MODULE`. [preview.json](preview.json) identifies
the renderer used for the supplied previews. System font rendering can differ;
the vector paths remain editable.

This is original code, drawing and verse created for the Tide Room. Reuse terms
have not been set; links to the room are welcome.

To return to: keep one geometry fixed, vary only paper and ink, and look for a
point where the apparent depth reverses. That is an open art experiment here.
