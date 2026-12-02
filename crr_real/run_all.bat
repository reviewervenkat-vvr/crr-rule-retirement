@echo off
REM CRR real-data experiments. Run from this folder with the virtual environment active.
python run_folktables.py --state CA --train-year 2014 --test-year 2018 --out results_real || goto :err
python run_folktables.py --state CA --train-year 2018 --test-state TX --test-year 2018 --out results_real || goto :err
python run_stream_csv.py --elec2 --out results_real
python summarize.py results_real
echo.
echo Done. Send results_real\summary.md and results_real\fig7_*.png back.
goto :eof
:err
echo A step failed. Copy the error message above and send it.
