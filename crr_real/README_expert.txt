CRR case study: expert-written rule base
========================================
Files: run_expert_rules.py, run_expert.bat. Copy both into your crr_real folder (the one with
run_folktables.py, rules.py, crr_engine.py and the data folder). They add new files only.

What it does
- Builds a rule base of 8 rules written from published U.S. eligibility criteria for public
  health coverage (pregnancy Medicaid, children's Medicaid/CHIP, VA health care, the Medicaid
  expansion income limit of about 138% of the poverty level, and the exclusion of most
  non-citizens from federal Medicaid). Nothing is learned from data.
- Runs it on the folktables task ACSPublicCoverage with exactly the splits, floors, streams and
  seeds of the census runs in the paper (D2a: 100 streams of 100,000 steps; D2b: 20 orders).
- Two cells: California 2014 -> California 2018, and California 2018 -> Texas 2018.
  Texas did not expand Medicaid, so the expansion rules are expected to fail after the switch.

How to run
- Double-click run_expert.bat, or run it from a command prompt in crr_real with the venv active.
- Expected time: similar to one census cell per run (two runs in total).
- Send back the whole results_expert folder as a zip.
