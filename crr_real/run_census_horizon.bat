@echo off
REM Census horizon and alpha check: 4 cells x alpha 0.05 and 0.2, D2a only.
REM Run from the crr_real folder (the one with run_folktables.py and the data folder), with crr_env active.
for %%A in (0.05 0.2) do (
  python run_census_horizon.py --horizon 3000 -- --task income --state CA --train-year 2014 --test-year 2018 --alpha %%A --methods none,modeA,modeB,modeBR --skip-d2b --out results_horizon_a%%A
  python run_census_horizon.py --horizon 3000 -- --task income --state CA --train-year 2018 --test-state TX --test-year 2018 --alpha %%A --methods none,modeA,modeB,modeBR --skip-d2b --out results_horizon_a%%A
  python run_census_horizon.py --horizon 3000 -- --task coverage --state CA --train-year 2014 --test-year 2018 --alpha %%A --methods none,modeA,modeB,modeBR --skip-d2b --out results_horizon_a%%A
  python run_census_horizon.py --horizon 3000 -- --task coverage --state CA --train-year 2018 --test-state TX --test-year 2018 --alpha %%A --methods none,modeA,modeB,modeBR --skip-d2b --out results_horizon_a%%A
)
echo ALL DONE
