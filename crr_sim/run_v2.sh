#!/bin/bash
cd "$(dirname "$0")"; export OUT=results_v2
for job in "$@"; do python3 crr_sim.py $job >> log_v2.txt 2>&1; done
