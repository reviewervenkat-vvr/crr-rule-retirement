"""Supplement S20: false retirements under the average-precision contract (Definition 2) in the
single-rule scenario, from the stored runs of Supplement S19 (results_mixture/ALT_m20_nu*.json).
Rule 0 comes first in the rule base and inputs are i.i.d. uniform, so it fires with probability
p = area of its box at every step; its precision is 0.85 before nu and 0.70 after; floor 0.80.
The sum in Definition 2 after t steps is p*(min(t,nu)*0.05 - max(t-nu,0)*0.10), which is
nonnegative for t <= nu + 0.5*nu. A retirement at step index r (0-based) has t = r + 1."""
import json, sys
import numpy as np
sys.path.insert(0, ".")
from crr_sim import make_rule_base
lo, hi, _, _ = make_rule_base(20, 1020)
p = float(np.prod(hi[0] - lo[0]))
PI0, PI1, TAU = 0.85, 0.70, 0.80
names = {"modeA": "Mode A", "modeB": "Mode B-F", "modeM": "Mixture, primary", "modeMs": "Mixture, sensitivity"}
print(f"p = {p:.4f}")
print("| Change | Method | Retired (of 500) | False on average (Definition 2) | False under Definition 1 |")
print("| --- | --- | --- | --- | --- |")
for nu in (0, 10000):
    d = json.load(open(f"results_mixture/ALT_m20_nu{nu}.json"))
    k = nu * (PI0 - TAU) / (TAU - PI1)
    for key in ("modeA", "modeB", "modeM", "modeMs"):
        r = np.array(d["methods"][key]["ret_t_drop"]); r = r[r >= 0]; t = r + 1
        gamma = p * (np.minimum(t, nu) * (PI0 - TAU) - np.maximum(t - nu, 0) * (TAU - PI1))
        f2 = int((gamma >= 0).sum()); f1 = int((t <= nu).sum())
        print(f"| ν = {nu:,} | {names[key]} | {len(r)} | {f2} | {f1} |")
    if nu:
        print(f"\nnu = {nu}: window k = {k:.0f} steps, p*k = {p*k:.1f} firings, (1-0.05)*p*k = {0.95*p*k:.1f}")
