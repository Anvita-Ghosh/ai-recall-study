"""SYNTHETIC – for pipeline testing only.

Seeded, documented simulator for the planned 3-condition x 4-week study.
It exists for two jobs that real data cannot do:

  1. the power analysis (src/power.py) needs data with a *known* true effect;
  2. the tests (tests/) check that the analysis finds no effect when none is
     planted and recovers a planted one.

Nothing produced here is a finding. Every output file name starts with
"SYNTHETIC_" and every row carries data_label = "SYNTHETIC – for pipeline
testing only". Data rows are never typed by hand: they exist only as output
of this script, so anyone can regenerate them with the same seed.

Generative model (one participant i, week t = 1..4)
---------------------------------------------------
Word-list recall, separately for immediate (imm) and 24-h delayed (del):

    p_it = mu + u_i + practice * (t - 1) + delta_c(t) * m_i + v_it,
    n_correct ~ Binomial(n_words, clip(p_it, 0.01, 0.99))

  u_i  person effect, Normal(0, sd_person); u_imm and u_del correlate rho.
  v_it session-to-session noise, Normal(0, sd_session).
  delta_c(t) planted condition effect on the delayed outcome (zero for
       no_ai). ai_always: -effect * (t - 1) / 3, so the gap grows linearly to
       `effect` at week 4. ai_withdrawn: same for weeks 1-3; in week 4 (no
       AI) the gap is (2/3) * effect * (1 - washout_recovery).
  m_i  offloading moderation, (1 - gamma) + gamma * o_i / 0.5 where o_i is
       the person's offloading propensity ~ Beta(2, 2). gamma = 0 means no
       moderation (default).
  effect = d * SD_obs, SD_obs = sqrt(sd_person^2 + sd_session^2 +
       mu (1 - mu) / n_words_delayed): d is the week-4 standardised mean
       difference on the observed weekly score.

Digit span (forward / backward), per session, adaptive procedure: two
trials per length; P(correct at length k) = logistic((s_it + 0.5 - k) /
slope), s_it = theta_i + practice_span * (t - 1) + e_it, stop after two
failures at one length; score = longest length passed.

Parameter sources
-----------------
* Word recall means, person SD, session SD, practice per session, rho:
  estimated from the REAL PEERS data (OpenNeuro ds004395, CC0) by
  `python src/analysis.py real`, which writes results/real/sim_params.json.
  The numbers below were copied from that file (see docs/power_analysis.md).
  PEERS "delayed" recall is end-of-session final free recall (minutes), so
  using it for a 24-h delay is an ASSUMPTION.
* Digit span means, SDs, reliability, practice: Woods et al. (2011),
  J Clin Exp Neuropsychol 33(1):101-111, Experiment 1, Tables 2-3 and the
  "Learning effects" section (mean span metric).
* Quiz, attention-check failure rate, effort, offloading propensity,
  attrition: ASSUMPTIONS, stated as such; they do not enter the primary test.
"""
from __future__ import annotations

import argparse
import json
from dataclasses import asdict, dataclass, field
from pathlib import Path

import numpy as np
import pandas as pd

try:  # run as script or as package module
    from schema import CONDITIONS, PARTICIPANT_COLUMNS, SYNTHETIC_LABEL, TRIAL_COLUMNS
except ImportError:  # pragma: no cover
    from src.schema import CONDITIONS, PARTICIPANT_COLUMNS, SYNTHETIC_LABEL, TRIAL_COLUMNS

ROOT = Path(__file__).resolve().parents[1]


@dataclass
class SimParams:
    # --- word recall, from PEERS (results/real/sim_params.json) -------------
    imm_mean: float = 0.5559
    imm_sd_person: float = 0.1121
    imm_sd_session: float = 0.0662
    imm_practice: float = 0.0126
    del_mean: float = 0.2075
    del_sd_person: float = 0.0719
    del_sd_session: float = 0.0415
    del_practice: float = 0.0094
    rho_person: float = 0.7896
    list_sd_extra: float = 0.0797   # list-to-list variation beyond binomial
    # --- design ---------------------------------------------------------------
    words_per_list: int = 15
    lists_per_session: int = 2
    quiz_items: int = 10
    # --- digit span, Woods et al. 2011 Exp. 1 (mean-span metric) --------------
    fwd_mean: float = 7.41
    fwd_sd: float = 0.94
    fwd_reliability: float = 0.67
    fwd_practice: float = 0.15   # 0.30 digits over two retests
    bwd_mean: float = 6.00
    bwd_sd: float = 1.32
    bwd_reliability: float = 0.84
    bwd_practice: float = 0.225  # 0.45 digits over two retests
    span_slope: float = 0.35
    # --- assumptions (not from data) -----------------------------------------
    quiz_mean: float = 0.60
    quiz_sd_person: float = 0.12
    attention_fail_rate: float = 0.02
    # --- planted effect -------------------------------------------------------
    effect_d: float = 0.0
    effect_on_immediate: float = 0.0   # fraction of the delayed effect
    washout_recovery: float = 0.5
    offload_gamma: float = 0.0
    # --- attrition ------------------------------------------------------------
    attrition: float = 0.0
    attrition_by_condition: dict = field(default_factory=dict)

    def sd_obs_delayed(self) -> float:
        n = self.words_per_list * self.lists_per_session
        m = self.del_mean
        return float(np.sqrt(self.del_sd_person ** 2 + self.del_sd_session ** 2
                             + self.list_sd_extra ** 2 / self.lists_per_session
                             + m * (1 - m) / n))


def load_params(path: Path | None = None, **overrides) -> SimParams:
    """Defaults, then results/real/sim_params.json if present, then overrides."""
    p = SimParams()
    path = path or ROOT / "results" / "real" / "sim_params.json"
    if path.exists():
        for k, v in json.loads(path.read_text()).items():
            if hasattr(p, k):
                setattr(p, k, float(v))
    for k, v in overrides.items():
        setattr(p, k, v)
    return p


def _delta(cond: np.ndarray, week: np.ndarray, effect: float, recovery: float) -> np.ndarray:
    d = np.zeros(len(cond))
    ramp = -effect * (week - 1) / 3.0
    a = cond == "ai_always"
    w = cond == "ai_withdrawn"
    d[a] = ramp[a]
    d[w & (week <= 3)] = ramp[w & (week <= 3)]
    d[w & (week == 4)] = -effect * (2 / 3) * (1 - recovery)
    return d


def simulate_people(n_per_group: int, p: SimParams, rng) -> pd.DataFrame:
    n = n_per_group * len(CONDITIONS)
    cond = np.repeat(CONDITIONS, n_per_group)
    cov = np.array([[p.imm_sd_person ** 2,
                     p.rho_person * p.imm_sd_person * p.del_sd_person],
                    [p.rho_person * p.imm_sd_person * p.del_sd_person,
                     p.del_sd_person ** 2]])
    u = rng.multivariate_normal([0, 0], cov, size=n)
    people = pd.DataFrame({
        "participant_id": [f"S{i:04d}" for i in range(1, n + 1)],
        "condition": cond,
        "u_imm": u[:, 0], "u_del": u[:, 1],
        "theta_fwd": rng.normal(p.fwd_mean, p.fwd_sd * np.sqrt(p.fwd_reliability), n),
        "theta_bwd": rng.normal(p.bwd_mean, p.bwd_sd * np.sqrt(p.bwd_reliability), n),
        "u_quiz": rng.normal(0, p.quiz_sd_person, n),
        "offload": rng.beta(2, 2, n),
        "prior_ai_use": np.clip(np.round(rng.normal(4, 1.5, n)), 1, 7).astype(int),
        "major": rng.choice(["engineering", "science", "humanities", "business"], n),
    })
    # monotone dropout: a dropout leaves after week 1, 2 or 3
    rate = np.array([p.attrition_by_condition.get(c, p.attrition) for c in cond])
    drops = rng.random(n) < rate
    people["last_week"] = np.where(drops, rng.integers(1, 4, n), 4)
    return people


def simulate_sessions(n_per_group: int, p: SimParams, seed: int):
    """Session-level latent values and observed counts (the fast path)."""
    rng = np.random.default_rng(seed)
    people = simulate_people(n_per_group, p, rng)
    s = people.loc[people.index.repeat(4)].reset_index(drop=True)
    s["week"] = np.tile([1, 2, 3, 4], len(people))
    s = s[s.week <= s.last_week].reset_index(drop=True)
    k = len(s)
    wk = s.week.to_numpy()
    cond = s.condition.to_numpy()
    effect = p.effect_d * p.sd_obs_delayed()
    m = (1 - p.offload_gamma) + p.offload_gamma * s.offload.to_numpy() / 0.5
    dl = _delta(cond, wk, effect, p.washout_recovery) * m
    n_words = p.words_per_list * p.lists_per_session

    def list_noise():  # mean of per-list difficulty deviations in a session
        return rng.normal(0, p.list_sd_extra / np.sqrt(p.lists_per_session), k)

    s["p_imm"] = np.clip(p.imm_mean + s.u_imm + p.imm_practice * (wk - 1)
                         + p.effect_on_immediate * dl
                         + rng.normal(0, p.imm_sd_session, k) + list_noise(), 0.01, 0.99)
    s["p_del"] = np.clip(p.del_mean + s.u_del + p.del_practice * (wk - 1) + dl
                         + rng.normal(0, p.del_sd_session, k) + list_noise(), 0.01, 0.99)
    s["del_correct"] = rng.binomial(n_words, s.p_del)
    s["word_delayed"] = s.del_correct / n_words
    s["ai_available"] = ((cond == "ai_always") | ((cond == "ai_withdrawn") & (wk <= 3))).astype(int)
    return people, s, rng


def _span_trials(theta: float, slope: float, start: int, rng) -> list[tuple[int, int]]:
    out, k = [], start
    while k <= 10:
        res = [int(rng.random() < 1 / (1 + np.exp(-(theta + 0.5 - k) / slope))) for _ in range(2)]
        out += [(k, r) for r in res]
        if sum(res) == 0:
            break
        k += 1
    return out


def sessions_to_trials(people: pd.DataFrame, s: pd.DataFrame, p: SimParams, rng) -> pd.DataFrame:
    """Expand session latents into trial rows in the schema.TRIAL_COLUMNS format."""
    versions = "ABCD"
    rows = []
    e_fwd = p.fwd_sd * np.sqrt(1 - p.fwd_reliability)
    e_bwd = p.bwd_sd * np.sqrt(1 - p.bwd_reliability)
    for r in s.itertuples(index=False):
        pid_num = int(r.participant_id[1:])
        ver = versions[(pid_num + r.week) % 4]   # Latin-square style rotation
        effort = int(np.clip(round(rng.normal(5, 1)), 1, 7))
        base = dict(data_label=SYNTHETIC_LABEL, participant_id=r.participant_id,
                    condition=r.condition, week=r.week, list_version=ver,
                    effort=effort)

        def add(phase, task, trial, n_presented, n_correct, set_size="",
                avail=0, used=0):
            rows.append({**base, "phase": phase, "task": task, "trial": trial,
                         "set_size": set_size, "n_presented": n_presented,
                         "n_correct": int(n_correct), "assistant_available": avail,
                         "assistant_used": used,
                         "rt_ms": int(rng.lognormal(8.0, 0.4))})

        for task, theta, e, prac, start in (
                ("digit_fwd", r.theta_fwd, e_fwd, p.fwd_practice, 3),
                ("digit_bwd", r.theta_bwd, e_bwd, p.bwd_practice, 2)):
            s_it = theta + prac * (r.week - 1) + rng.normal(0, e)
            for j, (k, c) in enumerate(_span_trials(s_it, p.span_slope, start, rng), 1):
                add("session", task, j, 1, c, set_size=k)
        avail = int(r.ai_available)
        # delayed counts: split the session total across lists (hypergeometric)
        n_list = p.words_per_list
        split = rng.multivariate_hypergeometric([n_list] * p.lists_per_session,
                                                int(r.del_correct))
        for j in range(1, p.lists_per_session + 1):
            used = int(avail and rng.random() < r.offload)
            add("session", "word_immediate", j, n_list,
                rng.binomial(n_list, r.p_imm), avail=avail, used=used)
            add("delayed24h", "word_delayed", j, n_list, split[j - 1])
        pq = np.clip(p.quiz_mean + r.u_quiz, 0.05, 0.95)
        for j in range(1, p.quiz_items + 1):
            add("session", "quiz", j, 1, rng.random() < pq, avail=avail,
                used=int(avail and rng.random() < r.offload))
        for j in (1, 2):
            add("session", "attention_check", j, 1, rng.random() > p.attention_fail_rate)
    return pd.DataFrame(rows, columns=TRIAL_COLUMNS)


def simulate_study(n_per_group: int = 60, seed: int = 1, params: SimParams | None = None):
    """Return (trials, participants, sessions) for one synthetic study."""
    p = params or load_params()
    people, s, rng = simulate_sessions(n_per_group, p, seed)
    trials = sessions_to_trials(people, s, p, rng)
    part = people.assign(data_label=SYNTHETIC_LABEL)[PARTICIPANT_COLUMNS]
    return trials, part, s


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Write a SYNTHETIC study to data/synthetic/")
    ap.add_argument("--n-per-group", type=int, default=60)
    ap.add_argument("--effect-d", type=float, default=0.0)
    ap.add_argument("--attrition", type=float, default=0.15)
    ap.add_argument("--seed", type=int, default=2026)
    ap.add_argument("--tag", default=None)
    a = ap.parse_args(argv)
    p = load_params(effect_d=a.effect_d, attrition=a.attrition)
    trials, part, _ = simulate_study(a.n_per_group, a.seed, p)
    tag = a.tag or f"d{a.effect_d:g}_n{a.n_per_group}_seed{a.seed}"
    out = ROOT / "data" / "synthetic"
    out.mkdir(parents=True, exist_ok=True)
    trials.to_csv(out / f"SYNTHETIC_trials_{tag}.csv", index=False)
    part.to_csv(out / f"SYNTHETIC_participants_{tag}.csv", index=False)
    (out / f"SYNTHETIC_params_{tag}.json").write_text(
        json.dumps({"label": SYNTHETIC_LABEL, "seed": a.seed,
                    "n_per_group": a.n_per_group, **asdict(p)}, indent=2))
    print(f"wrote {len(trials)} SYNTHETIC trial rows to {out}/SYNTHETIC_trials_{tag}.csv")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
