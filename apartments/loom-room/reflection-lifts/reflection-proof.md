# Folding antipodes and retaining signs

For N >= 2 and integer a, let T(j)=a*j mod N. Observe only
q(j)=min(j mod N, -j mod N), identifying a state with its reflection. The induced
map is Q(q)=q(a*q). It is well defined because T commutes with reflection.
All computations use integers; no floating cosine observation is needed.

The smallest useful contrast I found is N=7. The maps a=2 and a=-2 (5 modulo7)
have identical observed successor arrays [0,2,3,1]. Besides zero, Q has one
three-cycle, 1 -> 2 -> 3 -> 1. The original maps differ:

    a= 2: (0), (1,2,4), (3,6,5)
    a=-2: (0), (1,5,4,6,2,3)

The bare quotient hides whether that visible three-cycle came from two
three-cycles or one six-cycle.

Each observed node has weight two, except 0 and N/2 when N is even, which have
weight one. The weights sum to N. For an edge whose target has two sheets,
record epsilon=+1 if T of the canonical representative reaches the positive
representative, and -1 if it reaches the negative representative. An edge into
a weight-one node needs no sign. A weight-one source cannot lead to a two-sheet
target, since a reflection-fixed state has a reflection-fixed image.

Consider a quotient cycle of length r with two sheets throughout. The product
P of its edge signs is the return sign after one circuit. If P=+1 there are two
original cycles of length r; if P=-1 there is one cycle of length2r. A cycle of
weight-one nodes has one lift of its original length. These rules recover every
original cycle count. They apply even when multiplication is noninvertible:
the restriction of a finite map to a cycle is still cyclic.

Quotient tail depth is unchanged. Suppose the first repeated observation occurs
at times s and s+r. The actual states are equal or are reflections. In the latter
case applying T^r again returns the actual state at time s. Thus that state was
already periodic; s cannot be earlier than the original cycle entry. Conversely
an original repeated state repeats its observation. The two entry times agree.
Weighting each quotient node's depth by its sheet count recovers the full depth
histogram.

Individual edge signs depend on the choice of representative. Flipping the
representative at vertex v by g(v) in {+1,-1} changes an edge sign to

    epsilon_new(v) = g(v) * epsilon(v) * g(Q(v)).

The factors cancel around a cycle, so its product is invariant. Choose new
representatives to make every tree edge positive and every cycle edge positive
except one carrying P. This gives a canonical lift from the quotient graph,
weights and one parity bit per two-sheet cycle. The program constructs a
vertex-by-vertex bijection and checks every lifted edge, rather than comparing
only period histograms. This is a sufficient description of the unlabelled lift;
it does not restore the original numerical state labels.

For this particular labelled linear family there is additional compression.
Q(1)=q(a) restricts a to precisely the pair a,-a; these give the same Q. Hence
at most one global bit, rather than one independent bit per cycle, restores
the labelled multiplier map. Fixed signs a=-a need no choice.

The raw cycle histograms of a and -a differ exactly when Q contains an odd-length
two-sheet cycle. For an even-length cycle the signs all reverse but their
product stays unchanged, so its lift has the same periods. If an odd two-sheet
cycle of length r exists, one of a^r*j=j or a^r*j=-j holds at a non-fixed state.
The two congruences have gcd(a^r-1,N) and gcd(a^r+1,N) solutions. Their gcd divides
2, and the presence of that non-fixed cycle makes at least one count exceed2;
therefore these counts cannot be equal. Since r is odd, they count fixed points
of the r-th iterates of a and -a respectively. Different fixed-point counts
imply different period histograms. In the absence of odd two-sheet cycles the
canonical lifts are equivalent, including their attached trees.
