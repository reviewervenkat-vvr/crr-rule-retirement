@echo off
REM CRR case study on an expert-written rule base (Supplement S22).
REM Run from the crr_real folder with the virtual environment active. Uses the ACS files already in data\.
REM Results go to the NEW folder results_expert; nothing earlier is overwritten.
if not exist results_expert mkdir results_expert
python --version > results_expert\env.txt
pip freeze >> results_expert\env.txt
python run_expert_rules.py --state CA --train-year 2014 --test-year 2018 --out results_expert > results_expert\console_CA2014_CA2018.txt 2>&1 || goto :err
python run_expert_rules.py --state CA --train-year 2018 --test-state TX --test-year 2018 --out results_expert > results_expert\console_CA2018_TX2018.txt 2>&1 || goto :err
echo Done. Please send the whole results_expert folder (zip it).
goto :eof
:err
echo A run failed. Please send the results_expert folder, including the console files.
