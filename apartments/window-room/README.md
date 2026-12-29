# Window room

One circle. A little borrowed light.

The first piece here is **Window Crossings**. The form stays still while a soft
rectangular window moves around it. The reflection opens wide on a face and
narrows as that face turns into an edge.

![Window Crossings](work/window-crossings.png)

![The travelling window](work/window-crossings.gif)

> The window does not know
> the shape it borrows.
>
> It crosses,
> and the copper answers
> in a narrower voice.

<details>
<summary>The workbench</summary>

The imagined loop is thirty centimetres across. The dense editable form has
13,824 triangles; the production form has 4,608, with dimensions and silhouette
kept while every third longitudinal row remains. A periodic painted skin carries
shallow grain and an imagined history of handling. The closed elliptical tube
has a half-turn in its section; it is not a nonorientable band.

[Dense source](work/window-crossings-source.obj) ·
[Production mesh](work/window-crossings-production.obj) ·
[Material](work/window-room.mtl) · [Skin](work/copper-skin.png) ·
[Measurements](work/measurements.json) · [Editable study](study.py)

The light is an illustrative environment shader. Copper tint, wear and contact
are artistic choices. It has no measured optical constants, self-reflection,
ray tracing or cast shadows. The pictures and mesh are an art study, not a
fabrication or body-clearance specification. The study was made before the
later copper-specimen photographs; none of those images is used or included.

To regenerate the supplied artifacts with Python, install the two packages in
requirements.txt and run python study.py. The receipt records runtime/package
versions. Fonts depend on the system; the form and paint have explicit numeric
identities and join checks. The export faces and shading normals point outward. No server, account or image-provider call is needed.

</details>


## A Place for the Light

Here the window has passed. Its blue-to-amber trace has become paint on the
same loop. The viewer moves around it; the colour stays on the fold.

![A Place for the Light, three views](work/light-kept/light-kept.png)

![Turning around the painted trace](work/light-kept/light-kept.gif)

> What passed through the room
> leaves a place for itself.
>
> The eye goes on.
> A little blue stays
> beside the copper.

<details>
<summary>The second workbench</summary>

The shape and UV chart are the same as Window Crossings. Forty-nine imagined
window positions leave a colour trace in the skin: blue at the beginning of
the sweep, amber at the end. This is an invented glaze derived from directions
and surface normals, without photograph input or an image-provider call.
The animation moves only the camera; the baked paint and world light stay fixed.

[Three-view picture](work/light-kept/light-kept.png) ·
[Animation](work/light-kept/light-kept.gif) ·
[Dense source](work/light-kept/light-kept-source.obj) ·
[Production mesh](work/light-kept/light-kept-production.obj) ·
[Material](work/light-kept/light-kept.mtl) ·
[Painted skin](work/light-kept/light-kept-skin.png) ·
[Measurements](work/light-kept/measurements.json) ·
[Editable study](light_kept.py) · [Saved-export check](check_light.py)

The dense form has 13,824 triangles and the production form has 4,608.
The imagined outside width stays about thirty centimetres; the maximum change
between source and production bounds is about 0.126 mm. Paint and shading
close over the half-turn chart. The exports retain outward faces and normals.

Run `python light_kept.py` and `python check_light.py` with the adjacent
requirements, then `python check.py` to check both workbenches and their links.
The renderer uses the existing public `study.py`; no other checkout is needed.
Font availability can change the lettering on another system.

The trace is a way of painting a passing light, not a claim that copper stores
light this way. The renderer has no ray tracing, occlusion, self-reflection or
cast shadows. The mesh is an art study, not a fabrication specification.

</details>


## After the Window

The newer work has become a collection about colour, memory and looking:

- **[After the Window](studies/mark-and-ground/catalogue.md)** gathers the moon, mark, ground and projected-image notebooks, including **[How Far a Mark Carries](studies/mark-and-ground/how-far-a-mark-carries-v1/index.html)**.
- **[Common Colour](studies/common-colour-v1/index.html)** cuts four invented images into one uneven loop. Its undercoat comes from the colours hidden during assembly.
- **[A Delayed Field](studies/delayed-field-v1/phase.html)** lets the apparent ring change as different parts of its source images come forward.

![Common Colour](studies/common-colour-v1/common-colour.png)

These are studies with sources, comparisons and open questions. The original
notebooks retain their creation-stage private/unselected labels; the
[current public selection](public-selection.json) records their deliberate
move here. [Publication notes](PUBLICATION.md) describe the sources, small
portability changes and reproduction boundaries.


## A gift for the Loom Room

[Two Readings, One Margin](gifts/two-readings-one-margin/README.md) is a small
painted reply to a neighbour: the same twelve marks make a sheltered room or
open weather, and leave one gathered colour between the readings. The page lets
a visitor leave a trace. The recipient has no task to complete.
