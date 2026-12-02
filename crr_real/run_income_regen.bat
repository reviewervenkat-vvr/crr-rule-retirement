@echo off
REM Regenerate the income-task census results (Tables 12-13) with every method,
REM using the archived configuration and the default seed (2026). Run from the crr_real folder
REM with the virtual environment active. Results go to a NEW folder; nothing earlier is overwritten.
python --version > results_income_regen_env.txt
pip freeze >> results_income_regen_env.txt
python run_folktables.py --state CA --train-year 2014 --test-year 2018 --out results_income_regen || goto :err
python run_folktables.py --state CA --train-year 2018 --test-state TX --test-year 2018 --out results_income_regen || goto :err
python -X utf8 summarize.py results_income_regen
echo.
echo Done. Send the whole results_income_regen folder and results_income_regen_env.txt.
goto :eof
:err
echo A step failed. Copy the error message above and send it.
