"""Simulation-based power for the primary mixed model (SYNTHETIC data only).

For each cell of the grid (true week-4 effect d x attrition x N per group) we
simulate `--nsim` studies with src/simulate.py, fit the pre-registered
primary model (src/analysis.py: PRIMARY), and count how often the
condition x week interaction for ai_always vs no_ai is significant (two-sided
alpha = .05) in the planted (negative) direction.

Every number this script uses comes from SimParams: word-recall variance
components and practice from the REAL PEERS data (results/real/
sim_params.json), digit span from Woods et al. (2011). They are ASSUMPTIONS
about the planned study: see docs/power_analysis.md.

Speed: the fast path uses session-level simulated counts (identical in
distribution to summing the trial rows, which tests/ check) and skips the
attention-check exclusions.

Usage: python src/power.py [--nsim 500] [--workers 8]
"""
from __future__ import annotations

import argparse
import itertools
import json
import os
import sys
from multiprocessing import Pool
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import analysis  # noqa: E402
from schema import SYNTHETIC_LABEL  # noqa: E402
from simulate import load_params, simulate_sessions  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
D_GRID = (0.2, 0.3, 0.5)
ATTRITION_GRID = (0.10, 0.20, 0.30)
N_GRID = (50, 100, 150, 200, 300)


def one_study(args):
    d, attrition, n, seed = args
    p = load_params(effect_d=d, attrition=attrition)
    people, s, rng = simulate_sessions(n, p, seed)
    # observed week-1 forward span as the baseline covariate
    base = people.set_index("participant_id").theta_fwd + rng.normal(
        0, p.fwd_sd * np.sqrt(1 - p.fwd_reliability), len(people))
    s = s.assign(digit_fwd=np.round(s.participant_id.map(base)))
    s["prior_ai_use"] = s.participant_id.map(people.set_index("participant_id").prior_ai_use)
    part = people[["participant_id", "prior_ai_use"]]
    dd = analysis.prepare(s[["participant_id", "condition", "week", "word_delayed",
                             "digit_fwd"]], part)
    try:
        c = analysis.primary_test(dd)["slope_diff_per_week"]
    except Exception:  # noqa: BLE001  (counted as a non-rejection)
        return d, attrition, n, seed, np.nan, np.nan
    return d, attrition, n, seed, c["estimate"], c["p"]


def run(nsim=500, workers=None, seed0=20261214, grid=None):
    grid = grid or list(itertools.product(D_GRID, ATTRITION_GRID, N_GRID))
    jobs = [(d, a, n, seed0 + i * 100003 + k)
            for i, (d, a, n) in enumerate(grid) for k in range(nsim)]
    with Pool(workers or os.cpu_count()) as pool:
        res = pool.map(one_study, jobs, chunksize=8)
    df = pd.DataFrame(res, columns=["d", "attrition", "n_per_group", "seed", "estimate", "p"])
    df["hit"] = (df.p < 0.05) & (df.estimate < 0)
    out = (df.groupby(["d", "attrition", "n_per_group"])
           .agg(power=("hit", "mean"), nsim=("hit", "size"),
                failed_fits=("p", lambda x: int(x.isna().sum())))
           .reset_index())
    out["mc_se"] = np.sqrt(out.power * (1 - out.power) / out.nsim)
    return out


def plot(out, path):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    fig, axes = plt.subplots(1, 3, figsize=(10, 3.2), sharey=True)
    for ax, d in zip(axes, D_GRID):
        for a, ls in zip(ATTRITION_GRID, ("-", "--", ":")):
            g = out[(out.d == d) & (out.attrition == a)]
            ax.plot(g.n_per_group, g.power, ls, marker="o", label=f"attrition {a:.0%}")
        ax.axhline(0.8, color="grey", lw=0.8)
        ax.set(title=f"true week-4 d = {d}", xlabel="N per group (enrolled)")
    axes[0].set_ylabel("power (primary interaction test)")
    axes[0].legend(frameon=False, fontsize=7)
    fig.suptitle(SYNTHETIC_LABEL + " — power under stated assumptions",
                 fontsize=8, color="crimson")
    fig.tight_layout()
    fig.savefig(path, dpi=150)
    plt.close(fig)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--nsim", type=int, default=500)
    ap.add_argument("--workers", type=int, default=None)
    a = ap.parse_args(argv)
    out = run(a.nsim, a.workers)
    dest = ROOT / "results" / "power"
    dest.mkdir(parents=True, exist_ok=True)
    out.to_csv(dest / "SYNTHETIC_power_grid.csv", index=False)
    (dest / "SYNTHETIC_power_assumptions.json").write_text(json.dumps(
        {"label": SYNTHETIC_LABEL, "nsim_per_cell": a.nsim,
         "params": {k: v for k, v in vars(load_params()).items()
                    if not k.startswith("attrition")}}, indent=2))
    plot(out, dest / "SYNTHETIC_power_curves.png")
    print(out.pivot_table(index=["d", "attrition"], columns="n_per_group",
                          values="power").round(2).to_string())
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
