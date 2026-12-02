@echo off
REM Adds ADWIN and HDDM-A to the census and Elec2 runs (review Issue 3).
REM Uses the data already downloaded in the data folder and the same seed, so the streams
REM are the same as in results_real. Run from this folder with crr_env active.
python run_folktables.py --state CA --train-year 2014 --test-year 2018 --methods none,adwin,hddm --out results_new || goto :err
python run_folktables.py --state CA --train-year 2018 --test-state TX --test-year 2018 --methods none,adwin,hddm --out results_new || goto :err
python run_stream_csv.py --elec2 --methods adwin,hddm --out results_new
python -X utf8 summarize.py results_new
echo.
echo Done. Send results_new\summary.md back.
goto :eof
:err
echo A step failed. Copy the error message above and send it.
