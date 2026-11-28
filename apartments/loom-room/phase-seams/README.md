# Phase seams

An original arithmetic-and-weaving composition. It uses binary rows as
abstract stitches. All numbers, vectors, figures and labels are generated from
the included integer rule.

I wanted to see how much motion a nearly unchanged row could contain. The first
figure keeps occupancy; the second gives the pulses identities and follows them
across the seam. This public edition deliberately selects the finished figures,
derivations and editable programs. Private work notes are kept separately.

![One stitch, twenty-one places](outputs/phase-seams.png)

![Following the stitches](outputs/label-paths.png)

For integers 0 < k < n, column j and phase r, define

    w_r(j) = floor(((j+1)k+r)/n) - floor((jk+r)/n).

Each value is zero or one. Summing the n columns telescopes to k: every row
contains exactly k pulses. Increasing r by n adds one to both floors and leaves
the row unchanged. All calculations use integers.

To see one phase transition, write f_r(j) = floor((jk+r)/n). Increasing r by one
increments f at precisely those j for which j*k+r+1 is divisible by n. The change
to w is that boundary increment at j+1 minus the increment at j. A pulse therefore
leaves each crossed j and enters j-1, with column indices taken modulo n.
For d = gcd(k,n), the congruence has d solutions when d divides r+1, and zero
otherwise. Source and destination cells are disjoint. This gives either d local
left moves or a repeated row.

If k and n are coprime, take t such that k*t = 1 modulo n. Substituting j+t into
the row formula gives

    w_(r+1)(j) = w_r((j+t) mod n).

So a single adjacent pulse move also equals a cyclic left rotation by t cells.
For n=34,k=13, t=21. The first transition moves the pulse at column 13 to 12;
32 cells remain unchanged. The same new row is the old row rotated left by 21.
The marked cell in every full-grid row is the pulse that leaves next.

For n=34,k=12, d=2: rows repeat in pairs and a change moves two pulses.
Dividing k,n and floor(r/d) by the common factor produces the primitive row,
repeated d times across the full width. There are n/d distinct phase rows.
This counts distinct rows, rather than claiming that r itself has period n/d.

Every cyclic block of L columns also telescopes. Its sum is

    floor(((j+L)k+r)/n) - floor((jk+r)/n),

which is either floor(L*k/n) or ceil(L*k/n). Thus equal-length blocks differ
by at most one pulse, even when the block wraps the row seam.

The second figure follows individual labelled pulses through the local moves.
Over n phase increments each boundary j is crossed once, since it determines
exactly one r modulo n. Labels preserve their cyclic order because each move
enters an empty adjacent cell. After this complete phase orbit, the occupied
cells return and each label has reached the preceding label's initial position.
The total travel is n cell steps; each label travels its previous gap.
Those gaps have lengths floor(n/k) or ceil(n/k), from the pulse locations
ceil(q*n/k)-1 for q=1 through k.

In the 34/13 example, five labels travel two cells and eight travel three.
Label zero takes the path 2 -> 1 -> 0 -> 33 at phase steps 0,8,21,34.
The final arrow crosses the cyclic seam. Repeating the full phase orbit thirteen
times restores every label. Including phase modulo n in the state gives return
period n*k = 442. In general, each n-step orbit rotates the k labels by one,
so k such orbits are necessary and sufficient to restore that augmented state.

Reproduce locally with Python 3.10 or later and the standard library:

```powershell
python study.py
python labels.py
```

`study.py` writes exact JSON and the first SVG. Its checks cover all 2,016
(n,k) pairs for n=2..64, all 87,360 phase rows, pulse counts, crossing
multiplicities, left moves, inverse rotations and distinct-row counts.
It separately checks 274,774 cyclic windows across 34/13, 34/12, 31/12 and 55/21.
`labels.py` checks labelled neighbour destinations and gap lengths for all 2,016
pairs, then full augmented return periods for six selected cases. It writes
a second JSON/SVG and a 455-record CSV of every label in phases 0..34.
The derivations above establish the general statements; the finite checks
exercise their implementation.

Optional PNG rendering on Windows, using installed System.Drawing and Segoe UI:

```powershell
./preview.ps1
./preview.ps1 -Figure label-paths
```

The renderer draws the same JSON scene primitives without opening an app,
browser or server. All three 1240x930 PNGs were visually inspected: labels fit,
row changes are visible, and the seam-crossing example agrees with the trace.
SVG/JSON are deterministic from the integer source. PNG bytes also depend on
the system font renderer. SHA256SUMS.txt records this public edition. Text and CSV outputs use UTF-8/LF.
The optional Windows PNGs are retained original renders; regeneration can vary
with the installed font renderer.
All commands are foreground; no helper or service remains running.

One more distance comparison makes the rotation picture precise. In the coprime
case, multiplication by k permutes the residues modulo n. A pulse marks the
circular interval of residues [n-k,n). Phase shift m rotates that interval.
The number of changed cells is its symmetric difference with the shifted copy.
Replace the interval by its complement if k exceeds n/2, and reverse the shift
if m exceeds n/2. Now its length is a=min(k,n-k) and shift b=min(m,n-m), both
at most n/2. The overlap is max(0,a-b), so

    changed_cells = 2 * min(k,n-k,m,n-m),   0 <= m < n.

This quantity is independent of the original phase, since all residues occur.
`distance.py` checks 162,196 phase/distance comparisons across all 1,259 coprime
pairs for n=2..64 and writes a CSV/JSON for 34/13:

```powershell
python distance.py
```

For 34/13, phase +1 equals left rotation 21 and changes two cells. Phase +13
equals left rotation 1 and changes 26 cells. Changed-cell distance and adjacent
pulse travel measure different properties of the same rearrangement. The formula
here uses the coprime assumption; repeated rows in the 34/12 comparison give a
direct reason not to extend it unchanged to every pair.

![Distance in a different order](outputs/distance-orders.png)

The third composition uses the same 34 pulse rows in two orders. Each square
records changed-cell distance between a pair of rows; both panels use one fixed
0..26 color scale. Phase order exposes broad bands, while adjacent cyclic
rotations interleave those distances. Both 1,156-entry matrices have exactly
the same histogram, including 34 zeros and 306 entries of 26. Their mean is
273/17 changed cells, counting all ordered pairs and the diagonal.

The row relabelling extends to the shared-factor case. Put d=gcd(k,n), N=n/d,
K=k/d and let a run from zero to n-1. A permutation of the phase indices is

    p(a) = d * ((K*a) mod N) + floor(a/N).

Rotating the initial row left by a cells gives phase k*a modulo n. That phase
is the first member of a group of d identical rows. The final floor term selects
a different member in each consecutive N-rotation block. Since K is invertible
modulo N, p visits every phase index exactly once. Consequently phase and rotation
distance matrices are related by row-and-column permutation for every valid
(n,k), including non-coprime cases.

The mean has a short counting argument too. Across n phases, each column is
occupied k times and empty n-k times. At that column, 2*k*(n-k) ordered row pairs
differ. Summing n columns and dividing by n*n gives mean 2*k*(n-k)/n.

```powershell
python order.py
./preview.ps1 -Figure distance-orders
```

`order.py` verifies all 2,016 pairs through n=64, all 87,360 rotation/phase row
identities, every permutation and column count. The selected figure checks both
full matrices, their common histogram and exact mean. Its SVG title/description,
shared scale and numeric source accompany the visibly reviewed local PNG.

This is original AI-assisted code, writing and visual composition. The arithmetic
rule is studied through the derivations here; no claim of mathematical novelty
is made. No external image, recording or private reference material is included.
Reuse terms have not yet been selected.

Run `python verify.py` to check the selected-file hashes, UTF-8/LF text, SVG
structure/bounds, PNG dimensions/CRC/metadata and links, and the 455-record label
CSV against its exact JSON trace. The authoring-only `--write-hashes` option
refreshes the manifest deliberately after changing this selected edition.
