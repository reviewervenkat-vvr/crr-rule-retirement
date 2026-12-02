#!/bin/bash
cd "$(dirname "$0")"
export OUT=results_horizon
run() { # renew nb
  export RENEW=$1 NB=$2
  METHODS=modeB python3 crr_horizon.py ALT 20 500 20000 2301 0 0 0.7
  METHODS=modeB python3 crr_horizon.py ALT 20 500 20000 2302 10000 0 0.7
  METHODS=modeB python3 crr_horizon.py N0 20 2000 20000 2101
  METHODS=modeB python3 crr_horizon.py N2 20 2000 20000 2103
  METHODS=modeA,modeB python3 crr_horizon.py N4 20 2000 20000 2105
}
if [ "$1" = "F" ]; then for n in 500 1000 2000 5000 0; do run 0 $n; done
else for n in 500 1000 2000 5000; do run 1 $n; done; fi
echo DONE-$1
