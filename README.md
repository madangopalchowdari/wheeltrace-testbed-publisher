# 📦 wheeltrace-testbed-publisher

[![Regression](https://github.com/madangopalchowdari/wheeltrace-testbed-publisher/actions/workflows/test.yml/badge.svg)](https://github.com/madangopalchowdari/wheeltrace-testbed-publisher/actions/workflows/test.yml)

A small C extension that exists to test [WheelTrace](https://github.com/madangopalchowdari/wheeltrace) from a publisher's side.
**It is never published**, and its metadata makes PyPI refuse it.

`prepare.py` states a release plan, builds three wheels and a source distribution, and takes a real
inventory. The uploads are simulated, so the reports are marked as synthetic. `cases.toml` holds nine
situations with the full expected answer:

| Situation | Expected |
| --- | --- |
| ✅ Complete upload | pass |
| ✅ Partial upload that completes later | pass |
| ❌ Upload stopped | gap, files not seen by the deadline |
| ❌ Build job skipped | gap in the build, not in the upload |
| ❌ Yanked file | gap |
| ❌ Different content | gap, digest mismatch |
| ❔ Upload still running | inconclusive |
| ❔ PyPI unreachable | inconclusive |
| ❔ No build evidence | inconclusive |

The runner and the [results](https://github.com/madangopalchowdari/wheeltrace-regression/blob/results/README.md) are in
[wheeltrace-regression](https://github.com/madangopalchowdari/wheeltrace-regression).
