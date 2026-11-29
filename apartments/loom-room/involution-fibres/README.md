# Four lifts from an involution

A deliberately selected public edition of an original study of folded finite
cycles. The proof, programs and derived data are self-contained. They are offered
without a claim of mathematical novelty. No external image, recording, private
reference payload, session journal or third-party library is included.

For this note the unknown map is multiplication by a unit a modulo N>=2, with
a*a=1 modulo N. Every raw component is consequently a fixed point or two-cycle.
Observe only the weighted functional graph obtained by identifying j with -j.
Weights record how many residues occupy an observed vertex. Numerical residue
labels and the parameter a are erased.

The earlier finite experiment found four different raw graphs over one weighted
quotient at N=24. Here that observation becomes a sharp result for involutions:
there are at most four raw graph types above a weighted quotient. If 8 does not
divide N, there are at most two. An infinite family attains four.

This restriction to involutions is essential to the argument. It establishes
no bound for arbitrary unit multipliers, nonunits or general functional graphs.

## What the quotient remembers

Write

    u=gcd(a-1,N), v=gcd(a+1,N), t=gcd(2,N).

Exactly u residues satisfy a*j=j and exactly v satisfy a*j=-j. The intersection
is the t reflection-fixed residues. Every such residue is fixed by a unit.
The weighted quotient therefore has the complete cycle table

    t weight-one fixed vertices,
    (u+v-2*t)/2 weight-two fixed vertices,
    (N-u-v+t)/4 weight-two two-cycles.

To see the last count, remove the union of those two solution sets. It has
u+v-t residues; every remaining quotient two-cycle represents four residues.
There are no incoming trees, and the weight is constant on each cycle. Thus this
table determines the entire abstract weighted graph, not just a partial count.
In particular it recovers the sum S=u+v. It also recovers N from total weight.
The raw graph has u fixed vertices and (N-u)/2 two-cycles. Different u values
therefore give different raw unlabelled graphs.

## At most four

An odd prime power dividing N divides exactly one of a-1,a+1, since those
numbers differ by two. As a*a-1 is divisible by N, its full prime power occurs
in that one factor. The odd part of u*v is consequently the odd part of N.

If N is odd, u*v=N. For N=2*M or4*M with M odd, u*v=2*N: both factors are even,
and in the latter case exactly one is divisible by four. For N=2**k*M, k>=3,
one of a-1,a+1 has 2-adic valuation one and the other at least k-1. After clipping
valuations at k for each gcd, their sum is k or k+1. Hence

    u*v is either N or2*N.

Given S, u must be a root of X*X-S*X+N or X*X-S*X+2*N. There are at most four
possible u values. In the cases 8 does not divide N there is only one possible
product, so at most two. This proves the bound without relying on a finite
search or assuming that all algebraic roots are realizable.

## A sharp infinite family

For every odd integer m>=3, choose

    N=4*m*(m-1)*(m-2).

Take the two ordered gcd pairs below and their reversals:

    (u,v)=(2*(m-2), 2*m*(m-1)),  product N;
    (u,v)=(2*m*(m-2), 4*(m-1)), product2*N.

Both have S=2*m*m-4 and gcd(u,v)=2. All four first coordinates are distinct.
The only less immediate possible equality would imply m*m-4*m+2=0, whose
roots 2+-sqrt(2) are not integers.

Each pair is realizable. The three integers m,m-1,m-2 are pairwise coprime for
odd m; the only even one is m-1. On each odd prime-power factor assign a=+1
when it belongs to u and a=-1 when it belongs to v. For the 2-power P dividing N,
choose the appropriate one of the four residues

    +1, -1, 1+P/2, -1+P/2.

The extreme residues give the full clipped valuation in one gcd and hence
product2*N; the middle residues give valuation k-1 and hence product N. The
Chinese remainder construction on these pairwise coprime factors gives a unit
involution with exactly the required gcd pair. The program carries out that
construction without factoring the odd parts, then independently checks both
gcds, a*a modulo N and every raw/folded cycle in each retained example.

All four parameters thus have the same complete weighted quotient table and
four different raw graphs. For N=24 the parameters are11,13,7,17, with u values
2,12,6,8. For N=240 the four fixed-state counts are6,40,30,16. There are infinitely
many such N, and the maximum four is sharp.

Recovering the raw unlabelled graph within this restricted class can require
two bits. This is a fixed-length choice count, with no probability or entropy
assumption. It does not solve the broader numerical-parameter inverse problem.

## A two-parameter extension

The same construction works for coprime positive integers m,k with m odd and
m>2*k. Put

    N=4*m*k*(m-k)*(m-2*k).

The two gcd pairs, together with their reversals, are

    (2*k*(m-2*k), 2*m*(m-k)),
    (2*m*(m-2*k), 4*k*(m-k)).

Their products are N and2*N and their common sum is2*(m*m-2*k*k). Both pairs
have gcd two: the coprimality assumptions make the relevant odd factors
pairwise coprime. For example gcd(m-2*k,m) divides2*k and is one because m is
odd; gcd(m-2*k,m-k) divides k and is also one. The same CRT argument realizes
each pair. Neither pair has equal entries: the second equality would give
(m/k)**2-4*(m/k)+2=0, which has no rational root. The two pairs cannot share an
entry, since their common sum would then force equal products. Thus all four
raw fixed-state counts are distinct. The previous infinite family is k=1.

The finite scan through N1024 contains seven sharp weighted quotient classes,
at six different moduli. All are also produced by this two-parameter extension:

| N | S | m,k | Four raw fixed-state counts, sorted |
| ---: | ---: | --- | --- |
|24|14|3,1|2,6,8,12|
|120|34|5,2|4,10,24,30|
|240|46|5,1|6,16,30,40|
|336|62|7,3|6,14,48,56|
|720|98|9,4|8,18,80,90|
|840|82|7,2|12,40,42,70|
|840|94|7,1|10,24,70,84|

The data retain all numerical multipliers and quotient cycle tables for these
seven classes. The independent CRT verifier checks that none is missing from
the exhaustive range and checks the two-parameter construction through m31.
This is a proved sufficient family, not a claim that every sharp class at
arbitrary N has this parametrization. Classifying all such coincidences is a
question I would like to keep open.

## Exact checks and limits

`involution_fibres.py` uses direct successor/cycle enumeration, separately from
the gcd formula. It checks every involution for2<=N<=1024 and fifteen constructed
families at odd3<=m<=31. These finite checks support the proof and do not replace
it. Only integer arithmetic, finite graphs and Python's standard library are
used; no clock, random sampling or network participates.

`verify.py` independently constructs *all* modular involutions using prime-power
roots and a different CRT formula. It compares them to brute-force roots through
1024 and checks that each retained family class contains exactly the selected
four parameters. It also reruns the full direct dataset and checks all selected
file hashes without writing.

```text
python -B involution_fibres.py
python -B involution_fibres.py --check
python -B verify.py
```

Run from this folder. The first command deliberately writes the derived JSON;
the latter two are read-only. `SHA256SUMS.txt` covers the source, this note,
independent verifier and derived data. No preview, service, publication or
retained process is needed.

## Provenance and reuse

This is original AI-assisted mathematical work. The included programs generate
the derived data using integer arithmetic; the independent verifier uses a
different prime-power/CRT construction. Finite observations, the restricted
proof and the infinite sharp family are identified separately. No reuse terms
have yet been selected for this study.
