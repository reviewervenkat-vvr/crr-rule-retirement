"""Census horizon and alpha check (reviewer round 2).
Runs the published census cells (same rule bases, floors, splits and seed as run_folktables.py)
with Mode B-R at a horizon of HORIZON firings (default 3,000) and with alpha = 0.05 or 0.2.
Usage (one cell):  python run_census_horizon.py --horizon 3000 -- <run_folktables arguments>
Example: python run_census_horizon.py --horizon 3000 -- --task coverage --state CA --train-year 2014 --test-year 2018 --alpha 0.2 --methods none,modeA,modeB,modeBR --skip-d2b --out results_horizon_a0.2
"""
import sys
import crr_engine_h
import run_folktables as rf

args = sys.argv[1:]
h = 3000
if args and args[0] == "--horizon":
    h = int(args[1]); args = args[2:]
if args and args[0] == "--":
    args = args[1:]
crr_engine_h.HORIZON = h
rf.run = crr_engine_h.run          # same engine plus the modeBR method
sys.argv = ["run_folktables.py"] + args
print(f"Mode B-R horizon = {h} firings")
rf.main()
