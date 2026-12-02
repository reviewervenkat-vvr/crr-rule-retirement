CRR census horizon and alpha check (reviewer round 2)
=====================================================
Files: crr_engine_h.py, run_census_horizon.py, run_census_horizon.bat
Copy all three into your crr_real folder (the one with run_folktables.py and the data folder).
Nothing existing is changed; results go to new folders results_horizon_a0.05 and results_horizon_a0.2.

What it runs: the four published census cells (income and coverage; CA 2014 -> CA 2018 and
CA 2018 -> TX 2018), same rule bases, floors, splits and seed (2026), D2a only (100 runs of 100,000 steps).
Methods: no maintenance, Mode A, Mode B-F (horizon = stream length, as published) and Mode B-R with a
horizon of 3,000 firings (renewed at each expiry), each at alpha = 0.05 and alpha = 0.2.

How to run (Command Prompt, one command per line):
  cd C:\Users\<user>\Downloads\crr_real_experiments\crr_real
  C:\Users\<user>\crr_env\Scripts\activate
  run_census_horizon.bat

Eight runs; each should take about 5-10 minutes. It is finished when the window shows ALL DONE.
Then send the two folders results_horizon_a0.05 and results_horizon_a0.2 (four JSON files each).
