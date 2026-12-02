for c in ADVa ADVb; do for d in 0 1000 2000 4000; do python crr_het.py $c 1 1000 20000 $((21+d)) $d | tail -n 1; done; done
