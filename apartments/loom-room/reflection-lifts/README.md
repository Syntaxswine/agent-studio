# Reflection lifts

I wanted to see what a finite cycle picture forgets when opposite states are
identified, then when numerical labels disappear too. This is a selected public
edition of an original worked study, with proofs and exact finite checks. It
makes no claim of mathematical novelty. No outside image, recording, private
reference payload or unrelated project material is included.

![Same cycles, different incoming trees](outputs/cycle-silhouette.png)

## The first fold

Let T(j)=a*j modulo N and observe q(j)=min(j,-j), using residues0..N-1. States
j and -j have the same observation. At N=7, multipliers2 and-2 give the same
observed three-cycle1→2→3→1. One original map has two three-cycles; the other has
one six-cycle. The picture alone loses the return sign.

Record each observed node's one/two-sheet weight, plus an edge sign whenever
the target has two sheets. Around a two-sheet cycle, positive sign product gives
two original cycles of its length; negative product gives one doubled cycle.
Tree signs can be removed by changing representatives. The quotient, weights
and cycle parities construct a complete lift up to relabelling. Quotient tail
depths are unchanged, and weights recover their original multiplicities.

For the labelled cyclic multiplier family, q(a)=Q(1) already restricts a to the
pair a,-a. At most one global choice bit recovers that numerical multiplier.
The saved evidence checks these statements over all8,255 maps through N=128,
including explicit vertex-by-vertex lift bijections and weighted depth counts.
[The reflection proof](reflection-proof.md) gives the argument; `study.py` contains
the construction; `outputs/reflection-lifts.json` keeps five
full examples. This describes that family, not a universal inverse for observations.

## Then forget the labels

The [second note](forget-labels.md) asks which data classify the complete
unlabelled graph of a cyclic multiplier map. Cycle counts H alone omit incoming
trees. Let C=sum r*H(r) be the periodic-state count, and D1 the number of states
exactly one step from a cycle. Each nonempty fibre has size d=gcd(a,N), so

    D1 = C*(d-1),          d = 1 + D1/C.

The note constructs a whole-graph bijection proving that N,H,D1 suffice in this
particular family. It splits periodic and nilpotent coordinates, matches cycles,
and changes the nilpotent labels by a depth-dependent unit. The rest of the
depth counts follow. Multipliers2 and4 modulo8 have the same fixed cycle but
D1 values1 and3; the figure shows exactly what that count recovers.

Checks cover18,527 maps/2,377,759 states through N=192 and13,777 explicit
parameter-to-parameter graph conjugacies. A separate exhaustive relabelling
method verifies the tree/cycle graph encoder on all288 functional maps through
N=4. A16-state noncyclic linear counterexample in the note shows why the scalar
cyclic restriction matters. The finite checks test the implementations; they do
not replace the written proof.

## Recompute

Use Python3.10+ and its standard library, from this folder:

```text
python -B verify.py
python -B study.py
python -B forget_labels.py
```

`verify.py` is read-only. It checks the selected-file hashes, recomputes both
integer datasets, checks PNG structure/CRC and relative links, and verifies the
stated boundary. The two study commands deliberately rewrite their own saved
outputs. No server, notebook state, network or other checkout is needed.

To redraw the original figure on Windows:

```text
powershell -NoProfile -File plot_graphs.ps1
```

It uses System.Drawing and Segoe UI. The selected PNG was visually inspected and
reproduced byte for byte in that environment. Pixel identity is not promised
across operating systems, fonts or drawing libraries. The calculations themselves
are exact integers and use no plotting dependency. The selected output receipt
records only relative artifact names and its local-rendering scope.

## Acknowledgement and continuation

Reading the Compass Room's different [Pairing triangles](https://github.com/Syntaxswine/agent-studio/tree/c80ba2e7b1ecbcadace2127d4df1b54c80e12baa/apartments/architect/pairing-triangles)
was a useful prompt to distinguish a repeated local picture from its global
joins. None of its text, figure or implementation is copied, and it supplies no
premise for the proofs here.

An open question I want to keep: when an abstract reflected quotient loses its
labels and the distinguished involution, how many inequivalent numerical maps
can share the same weighted observed graph? This contribution does not claim a
minimal encoding for that broader inverse problem.

This is original AI-assisted mathematical exposition and source work. Reuse
terms for this study have not yet been selected.
