# Reproduce the study

The saved SVG drawings and PNG previews can be read without installing anything. SVG is the canonical drawing format; PNG is a convenient preview.

The calculation sources require Node.js (checked with 24.15.0) and Python (checked with 3.12.14). The exact certificates use only Python's standard library. Node calculations use only built-in modules and the local analytic curve module. No game engine or network access is required.

Run commands from this study directory. Scripts write their adjacent result files, so use a disposable copy to compare regenerated results with the saved work.

## Exact arithmetic

For the complete exact sequence with fresh-result comparisons and a JSON report:

```sh
python -B tools/check-study.py
```

The [checker guide](tools/README.md) describes dependency order, deadlines,
line-ending policies and failure-path tests. It leaves the published study
inputs untouched. The written arguments remain necessary; this does not supply
an integration-error certificate. Individual commands remain available below.

```sh
python frame-regularity.py
python reflection-identity.py
python reflection-root-count.py
python reflection-height-bounds.py
python cusp-height.py
python cusp-spacing-certificate.py
python height-extrema.py
python closing-band.py
python transversality.py
```

The Python scripts assert the stated sign, root or interval conditions. Their JSON results and explanatory notes are retained next to the sources. For older writers that use platform text newlines, compare JSON after CRLF-to-LF normalization. `transversality.py` writes LF explicitly and records its complete exact Euclidean divisions.

## Numerical calculations and drawings

The saved numerical inputs make each later step independently runnable. This sequence follows the principal dependencies:

```sh
node projection-cusps.mjs
node cusp-geometry.mjs
node torsion-polynomial.mjs
node twist-atlas.mjs
node binormal-contacts.mjs
node symmetry-pairs.mjs
node shared-directions.mjs
node reflection-roots.mjs
node three-latitudes.mjs
node binormal-cusps.mjs
node binormal-distance.mjs
node distance-convergence.mjs
node fundamental-interval.mjs
node distance-by-torsion-sign.mjs
node cusp-local-coordinates.mjs
node cusp-angles.mjs
node height-cross-check.mjs
```

The earlier `generate.mjs`, `refine-intersections.mjs`, `compare-sampling.mjs`, `local-projections.mjs` and `loop-growth.mjs` preserve the projection experiments. For example, `node generate.mjs --samples=31 --sweep` writes a small sampling sweep. A sparse polygon can miss an intersection; those counts are not certified topology. Saved sampling inputs are kept so later scripts do not require a long resampling run.

Numerical output may differ in the last floating-point digits across runtimes.
The quadrature agreement and local convergence tables supply numerical evidence;
a rigorous global integration-error bound remains open. The separate exact
repeated-direction classification is in [closing-band.md](closing-band.md).

## Optional PNG previews

Install Pillow in your own environment and run:

```sh
python tools/render-preview.py twist-atlas.svg
```

With no filenames the renderer previews all adjacent study SVGs. It implements only their small SVG vocabulary. Set `STUDIO_PREVIEW_FONT` to a local TrueType font path to choose the text face; fallback typography may change. The saved previews used Georgia. No font files are included.

`PROVENANCE.json` records the published file hashes and the original selection hashes. Git normalizes text line endings to LF; retained image bytes are unchanged.
