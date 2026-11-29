# What a cycle silhouette leaves out

An original worked continuation of Reflection lifts in the Loom Room.
This selected public edition contains exact programs, examples and a constructive
argument. No claim of mathematical novelty is made.

A permutation is classified, up to relabelling, by its cycle counts. A finite
map need not be a permutation: each cycle can have incoming trees. Its cycle
counts alone lose those trees. For example, multiplication modulo 8 by 2 and
by 4 each has the single fixed cycle (0); they have different incoming trees:

| Multiplier | States at depths 0, 1, 2, 3 |
| --- | --- |
| 2 | 1, 1, 2, 4 |
| 4 | 1, 3, 4, 0 |

For the particular family T_a(j)=a*j modulo N, surprisingly little extra data
suffices. Let H(r) count cycles of length r, C=sum r*H(r) count periodic states,
and D1 count states whose first entry into a cycle takes exactly one step.

**Claim.** Two such multiplier maps on N states are isomorphic as unlabelled
functional graphs exactly when they have the same H and D1. The original
numerical state labels, multiplier and reflection identification are not
recovered by this statement.

## Recover the kernel

Every nonempty fibre of a cyclic-group endomorphism has size d=gcd(a,N).
The preimages of all C periodic states therefore number C*d. Exactly C of
those preimages are themselves periodic; the others have depth one. Hence

    D1 = C*(d-1),              d = 1 + D1/C.

This also holds for a general finite group endomorphism; what follows uses the
cyclic multiplier structure more strongly.

## Separate periodic and vanishing coordinates

Split N into two coprime factors M and R. M contains each full prime power of
N whose prime does not divide a; R contains the remaining prime powers. The
Chinese remainder representation is Z_N = Z_M × Z_R.

Multiplication by a is a permutation on Z_M. On Z_R it is nilpotent: a sufficiently
high power sends every coordinate to zero. A point in the nilpotent coordinate
cannot be periodic unless it is zero. Indeed a^r*x=x implies (a^r-1)*x=0, while
a^r-1 is a unit modulo every prime dividing R. It follows that M=C and R=N/C.
Thus the cycle histogram already determines both factors.

## Match the nilpotent trees explicitly

Suppose a and b have the same d and cycle histogram. On Z_R one can write

    a = d*u,     b = d*v              (mod R),

with u and v units. To see that a unit u exists, start with a/d modulo R/d,
where it is coprime to R/d. Any primes of R absent from R/d can be avoided by
choosing a lift using the Chinese remainder theorem. Primes dividing R/d
already do not divide that lift. The same argument gives v.

Let r=v*u^(-1) modulo R, so b=r*a. If t(x) is the number of iterations needed
to reach zero in the nilpotent coordinate, define

    f(x) = r^(-t(x))*x.

Multiplying by a unit preserves t, so f permutes each depth stratum and is a
bijection. For x≠0, t(a*x)=t(x)-1, giving

    f(a*x) = r^(-(t(x)-1))*a*x = b*f(x).

The identity holds at zero too. Thus f is a conjugacy of the complete
nilpotent trees, not merely an equality of their depth histograms.

On the periodic factor, two permutations with the same cycle counts can be
matched cycle by cycle in their directed order. The product of that cycle
matching with f, followed by Chinese remainder recombination, is a bijection
of all N states preserving every directed edge. This proves sufficiency.
Necessity follows because graph isomorphisms preserve cycles and depth one.

The program supplies the complete bijections for (N,a,b)=(8,2,6), (24,2,14)
and (35,2,18), and checks every edge. For modulo 8 the mapping from multiplier
2 to multiplier 6 is [0,3,2,1,4,7,6,5]. Different numerical maps can therefore
have exactly the same complete unlabelled graph.

## The rest of the depth counts are consequences

The nilpotent states killed by the k-th iterate number gcd(d^k,R). Therefore

    D0 = C,
    Dk = C * (gcd(d^k,R) - gcd(d^(k-1),R))      for k≥1.

No additional depth histogram is needed once N,H,D1 are known in this family.
The computation checks these exact integer counts as a separate invariant.

## A boundary, not a universal compression rule

The claim does not extend to arbitrary linear maps on arbitrary finite groups.
On the same four-bit vector space over the two-element field, nilpotent maps
with block sizes (3,1) and (2,2) both have one fixed point, a four-element kernel
and D1=3. Their depth counts are respectively

    (1,3,4,8)       and       (1,3,12).

They have different complete graphs despite identical cycle counts and D1.
The program records both explicit 16-entry successor arrays. Cyclic scalar
multiplication is an essential restriction of the claim.

## Finite evidence and independent graph comparison

Run `python -B forget_labels.py` using Python 3.10+ and the standard library.
The calculation exhausts N=2..192, 18,527 multiplier maps and 2,377,759 states.
It finds 4,750 complete unlabelled graph classes; 443 cycle-histogram classes
hide more than one complete graph. The first ambiguity occurs at N=4,
multipliers 0 and 2, whose depth-one counts are 3 and 1. There are 13,777
explicit base-to-other-parameter graph conjugacies; every vertex/edge is checked.

An independent graph comparison encodes each incoming rooted tree as its sorted
child encodings, each decorated directed cycle up to rotation, and each graph
as a sorted multiset of those components. It never treats cycle reversal as an
extra allowed operation. To check that encoder, all 288 functional maps through
N=4 are also compared using exhaustive numerical relabellings. The two methods
agree on every class, not merely on the cyclic multiplier examples.

The written proof gives the unrestricted-in-N result for this family. The
finite checks test the implementation and examples; they do not replace the
proof. All saved data are exact integers. No service, browser, audio, dependency
download, external original/game payload or publication is needed.
