"""Analysis pipeline.

Two entry points:

  python src/analysis.py study <trials.csv> [--participants p.csv] [--out DIR]
      The pre-registered analysis of the planned 3-condition study
      (docs/protocol.md, section 8). Today it can only be run on SYNTHETIC data
      from src/simulate.py or on PROTOTYPE exports from task/; there are no
      real study data.

  python src/analysis.py real [--out results/real]
      Analysis of the REAL PEERS dataset (OpenNeuro ds004395, CC0; fetched by
      src/fetch_peers.py): practice effects, test-retest reliability,
      individual differences, immediate vs end-of-session delayed recall,
      and the variance components that feed src/simulate.py. PEERS has no AI
      condition and nothing here says anything about AI.
"""
from __future__ import annotations

import argparse
import json
import sys
import warnings
from pathlib import Path

import numpy as np
import pandas as pd
import statsmodels.formula.api as smf
from scipy import stats

sys.path.insert(0, str(Path(__file__).resolve().parent))
from schema import CONDITIONS, TRIAL_COLUMNS  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
REAL_LABEL = "REAL DATA: PEERS (OpenNeuro ds004395, CC0) - collected by others, no AI condition"


# --------------------------------------------------------------------------
# helpers
# --------------------------------------------------------------------------
def _fit(formula, data, groups, re_formula=None):
    """Fit a MixedLM by REML, trying a second optimiser if the first fails."""
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        model = smf.mixedlm(formula, data, groups=data[groups], re_formula=re_formula)
        for method in ("lbfgs", "powell"):
            try:
                res = model.fit(reml=True, method=method)
                if np.isfinite(res.llf):
                    return res
            except Exception:  # noqa: BLE001
                continue
    raise RuntimeError(f"MixedLM failed: {formula}")


def _contrast(res, weights: dict):
    """Estimate, SE, 95% CI and p for a linear combination of fixed effects."""
    names = list(res.fe_params.index)
    L = np.zeros(len(names))
    for k, w in weights.items():
        L[names.index(k)] = w
    cov = res.cov_params().loc[names, names].to_numpy()
    est = float(L @ res.fe_params.to_numpy())
    se = float(np.sqrt(L @ cov @ L))
    z = est / se
    p = float(2 * stats.norm.sf(abs(z)))
    return dict(estimate=est, se=se, ci_low=est - 1.96 * se, ci_high=est + 1.96 * se, p=p)


def holm(pvals):
    """Holm-Bonferroni adjusted p-values (same order as input)."""
    p = np.asarray(pvals, float)
    order = np.argsort(p)
    adj = np.empty_like(p)
    running = 0.0
    for rank, i in enumerate(order):
        running = max(running, (len(p) - rank) * p[i])
        adj[i] = min(1.0, running)
    return adj


def pearson_ci(x, y):
    r, p = stats.pearsonr(x, y)
    z, se = np.arctanh(r), 1 / np.sqrt(len(x) - 3)
    return dict(r=float(r), ci_low=float(np.tanh(z - 1.96 * se)),
                ci_high=float(np.tanh(z + 1.96 * se)), p=float(p), n=int(len(x)))


# --------------------------------------------------------------------------
# planned study
# --------------------------------------------------------------------------
def load_trials(path) -> pd.DataFrame:
    df = pd.read_csv(path)
    missing = [c for c in TRIAL_COLUMNS if c not in df.columns]
    if missing:
        raise ValueError(f"{path}: missing columns {missing}")
    bad = set(df.condition) - set(CONDITIONS)
    if bad:
        raise ValueError(f"unknown condition(s) {bad}")
    return df


def score_sessions(trials: pd.DataFrame) -> pd.DataFrame:
    """Trial rows -> one row per participant x week with every outcome."""
    keys = ["participant_id", "condition", "week"]
    t = trials.copy()
    out = t[keys + ["effort"]].groupby(keys, as_index=False).first()

    def prop(task, name):
        x = t[t.task == task].groupby(keys)[["n_correct", "n_presented"]].sum()
        return (x.n_correct / x.n_presented).rename(name)

    def span(task, name):
        x = t[(t.task == task) & (t.n_correct == 1)]
        return x.groupby(keys).set_size.max().rename(name)

    parts = [prop("word_immediate", "word_immediate"),
             prop("word_delayed", "word_delayed"),
             prop("quiz", "quiz"),
             span("digit_fwd", "digit_fwd"),
             span("digit_bwd", "digit_bwd"),
             t[t.task == "attention_check"].groupby(keys).n_correct.min().rename("attention_ok"),
             t[(t.assistant_available == 1) & (t.task == "word_immediate")]
             .groupby(keys).assistant_used.mean().rename("offload")]
    for s in parts:
        out = out.merge(s.reset_index(), on=keys, how="left")
    return out.sort_values(keys).reset_index(drop=True)


def apply_exclusions(scores: pd.DataFrame):
    """Pre-registered exclusions (protocol section 6). Returns (kept, log)."""
    log = {}
    fails = scores.assign(f=scores.attention_ok.fillna(1) == 0).groupby("participant_id").f.sum()
    bad = set(fails[fails >= 2].index)
    log["excluded_attention"] = len(bad)
    no_base = set(scores.participant_id) - set(scores[scores.week == 1].participant_id)
    log["excluded_no_baseline"] = len(no_base - bad)
    kept = scores[~scores.participant_id.isin(bad | no_base)].copy()
    # a session with a failed attention check is dropped, not the person
    log["sessions_dropped_attention"] = int((kept.attention_ok == 0).sum())
    kept = kept[kept.attention_ok.fillna(1) != 0]
    log["n_participants"] = int(kept.participant_id.nunique())
    log["n_sessions"] = int(len(kept))
    return kept, log


def prepare(scores: pd.DataFrame, participants: pd.DataFrame | None = None) -> pd.DataFrame:
    d = scores.copy()
    base = d[d.week == 1].set_index("participant_id").digit_fwd
    d["baseline_span"] = d.participant_id.map(base)
    d["baseline_span_z"] = (d.baseline_span - base.mean()) / base.std(ddof=1)
    if participants is not None and "prior_ai_use" in participants:
        pa = participants.set_index("participant_id").prior_ai_use
        d["prior_ai_z"] = (d.participant_id.map(pa) - pa.mean()) / pa.std(ddof=1)
    else:
        d["prior_ai_z"] = 0.0
    d["week_c"] = d.week - 1
    d["condition"] = pd.Categorical(d.condition, categories=list(CONDITIONS))
    return d


PRIMARY = ("word_delayed ~ C(condition, Treatment('no_ai')) * week_c"
           " + baseline_span_z + prior_ai_z")
SECONDARY = ("word_delayed ~ C(condition, Treatment('no_ai')) * C(week)"
             " + baseline_span_z + prior_ai_z")
C = "C(condition, Treatment('no_ai'))"


def primary_test(d: pd.DataFrame) -> dict:
    """Primary model and contrast: does the weekly change in unaided 24-h
    delayed recall differ between ai_always and no_ai? (condition x time)."""
    d = d.dropna(subset=["word_delayed", "baseline_span_z"])
    if d.prior_ai_z.nunique() <= 1:
        f = PRIMARY.replace(" + prior_ai_z", "")
    else:
        f = PRIMARY
    res = _fit(f, d, "participant_id")
    inter = f"{C}[T.ai_always]:week_c"
    c = _contrast(res, {inter: 1.0})
    sd = float(np.sqrt(res.cov_re.iloc[0, 0] + res.scale))
    wk4 = _contrast(res, {f"{C}[T.ai_always]": 1.0, inter: 3.0})
    out = dict(
        model=f, n_participants=int(d.participant_id.nunique()), n_obs=int(len(d)),
        slope_diff_per_week=c,
        week4_diff=wk4,
        sd_reference=sd,
        d_week4=wk4["estimate"] / sd,
        d_week4_ci=[wk4["ci_low"] / sd, wk4["ci_high"] / sd],
        var_participant=float(res.cov_re.iloc[0, 0]), var_residual=float(res.scale),
    )
    return out


def secondary_tests(d: pd.DataFrame) -> pd.DataFrame:
    """Week-4 contrasts (washout) and offloading moderation, Holm-corrected."""
    d = d.dropna(subset=["word_delayed", "baseline_span_z"])
    f = SECONDARY if d.prior_ai_z.nunique() > 1 else SECONDARY.replace(" + prior_ai_z", "")
    res = _fit(f, d, "participant_id")
    sd = float(np.sqrt(res.cov_re.iloc[0, 0] + res.scale))
    w4 = "C(week)[T.4]"
    rows = []
    s1 = _contrast(res, {f"{C}[T.ai_withdrawn]": 1, f"{C}[T.ai_withdrawn]:{w4}": 1})
    rows.append(dict(test="S1 week 4: ai_withdrawn - no_ai", **s1))
    s2 = _contrast(res, {f"{C}[T.ai_withdrawn]": 1, f"{C}[T.ai_withdrawn]:{w4}": 1,
                         f"{C}[T.ai_always]": -1, f"{C}[T.ai_always]:{w4}": -1})
    rows.append(dict(test="S2 week 4: ai_withdrawn - ai_always", **s2))
    # S3: within the AI conditions, weeks where AI was available, is the
    # decline steeper for people who offload more?
    ai = d[d.condition.isin(["ai_always", "ai_withdrawn"])].copy()
    off = ai[ai.week <= 3].groupby("participant_id").offload.mean()
    ai["offload_z"] = ai.participant_id.map((off - off.mean()) / off.std(ddof=1))
    ai = ai.dropna(subset=["offload_z"])
    ai = ai[ai.week <= 3]
    if len(ai) and ai.offload_z.std() > 0:
        r3 = _fit("word_delayed ~ week_c * offload_z + baseline_span_z", ai, "participant_id")
        s3 = _contrast(r3, {"week_c:offload_z": 1.0})
    else:
        s3 = dict(estimate=np.nan, se=np.nan, ci_low=np.nan, ci_high=np.nan, p=np.nan)
    rows.append(dict(test="S3 offloading x week (AI arms, weeks 1-3)", **s3))
    out = pd.DataFrame(rows)
    out["d"] = out.estimate / sd
    out.loc[out.test.str.startswith("S3"), "d"] = np.nan
    out["p_holm"] = holm(out.p.fillna(1.0))
    return out


def plot_study(d: pd.DataFrame, path: Path, label: str):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    fig, ax = plt.subplots(figsize=(6, 4))
    for cond, mk in zip(CONDITIONS, "osD"):
        g = d[d.condition == cond].groupby("week").word_delayed
        m, se = g.mean(), g.sem()
        ax.errorbar(m.index + (CONDITIONS.index(cond) - 1) * 0.06, m, yerr=1.96 * se,
                    marker=mk, capsize=3, label=cond)
    ax.set_xlabel("week")
    ax.set_ylabel("24-h delayed free recall (proportion)")
    ax.set_xticks([1, 2, 3, 4])
    ax.legend(frameon=False)
    ax.set_title(label, fontsize=10, color="crimson", weight="bold")
    if label.startswith(("SYNTHETIC", "PROTOTYPE")):
        ax.text(0.5, 0.5, label.split()[0], transform=ax.transAxes, fontsize=48,
                color="crimson", alpha=0.12, ha="center", va="center", rotation=20)
    fig.tight_layout()
    fig.savefig(path, dpi=150)
    plt.close(fig)


def run_study(trials_path, participants_path=None, out=None) -> dict:
    trials = load_trials(trials_path)
    label = str(trials.data_label.iloc[0])
    part = pd.read_csv(participants_path) if participants_path else None
    scores, log = apply_exclusions(score_sessions(trials))
    d = prepare(scores, part)
    prim = primary_test(d)
    sec = secondary_tests(d)
    out = Path(out or ROOT / "results" / "study")
    out.mkdir(parents=True, exist_ok=True)
    tag = "SYNTHETIC_" if label.startswith("SYNTHETIC") else ""
    d.to_csv(out / f"{tag}session_scores.csv", index=False)
    sec.to_csv(out / f"{tag}secondary_tests.csv", index=False)
    (out / f"{tag}primary_test.json").write_text(
        json.dumps({"data_label": label, "exclusions": log, **prim}, indent=2))
    plot_study(d, out / f"{tag}delayed_recall_by_condition.png", label)
    return dict(label=label, exclusions=log, primary=prim, secondary=sec)


# --------------------------------------------------------------------------
# real data: PEERS
# --------------------------------------------------------------------------
def load_peers(young_only=True):
    p = ROOT / "data" / "real"
    if not (p / "peers_sessions.csv").exists():
        raise FileNotFoundError("run `python src/fetch_peers.py` first")
    s = pd.read_csv(p / "peers_sessions.csv")
    lists = pd.read_csv(p / "peers_lists.csv")
    if young_only:  # closest to a student sample; documented in the README
        keep = s[(s.age >= 18) & (s.age <= 30)].subject.unique()
        s, lists = s[s.subject.isin(keep)], lists[lists.subject.isin(keep)]
    return s.reset_index(drop=True), lists.reset_index(drop=True)


def icc_from(res):
    v_u = float(res.cov_re.iloc[0, 0])
    return v_u / (v_u + float(res.scale))


def run_real(out=None) -> dict:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    out = Path(out or ROOT / "results" / "real")
    out.mkdir(parents=True, exist_ok=True)
    s, lists = load_peers()
    r = {"data_label": REAL_LABEL,
         "n_subjects": int(s.subject.nunique()), "n_sessions": int(len(s)),
         "age_range": [float(s.age.min()), float(s.age.max())],
         "median_days_between_sessions": float(
             s.sort_values(["subject", "session"]).groupby("subject")
             .days_since_first.diff().median())}

    # 1. practice effects across sessions 1-6 (session 0 = first session)
    s["session_c"] = s.session - s.session.min()
    prac = _fit("p_immediate ~ session_c", s, "subject", re_formula="~session_c")
    r["practice_immediate_per_session"] = _contrast(prac, {"session_c": 1})
    ffr = s.dropna(subset=["p_delayed_ffr"])
    prac_d = _fit("p_delayed_ffr ~ session_c", ffr, "subject")
    r["practice_delayed_per_session"] = _contrast(prac_d, {"session_c": 1})
    r["mean_by_session"] = (s.groupby("session")
                            .agg(n=("subject", "size"), immediate=("p_immediate", "mean"),
                                 delayed_ffr=("p_delayed_ffr", "mean"),
                                 median_day=("days_since_first", "median"))
                            .round(4).reset_index().to_dict("records"))

    # 2. immediate vs end-of-session delayed recall (within session, minutes)
    long = pd.concat([
        ffr.assign(phase="immediate", p=ffr.p_immediate),
        ffr.assign(phase="delayed_ffr", p=ffr.p_delayed_ffr)])
    long["delayed"] = (long.phase == "delayed_ffr").astype(int)
    ret = _fit("p ~ delayed * session_c", long, "subject")
    r["delayed_minus_immediate"] = _contrast(ret, {"delayed": 1})
    r["retention_ratio_mean"] = float((ffr.p_delayed_ffr / ffr.p_immediate).mean())

    # 3. individual differences + variance components
    for name, data, col in (("immediate", s, "p_immediate"), ("delayed_ffr", ffr, "p_delayed_ffr")):
        m = _fit(f"{col} ~ session_c", data, "subject")
        mean_p = float(data[col].mean())
        n_words = float(data.n_studied.mean())
        binom_var = mean_p * (1 - mean_p) / n_words
        r[f"variance_{name}"] = dict(
            var_person=float(m.cov_re.iloc[0, 0]), var_session=float(m.scale),
            var_session_minus_binomial=float(max(m.scale - binom_var, 1e-6)),
            icc_single_session=icc_from(m), mean=mean_p,
            sd_of_person_means=float(data.groupby("subject")[col].mean().std()))

    # 4. test-retest reliability
    w = s.pivot(index="subject", columns="session", values="p_immediate")
    r["retest_immediate_ses1_ses2"] = pearson_ci(*w[[1, 2]].dropna().T.values)
    r["retest_immediate_ses0_ses1"] = pearson_ci(*w[[0, 1]].dropna().T.values)
    odd = w[[1, 3, 5]].mean(axis=1)
    even = w[[2, 4, 6]].mean(axis=1)
    ok = odd.notna() & even.notna() & w[[1, 2, 3, 4, 5, 6]].notna().all(axis=1)
    oe = pearson_ci(odd[ok], even[ok])
    oe["spearman_brown"] = 2 * oe["r"] / (1 + oe["r"])
    r["odd_even_sessions_1to6"] = oe
    wf = ffr.pivot_table(index="subject", columns="session", values="p_delayed_ffr")
    pairs = [(a, b) for a in wf.columns for b in wf.columns if a < b]
    rs = [pearson_ci(*wf[[a, b]].dropna().T.values)["r"] for a, b in pairs
          if wf[[a, b]].dropna().shape[0] >= 20]
    r["retest_delayed_mean_pairwise_r"] = float(np.mean(rs)) if rs else None

    # list-level SD inside a session (needed to scale noise to our design)
    lm = _fit("p_recall ~ 1", lists.assign(key=lists.subject + "_" + lists.session.astype(str)), "key")
    r["list_level_residual_sd"] = float(np.sqrt(lm.scale))
    pl = lists.p_recall.mean()
    binom_list = pl * (1 - pl) / lists.n_studied.mean()
    r["list_level_extra_sd"] = float(np.sqrt(max(lm.scale - binom_list, 0.0)))

    # parameters for the simulator (copied into SimParams defaults)
    vi, vd = r["variance_immediate"], r["variance_delayed_ffr"]
    pm = s.groupby("subject")[["p_immediate", "p_delayed_ffr"]].mean().dropna()
    sim = dict(
        imm_mean=round(float(s[s.session == 0].p_immediate.mean()), 4),
        imm_sd_person=round(np.sqrt(vi["var_person"]), 4),
        imm_sd_session=round(np.sqrt(vi["var_session_minus_binomial"]), 4),
        imm_practice=round(r["practice_immediate_per_session"]["estimate"], 4),
        del_mean=round(float(ffr[ffr.session == 0].p_delayed_ffr.mean()), 4),
        del_sd_person=round(np.sqrt(vd["var_person"]), 4),
        del_sd_session=round(np.sqrt(vd["var_session_minus_binomial"]), 4),
        del_practice=round(r["practice_delayed_per_session"]["estimate"], 4),
        rho_person=round(float(pm.corr().iloc[0, 1]), 4),
        list_sd_extra=round(r["list_level_extra_sd"], 4),
    )
    r["sim_params"] = sim
    (out / "sim_params.json").write_text(json.dumps(sim, indent=2))
    (out / "peers_results.json").write_text(json.dumps(r, indent=2, default=float))

    # figures
    fig, axes = plt.subplots(1, 3, figsize=(11, 3.4))
    g = s.groupby("session")
    axes[0].errorbar(g.p_immediate.mean().index, g.p_immediate.mean(), 1.96 * g.p_immediate.sem(),
                     marker="o", capsize=3, label="immediate (each list)")
    gf = ffr.groupby("session").p_delayed_ffr
    axes[0].errorbar(gf.mean().index, gf.mean(), 1.96 * gf.sem(), marker="s", capsize=3,
                     label="end-of-session final free recall")
    axes[0].set(xlabel="session", ylabel="proportion recalled", title="Practice across sessions")
    axes[0].legend(frameon=False, fontsize=7)
    axes[1].hist(s.groupby("subject").p_immediate.mean(), bins=25, color="grey")
    axes[1].set(xlabel="person mean, immediate recall", ylabel="people",
                title="Individual differences")
    axes[2].scatter(w[1], w[2], s=8, alpha=0.6)
    axes[2].set(xlabel="session 1", ylabel="session 2",
                title=f"Test-retest r = {r['retest_immediate_ses1_ses2']['r']:.2f}")
    fig.suptitle(REAL_LABEL, fontsize=8, color="darkgreen")
    fig.tight_layout()
    fig.savefig(out / "peers_overview.png", dpi=150)
    plt.close(fig)
    return r


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    a1 = sub.add_parser("study")
    a1.add_argument("trials")
    a1.add_argument("--participants")
    a1.add_argument("--out")
    a2 = sub.add_parser("real")
    a2.add_argument("--out")
    a = ap.parse_args(argv)
    if a.cmd == "real":
        r = run_real(a.out)
        print(json.dumps({k: r[k] for k in ("n_subjects", "n_sessions", "sim_params",
                                            "retest_immediate_ses1_ses2",
                                            "odd_even_sessions_1to6")}, indent=2))
    else:
        r = run_study(a.trials, a.participants, a.out)
        print(r["label"])
        print(json.dumps(r["exclusions"]))
        p = r["primary"]
        sd = p["slope_diff_per_week"]
        print(f"PRIMARY ai_always - no_ai, change in delayed recall per week: "
              f"{sd['estimate']:+.4f} [{sd['ci_low']:+.4f}, {sd['ci_high']:+.4f}], p = {sd['p']:.4f}; "
              f"week-4 d = {p['d_week4']:+.2f} [{p['d_week4_ci'][0]:+.2f}, {p['d_week4_ci'][1]:+.2f}]")
        print(r["secondary"].round(4).to_string(index=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
