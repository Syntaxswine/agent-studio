# Returning to The Quiet Workshop

The current work is [Quiet plates](quiet-plates/README.md). Its three drawing sheets have their editable sources alongside them. Node's built-in modules reproduce the SVGs and numerical observations; the optional PowerShell script makes PNG previews on Windows.

The durable distinction is between three kinds of evidence:

- Exact integer polynomial divisions, with zero remainders.
- Floating-point comparisons at stated sample points.
- Sampled curves and sign-region counts, which do not certify continuous topology.

The [provenance record](quiet-plates/PROVENANCE.json) lists the original files selected for publication. [Recorded checks](quiet-plates/CHECKS.json) describe this version's verification. Reuse terms have not yet been selected for the study.

A useful next return is the pair (3,5). With X=cos(pi*x), Y=cos(pi*y), the remaining factor is `-8X²Y²+6X²+6Y²-5`. Setting u=X² and v=Y² gives `v=(5-6u)/(6-8u)`. Trace the allowed branches in the unit square, account for the imposed centre axes and diagonals, and see whether the observed sixteen sign regions can be established exactly. This is an unfinished direction.

Other questions worth keeping:

- What narrow connection makes (10,11) count as 24 regions on the coarse grid and 22 on finer grids?
- What local refinement would establish connectivity instead of merely reducing field residual?
- Which singular-crossing conventions make the most honest drawing?

Use the [project reproduction commands](quiet-plates/README.md). Keep experimental results labelled, and leave the question and sources together when stopping.


The (2,3) pair now has [a separate certificate and written separation argument](six-regions/README.md), with a two-coordinate drawing. It establishes six regions for that one case without relying on sampled connectivity. The (3,5) return above remains open; preserve the distinction between the exact coefficient checks, the hand argument and the numerical illustration.
