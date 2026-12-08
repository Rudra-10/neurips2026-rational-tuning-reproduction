# Portable publication copy

The original independently authored execution snapshots remain textual provenance
under provenance/executed_independent_sources. The current runnable copy changes
only packaging/path configuration and limits the CLI to MedMCQA preparation/pilot.
It resolves the upstream source and caches through RATIONAL_TUNING_UPSTREAM, stores
new results under outputs/, and reads aggregate test fixtures under evidence/.
The clean optional sensitivity runner restores NumPy float64 bound types up front
and makes 20 fresh scores; the historical repair memoized four route-equivalent
values. Those execution histories must not be conflated.

No optimizer was rerun to test this publication port. Unit tests, saved aggregate
AUC replay, command-help smoke checks, upstream file hashes and an optional cache
contract test were exercised using the existing local environment. No packages
were installed. The exact environment lock is for Windows Python 3.11.9; other
platforms and an end-to-end execution of this newly packaged port remain untested.
