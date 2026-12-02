cd "$(dirname "$0")"
OUT=results_rev python3 crr_review.py 0 500 20000 11 >> log_rev.txt 2>&1
OUT=results_rev python3 crr_review.py 10000 500 20000 12 >> log_rev.txt 2>&1
echo REVDONE >> log_rev.txt
