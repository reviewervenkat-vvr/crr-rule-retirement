@echo off
REM Mixture comparator, follow-up (Supplement S19): no-restart variants and Mode B-R, census coverage, temporal shift.
REM Run from the crr_real folder. Results go to the NEW folder results_census_mix2; nothing earlier is overwritten.
python --version > results_census_mix2_env.txt
pip freeze >> results_census_mix2_env.txt
python run_census_mix.py --task coverage --state CA --train-year 2014 --test-year 2018 --methods none,modeA,modeB,modeM,modeMs,modeB_noR,modeM_noR,modeMs_noR,modeBR2000,modeBR5000 --out results_census_mix2 --label mixture2 || goto :err
python -X utf8 summ_mix.py results_census_mix2
powershell -command "Compress-Archive -Force results_census_mix2, results_census_mix2_env.txt $env:USERPROFILE\Downloads\census_mix2_results.zip"
echo.
echo Done. Send Downloads\census_mix2_results.zip
goto :eof
:err
echo A step failed. Copy the error message above and send it.
