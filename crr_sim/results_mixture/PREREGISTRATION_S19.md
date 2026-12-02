## S19. Change-time mixture without a horizon (Section 6.2)

**Design, fixed before the runs.** This section was written, and the design below fixed, before any run of the mixture was made; the results are reported in full whatever they show.

*Statistic.* For rule j in epoch e, let k count the rule's firings since the epoch began (k resets to 0 at every restart and at the start of every epoch). For each bet λ in the grid Λ, Rₖ(λ) = fₖ(λ)·(Rₖ₋₁(λ) + wₖ), with R₀ = 0 and fₖ(λ) = 1 + λ(τⱼ − Zₖ), so that Rₖ(λ) = Σₛ≤ₖ wₛ ∏ᵢ₌ₛ…ₖ fᵢ(λ) mixes one bet started at each firing s. The rule is retired when the grid average |Λ|⁻¹ Σλ Rₖ(λ) reaches 1/αⱼ,ₑ. There is no horizon. The update costs O(|Λ|) per label, as for Mode B.

*Weights.* Primary: wₛ = 1/(s(s + 1)), which sums to 1. Sensitivity: wₛ = c/(s ln²(s + 1)) with c = 1/3.3878, where 3.3878 bounds Σₛ 1/(s ln²(s + 1)) from above (exact sum to s = 10⁷ plus the tail bound 1/ln 10⁷), so the weights sum to at most 1.

*Everything else as for Mode A and Mode B-F:* the grid λ(1 − τ) ∈ {0.05, 0.10, 0.20, 0.40} with equal weights, budgets αⱼ,ₑ = (α/m)·6/(π²e²), conservative restarts, floors unchanged, α = 0.05.

*Scenarios, with the seeds of the published runs:* null cells N0, N2 and N4 at m = 5 and m = 20 (Table 7; 2,000 runs); the single-rule scenario with the change at ν = 0 and ν = 10,000 (Table 8; 500 runs); the three-rule scenario at ν = 0 and ν = 10,000 (Table 9; 500 runs); the heterogeneous cell HET1 (Table 10; 20 rule bases × 100 runs); and the census coverage task after the temporal shift (Table 14; 100 D2a runs, 20 D2b orders). Mode A and Mode B-F are rerun beside the mixture on the same random numbers; with the same seeds they must reproduce their published entries exactly.

*Evidence cost.* To retire a rule whose precision falls below its floor after s − 1 healthy firings of the epoch, the mixture pays ln(1/wₛ) on top of the threshold term ln(1/αⱼ,ₑ): about 2 ln s for the primary weights and ln 3.39 + ln s + 2 ln ln(s + 1) for the sensitivity weights. Mode B-F pays ln nⱼ,ₑ (9.9 for n = 20,000; 11.5 for n = 100,000) and Mode A pays the healthy history instead. The primary mixture is therefore cheaper than Mode B-F when s < √n (about 141 firings at n = 20,000) and dearer after longer healthy periods; at s = 2,350 it pays 15.5 nats and the sensitivity version 13.1.

*Predictions, recorded before the runs.*

1. Null cells: family-wise false-retirement rates at or below α for both weightings, at or below those of Mode A.
2. Failure from the start (ν = 0; cost ln 2 or less): faster than Mode B-F and close to Mode A.
3. Late change in the single-rule scenario (ν = 10,000; rule 0 fires about 2,350 times before the change): slower than Mode B-F by roughly 5.6 nats of evidence (primary) or 3.2 (sensitivity), but retiring the rule in far more runs than Mode A, because it does not carry the healthy history.
4. Three-rule scenario: the same ordering as in predictions 2 and 3.
5. HET1: rates at or below α with restarts active; no prediction on their order relative to Mode A.
6. Census coverage, temporal shift: each failing rule fires about 1,000 to 1,800 times before the switch, so the primary mixture pays about 14 to 15 nats against 11.5 for Mode B-F (n = 100,000) and is expected to be slower than Mode B-F and faster than Mode A.

*Property of the no-horizon form.* Because the mixture never stops monitoring and keeps a lifetime bound, no finite bound on detection delay can hold uniformly over change times: after a long healthy period every such procedure must pay more evidence for the unknown change time. The mixture therefore belongs with Mode A in the family whose monitoring never expires, but it pays only for the change-time index (about 2 ln s) rather than for the healthy history; Mode B-F pays a fixed ln n but stops monitoring at the horizon.
