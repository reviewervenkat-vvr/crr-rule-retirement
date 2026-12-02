@echo off
REM Two extra census experiments for the CRR revision (Sections 6.5 and 7.4).
REM Run from the crr_real folder with the virtual environment active. Uses the ACS files already in data\.
REM Results go to the NEW folder results_census_extra; nothing earlier is overwritten.
REM If the run stops, run this file again: finished cells are skipped.
python --version > results_census_extra_env.txt
pip freeze >> results_census_extra_env.txt
set S=--methods none,modeA,modeB,cs,binomB --floor-mode poolA --skip-d2b --out results_census_extra
REM ---- Experiment 1: floors at pool-A precision (margin 0) or 1 point below, on a stream without shift ----
python run_census_extra.py --task income   --state CA --train-year 2014 --test-year 2018 %S% --stream null --margin 0 --label null_m0 || goto :err
python run_census_extra.py --task income   --state CA --train-year 2018 --test-state TX --test-year 2018 %S% --stream null --margin 0 --label null_m0 || goto :err
python run_census_extra.py --task coverage --state CA --train-year 2014 --test-year 2018 %S% --stream null --margin 0 --label null_m0 || goto :err
python run_census_extra.py --task coverage --state CA --train-year 2018 --test-state TX --test-year 2018 %S% --stream null --margin 0 --label null_m0 || goto :err
python run_census_extra.py --task income   --state CA --train-year 2014 --test-year 2018 %S% --stream null --margin 0.01 --label null_m001 || goto :err
python run_census_extra.py --task income   --state CA --train-year 2018 --test-state TX --test-year 2018 %S% --stream null --margin 0.01 --label null_m001 || goto :err
python run_census_extra.py --task coverage --state CA --train-year 2014 --test-year 2018 %S% --stream null --margin 0.01 --label null_m001 || goto :err
python run_census_extra.py --task coverage --state CA --train-year 2018 --test-state TX --test-year 2018 %S% --stream null --margin 0.01 --label null_m001 || goto :err
REM ---- Experiment 1b: the same tight floors (margin 0) on the usual shifting stream ----
python run_census_extra.py --task income   --state CA --train-year 2014 --test-year 2018 %S% --stream shift --margin 0 --label shift_m0 || goto :err
python run_census_extra.py --task income   --state CA --train-year 2018 --test-state TX --test-year 2018 %S% --stream shift --margin 0 --label shift_m0 || goto :err
python run_census_extra.py --task coverage --state CA --train-year 2014 --test-year 2018 %S% --stream shift --margin 0 --label shift_m0 || goto :err
python run_census_extra.py --task coverage --state CA --train-year 2018 --test-state TX --test-year 2018 %S% --stream shift --margin 0 --label shift_m0 || goto :err
REM ---- Experiment 2: finer bet grid, published floors, usual D2a and D2b streams ----
set G=--methods none,modeA,modeB --grid fine --out results_census_extra --label finegrid
python run_census_extra.py --task income   --state CA --train-year 2014 --test-year 2018 %G% || goto :err
python run_census_extra.py --task income   --state CA --train-year 2018 --test-state TX --test-year 2018 %G% || goto :err
python run_census_extra.py --task coverage --state CA --train-year 2014 --test-year 2018 %G% || goto :err
python run_census_extra.py --task coverage --state CA --train-year 2018 --test-state TX --test-year 2018 %G% || goto :err
python -X utf8 summ_extra.py results_census_extra
echo.
echo Done. Send the whole results_census_extra folder and results_census_extra_env.txt.
goto :eof
:err
echo A step failed. Copy the error message above and send it.
