# Power analysis (SYNTHETIC – for pipeline testing only)

Simulation-based power for the **primary test** in `docs/protocol.md` §8: the
`condition[ai_always] × week` coefficient in

```
word_delayed ~ condition * week_c + baseline_span_z + prior_ai_z + (1 | participant)
```

two-sided α = .05, counted as a hit only if significant **and** negative
(the planted direction). Approach as in Kumle, Võ & Draschkow (2021): simulate
many datasets from a model with a known effect, fit the planned model to
each, and count rejections.

Code: `src/power.py` (grid) using `src/simulate.py` (generator) and
`src/analysis.py` (the same model code used for the real analysis).
Output: `results/power/SYNTHETIC_power_grid.csv`,
`results/power/SYNTHETIC_power_curves.png`.

## Assumptions (all of them are assumptions)

| Quantity | Value | Source |
|---|---|---|
| Delayed recall, session-1 mean | 0.2075 | PEERS (real), end-of-session final free recall, session 0, ages 18–30 |
| Between-person SD of delayed recall | 0.072 | PEERS, random-intercept variance |
| Session-to-session SD (net of binomial noise) | 0.042 | PEERS, residual variance minus p(1−p)/n |
| Extra list-to-list SD (per list) | 0.080 | PEERS immediate recall, list level, net of binomial noise; assumed to apply to delayed recall too |
| Practice effect, delayed recall | +0.0094 per session | PEERS (sessions ~3.7 days apart; assumed the same per week) |
| Immediate recall mean / person SD / session SD / practice | 0.556 / 0.112 / 0.066 / +0.0126 | PEERS |
| Correlation of person effects, immediate vs delayed | 0.79 | PEERS person means |
| Forward span mean, SD, reliability, practice | 7.41, 0.94, 0.67, +0.15/session | Woods et al. (2011) Exp. 1, mean-span metric |
| Words in the delayed test | 30 (2 lists × 15) | design choice |
| **Delay** | PEERS delay is minutes; the study's is 24 h | **assumption**: variance structure carries over to 24 h |
| **Effect shape** | gap grows linearly from 0 (week 1) to d (week 4) in `ai_always` | **assumption** |
| **Effect size** | d = 0.2, 0.3, 0.5 at week 4, standardised by the SD of one observed weekly score (≈ 0.12 proportion units, so d = 0.3 ≈ 3.6 percentage points ≈ 1.1 words of 30) | **assumption**: no prior estimate for this design exists |
| **Attrition** | 10, 20, 30 %; dropouts leave after week 1, 2 or 3 (equally likely), missing at random, same in all arms | **assumption** |
| Covariates | baseline span and prior AI use, unrelated to the outcome in the simulation | conservative |
| Excluded from the fast path | attention-check exclusions (~2 % of sessions in the full simulator) | simplification |

`N per group` is the number **enrolled** per arm; attrition removes later
weeks from some of them.

## Results

Power = share of 1,000 simulated studies per cell in which the primary test was significant in the planted direction. Monte Carlo SE ≤ 0.016 in every cell; no model failed to converge.

| true week-4 d | attrition | N = 50/arm | N = 100/arm | N = 150/arm | N = 200/arm | N = 300/arm |
|---|---|---|---|---|---|---|
| 0.2 | 10% | 0.14 | 0.23 | 0.32 | 0.41 | 0.60 |
| 0.2 | 20% | 0.13 | 0.22 | 0.31 | 0.43 | 0.55 |
| 0.2 | 30% | 0.13 | 0.20 | 0.27 | 0.37 | 0.49 |
| 0.3 | 10% | 0.27 | 0.46 | 0.61 | 0.76 | 0.90 |
| 0.3 | 20% | 0.24 | 0.43 | 0.61 | 0.73 | 0.85 |
| 0.3 | 30% | 0.24 | 0.40 | 0.53 | 0.70 | 0.84 |
| 0.5 | 10% | 0.57 | 0.89 | 0.97 | 0.99 | 1.00 |
| 0.5 | 20% | 0.56 | 0.84 | 0.95 | 0.99 | 1.00 |
| 0.5 | 30% | 0.55 | 0.81 | 0.94 | 0.99 | 1.00 |

![SYNTHETIC power curves](../results/power/SYNTHETIC_power_curves.png)

## Reading the results

* **d = 0.5:** 80% power needs about **100 enrolled per arm** (power 0.81–0.89
  across 10–30% attrition), and about 150 per arm gives at least 0.94.
* **d = 0.3:** 80% power needs about **250–300 per arm** (0.84–0.90 at 300;
  0.70–0.76 at 200).
* **d = 0.2:** under 0.60 even at 300 per arm. This design cannot detect an effect
  this small at a feasible size.
* Attrition between 10% and 30% costs only a few points of power, because dropouts still contribute
  their earlier weeks to the mixed model. That only holds if dropout is missing at random.

**Proposed target (for discussion):** 120 enrolled per arm (360 total), which
gives roughly 0.9 power for d = 0.5 and about 0.5 for d = 0.3 (both
interpolated between grid points 100 and 150). Smaller effects
would need a multi-site version or a within-subject design. This is a
planning choice that depends on the effect size one considers meaningful. It is
not an estimate of the true effect, which is unknown.

## Not covered by this analysis

* Power for S1–S3 (secondary, Holm-corrected) is lower than for the primary
  test; the recommended N is chosen for the primary test only.
* Non-linear effect shapes (e.g. an early drop that then stays flat) would
  change power for a linear-trend test; the week-4 contrast is reported as
  a secondary estimate for that reason.
* Differential attrition is supported by the simulator
  (`attrition_by_condition`) but not included in the grid.
