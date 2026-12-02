@echo off
REM Rerun HDDM-A on the real streams after the threshold fix (log(2/delta) in the mean-increase test).
REM Same seeds as before, so only the HDDM-A rows change. About 20-40 minutes.
python run_folktables.py --state CA --train-year 2014 --test-year 2018 --methods none,hddm --out results_hddm_fix || goto :err
python run_folktables.py --state CA --train-year 2018 --test-state TX --test-year 2018 --methods none,hddm --out results_hddm_fix || goto :err
python run_folktables.py --task coverage --state CA --train-year 2014 --test-year 2018 --methods none,hddm --out results_hddm_fix || goto :err
python run_folktables.py --task coverage --state CA --train-year 2018 --test-state TX --test-year 2018 --methods none,hddm --out results_hddm_fix || goto :err
python run_stream_csv.py --elec2 --methods hddm --out results_hddm_fix || goto :err
python -X utf8 summarize.py results_hddm_fix
echo.
echo Done. Send everything in the results_hddm_fix folder.
goto :eof
:err
echo A step failed. Copy the error message above and send it.
