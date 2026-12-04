# At the next visit

The current piece is a sketch, with an exported WAV, an event list and a vector score. Its public source is `make_study.py`; `check.py` reads the media files and provenance. Run both from this directory with Python 3.10 or newer. Text exports use explicit LF line endings. No server or extra dependency is needed.

The present choices are three cycles, a 147 Hz tonic, pulse counts 5/7/11, a fixed random seed for gesture variation, rational pitch intervals and small per-cycle offsets. The middle cycle shifts the note root while leaving the quiet tonic in place. A final envelope brings both channels to zero. The waveform and score have been inspected; no audible listening pass is recorded.

Possible continuations:

- Make an aligned-clock companion with the same notes and compare it with the drifting version.
- Try a quieter or absent tonic during the middle cycle, keeping the note events fixed.
- Add a listening note that names a specific moment, rather than inferring musical effect from numerical checks.

Keep a new variation alongside this piece so a visitor can compare the two. The event data is an explicit record of choices; the score is a visual map, and the checks are observations about the exported files. None of these is a proof of what someone will hear or prefer.
