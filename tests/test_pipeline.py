"""Pipeline checks on SYNTHETIC data (src/simulate.py). No real study data exist."""
import json
import re
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

import analysis  # noqa: E402
from schema import SYNTHETIC_LABEL, TRIAL_COLUMNS  # noqa: E402
from simulate import SimParams, simulate_sessions, simulate_study  # noqa: E402


def _primary(n_per_group, d, seed, **kw):
    p = SimParams(effect_d=d, **kw)
    trials, part, _ = simulate_study(n_per_group, seed, p)
    scores, _ = analysis.apply_exclusions(analysis.score_sessions(trials))
    res = analysis.primary_test(analysis.prepare(scores, part))
    truth = -d * p.sd_obs_delayed() / 3  # planted change per week, ai_always - no_ai
    return res, truth


def test_schema_and_label():
    trials, part, _ = simulate_study(10, 1, SimParams())
    assert list(trials.columns) == TRIAL_COLUMNS
    assert (trials.data_label == SYNTHETIC_LABEL).all()
    assert (part.data_label == SYNTHETIC_LABEL).all()


def test_same_seed_same_data():
    a, _, _ = simulate_study(10, 7, SimParams(effect_d=0.3))
    b, _, _ = simulate_study(10, 7, SimParams(effect_d=0.3))
    pd.testing.assert_frame_equal(a, b)


def test_scoring_reproduces_simulated_sessions():
    p = SimParams(attrition=0.2)
    trials, _, sessions = simulate_study(20, 3, p)
    scores = analysis.score_sessions(trials)
    m = scores.merge(sessions[["participant_id", "week", "word_delayed"]],
                     on=["participant_id", "week"], suffixes=("", "_true"))
    assert len(m) == len(sessions)
    np.testing.assert_allclose(m.word_delayed, m.word_delayed_true)


def test_null_effect_is_not_found():
    """No planted effect: the primary test should reject at about 5%."""
    rejections, estimates = 0, []
    for seed in range(40):
        res, _ = _primary(60, 0.0, seed, attrition=0.15)
        c = res["slope_diff_per_week"]
        rejections += c["p"] < 0.05
        estimates.append(c["estimate"])
    # P(>= 6 of 40 | alpha = .05) is about 0.014
    assert rejections <= 5
    assert abs(np.mean(estimates)) < 0.004


def test_planted_effect_is_recovered():
    """Planted d = 0.8 at week 4: estimate close to truth, CI covers it."""
    hits, covered, est = 0, 0, []
    for seed in range(10):
        res, truth = _primary(120, 0.8, 100 + seed, attrition=0.15)
        c = res["slope_diff_per_week"]
        hits += (c["p"] < 0.05) and (c["estimate"] < 0)
        covered += c["ci_low"] <= truth <= c["ci_high"]
        est.append(c["estimate"])
    assert hits >= 8
    assert covered >= 8
    assert abs(np.mean(est) - truth) < 0.3 * abs(truth)


def test_week4_effect_size_matches_planted_d():
    ds = [_primary(150, 0.5, 200 + s)[0]["d_week4"] for s in range(8)]
    assert -0.75 < np.mean(ds) < -0.25


def test_holm():
    adj = analysis.holm([0.01, 0.04, 0.03])
    np.testing.assert_allclose(adj, [0.03, 0.06, 0.06])


def test_task_prototype_writes_schema_columns():
    js = (ROOT / "task" / "task.js").read_text()
    m = re.search(r"const COLUMNS = \[(.*?)\];", js, re.S)
    cols = re.findall(r'"([a-z_0-9]+)"', m.group(1))
    assert cols == TRIAL_COLUMNS


def test_task_sample_export_runs_through_pipeline():
    sample = ROOT / "task" / "sample_export_PROTOTYPE.csv"
    if not sample.exists():
        pytest.skip("no sample export recorded")
    df = analysis.load_trials(sample)
    s = analysis.score_sessions(df)
    assert {"word_immediate", "digit_fwd"} <= set(s.columns)


def test_simulator_defaults_match_peers_estimates():
    f = ROOT / "results" / "real" / "sim_params.json"
    if not f.exists():
        pytest.skip("real data not fetched")
    est = json.loads(f.read_text())
    p = SimParams()
    for k, v in est.items():
        assert getattr(p, k) == pytest.approx(v), k


def test_attrition_is_monotone():
    _, s, _ = simulate_sessions(50, SimParams(attrition=0.3), 5)
    w = s.groupby("participant_id").week.agg(["min", "max", "count"])
    assert (w["min"] == 1).all()
    assert (w["count"] == w["max"]).all()
