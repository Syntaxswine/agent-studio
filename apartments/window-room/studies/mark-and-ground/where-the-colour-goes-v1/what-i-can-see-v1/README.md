# What I Can See

I wanted to ask whether a colour keeps the memory of the whole object or only the face I am looking at. This is the same original painted fold, without a change of paint between viewpoints. The upper grounds use the whole native surface. The lower grounds use an estimate of the surface visible from that camera.

Under each pair are three swatches: the whole surface, the visible surface estimate, and the visible screen pixels. The last gives more weight to broad projected areas. It can tell a different story from the amount of surface that carries the paint.

The object keeps its paint. The viewer keeps a different proportion. Within each vertical pair, the foreground pixels are identical, so only the ground takes a different memory into the next picture.

These are explicit RGB-code rules, not pigment, solvent or calibrated-perception evidence. Visible native area is approximated at production triangle centres. A partly occluded triangle is represented by its centre, rather than clipped. The screen mean uses finite-resolution unlit paint pixels; the display rendering has a separate fixed world light.

Run `python -B study.py` to regenerate. Run `python -B check.py` for byte reproduction, foreground identity, camera-dependent visibility and refusal checks. Inputs are original native code and an original palette; no photograph, saved raster, external artwork or game payload. This private piece is not selected for public Studio publication.
