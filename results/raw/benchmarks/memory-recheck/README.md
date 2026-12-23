# Repeated memory-release check (multi-file)

In the recorded run (`../memory-multi-file.json`, 2026-12-20T13:17Z) the
v2.0.0 variant, which ran last of seven variants, reported program 9 as not
collected after the flush, while the heap after the flush (0.41 MB) was in the
range of the other variants (0.18 to 1.63 MB).

To check whether this repeats, `memory-release.mts` was run three more times
on 2026-12-20 (the output files were written at 18:07:05Z, 18:08:01Z and
18:08:24Z) with the variant order
`v2.0.0,baseline,v2.0.0` (so v2.0.0 is both first and last):

    node --expose-gc --experimental-strip-types memory-release.mts 10 multi-file v2.0.0,baseline,v2.0.0 mem-check-N.json

All six v2.0.0 measurements collected 10/10 programs after the flush. The
uncollected program of the recorded run was not reproduced. These runs
overlapped experiment J (`../../backends/`, 18:06:17Z to 18:09:34Z) and other
CPU-heavy work on the same machine (1-minute load average 3.6 at the
start of J and 13.3 at its end); heap figures are not time measurements, but
the load is stated for completeness.
