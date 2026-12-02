#!/bin/bash
# v1.31 extensions: delayed labels and rule-dependent selective labels (crr_ext.py)
cd "$(dirname "$0")"
export METHODS=modeA,modeB
O=results_ext
job(){ "$@" >> $O/log.txt 2>&1; }
mkdir -p $O
# delayed labels: null cells and single-rule scenario, d in {0,100,1000}
for d in 0 100 1000; do
  DELAY=$d OUT=$O TAG=_d$d job python3 crr_ext.py N0 20 2000 20000 7101 &
  DELAY=$d OUT=$O TAG=_d$d job python3 crr_ext.py N4 20 2000 20000 7104
  wait
  DELAY=$d OUT=$O TAG=_d$d job python3 crr_ext.py ALT 20 500 20000 7111 0 0 0.7 &
  DELAY=$d OUT=$O TAG=_d$d job python3 crr_ext.py ALT 20 500 20000 7112 10000 0 0.7
  wait
done
# selective labels: validity in the SPLIT cell (precision 0.72/0.92 on a fine checkerboard, about 0.82 per rule)
SELECT=all OUT=$O TAG=_all job python3 crr_ext.py SPLIT 20 2000 20000 7201 &
SELECT=audit AUDIT_Q=0.1 OUT=$O TAG=_audit0.1 job python3 crr_ext.py SPLIT 20 2000 20000 7201
wait
SELECT=audit AUDIT_Q=0.5 OUT=$O TAG=_audit0.5 job python3 crr_ext.py SPLIT 20 2000 20000 7201 &
SELECT=biased OUT=$O TAG=_biased job python3 crr_ext.py SPLIT 20 2000 20000 7201
wait
# selective labels: power against the audit rate (declining rule 0 falls to 0.70 at the start)
for q in 1 0.5 0.25 0.1 0.05; do
  SELECT=audit AUDIT_Q=$q OUT=$O TAG=_q$q job python3 crr_ext.py ALT 20 500 40000 7301 0 0 0.7
done
echo done >> $O/log.txt
