@echo off
rem Regenerates the census and Elec2 result files used in the paper (Tables 11, 12, S4, S6, S25.3; Figs. 6 and 7).
rem The paper's files are in ..\crr_sim\results_income_regen and ..\crr_sim\results_cov_regen.
python --version > results_regen_env.txt
pip freeze >> results_regen_env.txt
python run_folktables.py --state CA --train-year 2014 --test-year 2018 --out results_income_regen || goto :err
python run_folktables.py --state CA --train-year 2018 --test-state TX --test-year 2018 --out results_income_regen || goto :err
python -X utf8 summarize.py results_income_regen
python run_folktables.py --task coverage --state CA --train-year 2014 --test-year 2018 --out results_cov_regen || goto :err
python run_folktables.py --task coverage --state CA --train-year 2018 --test-state TX --test-year 2018 --out results_cov_regen || goto :err
python run_stream_csv.py --elec2 --out results_cov_regen || goto :err
python -X utf8 summarize.py results_cov_regen
goto :eof
:err
echo A step failed; see the message above.
exit /b 1
