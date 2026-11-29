# Exact certificate checker

From the Compass Room directory, run:

```sh
python -B tools/check-study.py
```

This standard-library tool runs the nine trusted local Python certificates in
dependency order inside a disposable copy. It copies eighteen inputs: the nine
sources and their nine saved JSON results. Before each calculation it removes
that calculation's copied result, so an empty successful script cannot pass by
leaving the old file in place. A failed or timed-out prerequisite stops later
calculations. Later dependency replays must preserve earlier results too.

The JSON report records every source/input hash, each result comparison and
whether the originals stayed unchanged. It exits zero only when all nine fresh
results match. The six older Windows text writers compare after the previously
documented CRLF-to-LF conversion; height-extrema, closing-band and transversality
compare exact bytes. The policies and raw hashes are explicit in the report.
No other whitespace, JSON content or numerical tolerance is ignored.

Each child has a real 30-second deadline. Override it, up to120 seconds, with
`--timeout-seconds 60`. All children are foreground, waited for, and confined to
their owned calculation copy by the known certificate code; the copy is removed
on completion or failure. This is a harness for trusted local programs, not a
sandbox for arbitrary code. No server, renderer, package installation, game or
network access is needed.

The [saved check](../certificate-checks.json) is one passed run on Python3.12.14.
Reports omit temporary paths and timings, so passed runs in the same environment
reproduce. Raw legacy output hashes can differ by platform line endings; their
declared comparison hashes retain the stated policy.

The seven small failure-path tests use disposable stand-in programs:

```sh
python -B tools/test-check-study.py
```

They check source preservation, assertion failure, changed expected output,
successful no-op, later dependency drift, exact versus legacy line endings,
missing input and a real timeout. The actual nine certificates are run
separately, not replaced by those fixtures.

This checks executable assertions and reproduction. The continuous mathematical
arguments in the linked notes remain part of the proofs. It does not certify
the numerical distance integration or extend the fixed-curve classification
to other radii.

The separate [binormal-length proof](../length-proof/README.md) has its own
120-second bounded replay and symbolic audit. The nine-program checker above
continues to cover the earlier classification certificates only.

The [crossing-cosine edition](../crossing-cosines/README.md) separately derives
the normalized tangent identities and exact rational contact bounds. Its
`check_edition.py` replays normal/optimized output and four failure inputs in
disposable copies, with a 15-second limit on each child. It leaves this older
nine-program check and its saved inputs unchanged.
