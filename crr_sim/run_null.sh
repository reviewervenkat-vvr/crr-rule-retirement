#!/bin/bash
cd "$(dirname "$0")"
for c in $1; do for m in 5 20; do python3 crr_sim.py $c $m 2000 20000 $((RANDOM)) >> log.txt 2>&1; done; done
