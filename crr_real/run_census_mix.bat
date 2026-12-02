@echo off
REM Change-time mixture comparator on the census coverage task, temporal shift (Supplement S19).
REM Run from the crr_real folder. Results go to the NEW folder results_census_mix; nothing earlier is overwritten.
python --version > results_census_mix_env.txt
pip freeze >> results_census_mix_env.txt
python run_census_mix.py --task coverage --state CA --train-year 2014 --test-year 2018 --methods none,modeA,modeB,modeM,modeMs --out results_census_mix --label mixture || goto :err
python -X utf8 summ_mix.py results_census_mix
echo.
echo Done. Send the folder results_census_mix and results_census_mix_env.txt.
goto :eof
:err
echo A step failed. Copy the error message above and send it.
