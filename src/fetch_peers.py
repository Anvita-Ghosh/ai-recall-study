"""Download and tidy the REAL dataset used in this repo.

Dataset
-------
Penn Electrophysiology of Encoding and Retrieval Study (PEERS), OpenNeuro
ds004395, v2.0.0. Kahana, M. J., Rudoler, J. H., Lohnas, L. J., Healey, K.,
et al. doi:10.18112/openneuro.ds004395.v2.0.0. License: CC0.

The data were collected by others (the Computational Memory Lab, University
of Pennsylvania) for another purpose (EEG correlates of free recall). They
contain NO condition related to AI use and say nothing about AI.

Only the small behavioural files are fetched (beh/*_beh.tsv and *_scans.tsv)
for the ltpFR experiment (PEERS Experiment 1, sessions 0-6). EEG files are
never downloaded. Raw files are cached in data/real/raw/ (git-ignored) and
two tidy files are written:

  data/real/peers_lists.csv     one row per subject x session x study list
  data/real/peers_sessions.csv  one row per subject x session

and data/real/CHECKSUMS.sha256 records the SHA-256 of both tidy files.

Usage:  python src/fetch_peers.py [--max-subjects N] [--sessions 0-6]
"""
from __future__ import annotations

import argparse
import concurrent.futures as cf
import hashlib
import io
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

import numpy as np
import pandas as pd

BASE = "https://s3.amazonaws.com/openneuro.org/ds004395"
ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "real" / "raw"
OUT = ROOT / "data" / "real"


def _get(url: str, dest: Path, retries: int = 3) -> bool:
    """Download url to dest (cached). Return False on HTTP 404."""
    if dest.exists() and dest.stat().st_size > 0:
        return True
    dest.parent.mkdir(parents=True, exist_ok=True)
    for attempt in range(retries):
        try:
            with urllib.request.urlopen(url, timeout=60) as r:
                data = r.read()
            dest.write_bytes(data)
            return True
        except urllib.error.HTTPError as e:
            if e.code in (403, 404):
                return False
            time.sleep(2 ** attempt)
        except (urllib.error.URLError, TimeoutError):
            time.sleep(2 ** attempt)
    raise RuntimeError(f"failed to download {url}")


def fetch_subject_session(sub: str, ses: int) -> tuple[str, int, bool]:
    stem = f"{sub}/ses-{ses}"
    beh = RAW / f"{sub}_ses-{ses}_beh.tsv"
    scans = RAW / f"{sub}_ses-{ses}_scans.tsv"
    ok = _get(f"{BASE}/{stem}/beh/{sub}_ses-{ses}_task-ltpFR_beh.tsv", beh)
    if ok:
        _get(f"{BASE}/{stem}/{sub}_ses-{ses}_scans.tsv", scans)
    return sub, ses, ok


def tidy_session(sub: str, ses: int) -> tuple[list[dict], dict] | None:
    beh = RAW / f"{sub}_ses-{ses}_beh.tsv"
    if not beh.exists():
        return None
    ev = pd.read_csv(beh, sep="\t", na_values="n/a", low_memory=False)
    ev["trial"] = pd.to_numeric(ev["trial"], errors="coerce")
    words = ev[(ev.trial_type == "WORD") & (ev.trial >= 1)]
    recalls = ev[(ev.trial_type == "REC_WORD") & (ev.trial >= 1)]
    rows = []
    for lst, w in words.groupby("trial"):
        studied = set(w.item_num.dropna().astype(int)) - {-1}
        rec = recalls[recalls.trial == lst]
        rec_items = set(rec.item_num.dropna().astype(int))
        correct = len(rec_items & studied)
        intrusions = int(((rec.item_num == -1) | ~rec.item_num.isin(studied)).sum())
        rows.append(dict(subject=sub, session=ses, list=int(lst),
                         n_studied=len(studied), n_recalled=correct,
                         p_recall=correct / max(len(studied), 1),
                         n_intrusions=intrusions))
    if not rows:
        return None
    all_studied = set(words.item_num.dropna().astype(int)) - {-1}
    ffr = ev[ev.trial_type == "FFR_REC_WORD"]
    has_ffr = len(ffr) > 0
    ffr_correct = len(set(ffr.item_num.dropna().astype(int)) & all_studied)
    acq = None
    scans = RAW / f"{sub}_ses-{ses}_scans.tsv"
    if scans.exists():
        s = pd.read_csv(scans, sep="\t", encoding="utf-8-sig")
        if "acq_time" in s and len(s):
            acq = pd.to_datetime(s.acq_time.iloc[0], errors="coerce", utc=True)
    lists = pd.DataFrame(rows)
    sess = dict(subject=sub, session=ses, n_lists=len(lists),
                n_studied=int(lists.n_studied.sum()),
                p_immediate=float(lists.n_recalled.sum() / lists.n_studied.sum()),
                ffr_done=int(has_ffr),
                p_delayed_ffr=(ffr_correct / len(all_studied)) if has_ffr else np.nan,
                acq_time=acq)
    return rows, sess


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--max-subjects", type=int, default=None)
    ap.add_argument("--sessions", default="0-6")
    ap.add_argument("--workers", type=int, default=16)
    a = ap.parse_args(argv)
    lo, hi = (int(x) for x in a.sessions.split("-"))
    sessions = list(range(lo, hi + 1))

    part_path = RAW / "participants.tsv"
    _get(f"{BASE}/participants.tsv", part_path)
    part = pd.read_csv(part_path, sep="\t", encoding="utf-8-sig")
    subs = sorted(part.participant_id)
    # keep only subjects with an ltpFR session 0 file (others ran ltpFR2/VFFR)
    with cf.ThreadPoolExecutor(a.workers) as ex:
        first = list(ex.map(lambda s: fetch_subject_session(s, sessions[0]), subs))
    subs = [s for s, _, ok in first if ok]
    if a.max_subjects:
        subs = subs[: a.max_subjects]
    print(f"{len(subs)} ltpFR subjects; fetching sessions {sessions}", file=sys.stderr)
    jobs = [(s, k) for s in subs for k in sessions[1:]]
    with cf.ThreadPoolExecutor(a.workers) as ex:
        list(ex.map(lambda j: fetch_subject_session(*j), jobs))

    list_rows, sess_rows = [], []
    for s in subs:
        for k in sessions:
            r = tidy_session(s, k)
            if r:
                list_rows += r[0]
                sess_rows.append(r[1])
    lists = pd.DataFrame(list_rows)
    sess = pd.DataFrame(sess_rows)
    # only day offsets leave this script, never calendar dates
    first_day = sess.groupby("subject").acq_time.transform("min")
    sess["days_since_first"] = (sess.acq_time - first_day).dt.total_seconds() / 86400
    sess = sess.drop(columns="acq_time")
    demo = part.rename(columns={"participant_id": "subject"})[["subject", "age"]]
    sess = sess.merge(demo, on="subject", how="left")
    lists.to_csv(OUT / "peers_lists.csv", index=False)
    sess.to_csv(OUT / "peers_sessions.csv", index=False)
    with open(OUT / "CHECKSUMS.sha256", "w") as f:
        for name in ("peers_lists.csv", "peers_sessions.csv"):
            h = hashlib.sha256((OUT / name).read_bytes()).hexdigest()
            f.write(f"{h}  {name}\n")
    print(f"wrote {len(lists)} list rows, {len(sess)} session rows "
          f"({sess.subject.nunique()} subjects)", file=sys.stderr)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
