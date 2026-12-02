@echo off
REM Everything still pending for the KBS revision, in one run (about 30-60 minutes).
REM 1) ADWIN and HDDM-A on the income streams (review Issue 3)
REM 2) A second real task, ACSPublicCoverage, with all methods (review Issue 5)
REM Uses the census files already in the data folder (no new download for 2014/2018 CA and TX).
REM Run from this folder with crr_env active.
python run_folktables.py --state CA --train-year 2014 --test-year 2018 --methods none,adwin,hddm --out results_pending || goto :err
python run_folktables.py --state CA --train-year 2018 --test-state TX --test-year 2018 --methods none,adwin,hddm --out results_pending || goto :err
python run_folktables.py --task coverage --state CA --train-year 2014 --test-year 2018 --out results_pending || goto :err
python run_folktables.py --task coverage --state CA --train-year 2018 --test-state TX --test-year 2018 --out results_pending || goto :err
python run_stream_csv.py --elec2 --methods adwin,hddm --out results_pending
python -X utf8 summarize.py results_pending
echo.
echo Done. Send results_pending\summary.md and the fig7_*.png files back.
goto :eof
:err
echo A step failed. Copy the error message above and send it.
