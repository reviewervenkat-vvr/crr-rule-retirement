#!/bin/bash
# v1.34: variable and label-dependent delays (crr_ext2.py)
cd "$(dirname "$0")"
export METHODS=modeA,modeB
O=results_ext2; mkdir -p $O
job(){ "$@" >> $O/log.txt 2>&1; }
for spec in geom:100 geom:1000 label:1000; do
  mode=${spec%%:*}; d=${spec##*:}
  DELAY_MODE=$mode DELAY=$d OUT=$O TAG=_${mode}$d job python3 crr_ext2.py N0 20 2000 20000 7101 &
  DELAY_MODE=$mode DELAY=$d OUT=$O TAG=_${mode}$d job python3 crr_ext2.py N4 20 2000 20000 7104 &
  DELAY_MODE=$mode DELAY=$d OUT=$O TAG=_${mode}$d job python3 crr_ext2.py ALT 20 500 20000 7111 0 0 0.7 &
  DELAY_MODE=$mode DELAY=$d OUT=$O TAG=_${mode}$d job python3 crr_ext2.py ALT 20 500 20000 7112 10000 0 0.7 &
  wait
done
echo done >> $O/log.txt
