# ai-recall-study

A **design package** for a planned longitudinal experiment, *AI-Induced
Cognitive Bias and Its Effects on Learning*: does habitual AI assistance
during learning change students' unaided memory span and recall over four
weeks, and does any change persist after the assistant is withdrawn?

**This repository is not a study and contains no study results.** There are
no participants and no study data. What it does contain:

* a protocol with a pre-registration-style analysis plan;
* a simulation-based power analysis;
* a browser prototype of the tasks;
* an analysis pipeline that is tested on simulated data;
* an analysis of a real public memory dataset, collected by other researchers, which is
  used to set realistic simulation parameters;
* draft IRB documents (not submitted).

## Ground rules this repo follows

1. **No invented findings.** Nothing here states or implies a result about
   AI and memory.
2. **Real data first.** I searched public repositories for a suitable dataset
   ([docs/data_search.md](docs/data_search.md)). The one used is openly licensed (CC0),
   has no direct identifiers, and needed no application. It is described as what it is: data
   collected by others, for another purpose, with **no AI condition**.
3. **Synthetic data only where real data cannot help.** One case is a power analysis,
   which needs a known true effect. The other is digit span, which the real dataset lacks. Synthetic
   data exist only as the output of the seeded program `src/simulate.py`. All
   of its parameters are estimated from the real data or taken from a cited paper. No row is
   typed by hand or produced by a language model. Every synthetic file, table
   and plot is labelled **"SYNTHETIC – for pipeline testing only"**.
4. **Verified citations only.** Each work was checked to exist before being cited. The repo cites
   six works plus the dataset's own paper.
5. **IRB documents are drafts.** Everything in `irb_draft/` is headed
   "DRAFT – not submitted to any IRB". There is no IRB approval.

## Which data are real and which are synthetic

| Data | Status | Source | Used for |
|---|---|---|---|
| PEERS free recall, ltpFR sessions 0–6, ages 18–30 (172 people, 1,147 sessions) | **REAL**, collected by others | Kahana et al., *Penn Electrophysiology of Encoding and Retrieval Study (PEERS)*, OpenNeuro ds004395 v2.0.0, doi:[10.18112/openneuro.ds004395.v2.0.0](https://doi.org/10.18112/openneuro.ds004395.v2.0.0), CC0, accessed 2026-12-14. Study paper: Kahana et al. (2024), *JEP:LMC* 50(9), 1421–1443 | practice effects, test–retest reliability, individual differences, immediate vs end-of-session recall, variance components for the simulator |
| Simulated 3-arm, 4-week study (`data/synthetic/SYNTHETIC_*`) | **SYNTHETIC** | `src/simulate.py` (seeded) | power analysis, pipeline tests, demo |
| Digit-span parameters | published values | Woods et al. (2011), *J Clin Exp Neuropsychol* 33(1), 101–111, Exp. 1 | simulator only |
| `task/sample_export_PROTOTYPE.csv` | **PROTOTYPE** output | one automated test run of the browser task | format example only |

**What PEERS can show:** practice across sessions, reliability, individual
differences, and how a delayed free-recall score (end of session, minutes)
relates to immediate recall.
**What it cannot show:** anything about AI; 24-hour or multi-week retention;
digit span; anything about students in general. Its participants were paid, practised
volunteers in an EEG study at one university.

The raw PEERS files (about 225 MB) are **not committed**. `src/fetch_peers.py`
downloads them from OpenNeuro, builds two tidy files, and writes
`data/real/CHECKSUMS.sha256` so you can check you got the same tidy files.

## Real-data results (PEERS; descriptive, no AI condition)

Produced by `python src/analysis.py real` → `results/real/`:

| Quantity | Estimate |
|---|---|
| Immediate free recall, session 0 → session 6 (mean proportion) | 0.53 → 0.60 |
| Practice effect, immediate recall | +0.013 per session, 95% CI [0.010, 0.016] |
| End-of-session final free recall minus immediate recall | −0.36, 95% CI [−0.37, −0.34] |
| Test–retest r, immediate recall, session 1 vs 2 | 0.78, 95% CI [0.71, 0.83], n = 166 |
| Odd–even sessions r (Spearman–Brown) | 0.91 (0.96) |
| ICC of one session: immediate / delayed | 0.70 / 0.68 |

These describe recall in PEERS. They are not results of the planned study.

## Power (SYNTHETIC, under stated assumptions)

`python src/power.py` simulates 1,000 studies per cell and fits the primary model each time
([docs/power_analysis.md](docs/power_analysis.md)). The required N per arm for 80% power is
about 100 if the true week-4 effect is d = 0.5, about 250–300 if d = 0.3, and more
than 300 if d = 0.2, across 10–30% attrition. The proposed target for
discussion is 120 per arm. All inputs are assumptions. Each is listed with its source.

## How to run

Python ≥ 3.9.

```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
```

```bash
python src/fetch_peers.py          # REAL data: about 5 min, 225 MB cache in data/real/raw/
```

```bash
python src/analysis.py real        # REAL-data analysis -> results/real/
```

```bash
python src/simulate.py --effect-d 0.5 --n-per-group 80 --tag demo_d0.5
```

```bash
python src/analysis.py study data/synthetic/SYNTHETIC_trials_demo_d0.5.csv --participants data/synthetic/SYNTHETIC_participants_demo_d0.5.csv
```

```bash
python src/power.py --nsim 1000    # SYNTHETIC power grid -> results/power/ (about 15 min on 15 cores)
```

```bash
python -m pytest -q
```

Task prototype: `python3 -m http.server 8765 --directory task`, then open
<http://127.0.0.1:8765/index.html> (details in [task/README.md](task/README.md)).

Summary PDF: `cd summary && tectonic summary.tex`.

If you skip `fetch_peers.py`, the simulator uses the PEERS-derived defaults
written into `SimParams`. The one test that compares them with a fresh estimate is
skipped.

## Repository structure

```
docs/data_search.md      dataset search log and decision (written first)
docs/protocol.md         design, measures, controls, threats, analysis plan
docs/power_analysis.md   simulation-based power, assumptions stated
src/fetch_peers.py       downloads + tidies the REAL PEERS data
src/analysis.py          REAL-data analysis and the planned-study pipeline
src/simulate.py          seeded SYNTHETIC data generator (documented model)
src/power.py             power grid for the primary mixed model
src/schema.py            trial-level CSV columns shared by task/sim/analysis
task/                    static HTML/JS prototype (scripted assistant)
tests/                   pipeline tests on SYNTHETIC data
irb_draft/               DRAFT consent, recruitment, data-management plan
summary/                 2-page summary (LaTeX + PDF)
results/real/            REAL-data outputs (PEERS)
results/power/           SYNTHETIC power outputs
results/study/           SYNTHETIC demo of the planned analysis
data/real/               download target (only the checksum and license note are committed)
data/synthetic/          regenerated by src/simulate.py (git-ignored)
```

## Limitations

* **This is a design package, not a study.** No participant has been recruited, no
  study data exist, and nothing here is evidence about AI and memory.
* The real dataset differs from the planned study in population (paid,
  practised EEG volunteers), materials (16 × 16-word spoken recall), spacing
  (about 4 days between sessions, not 7) and, most importantly, delay. Its
  "delayed" score is end-of-session recall after minutes, not 24 hours.
  Simulation parameters taken from it are therefore assumptions about the
  planned study, not measurements of it.
* Digit-span parameters come from one small published sample (n = 30).
* The power analysis depends on the assumed effect sizes (d = 0.2–0.5 at
  week 4), the assumed linear growth of the effect, and missing-at-random
  attrition. None of these is known.
* The task prototype has placeholder word lists that are not norm-matched,
  a scripted rather than real assistant, and has only been tested by an
  automated run in one browser.
* IRB documents are unreviewed drafts.

## Future data options

These were found during the search but not used (see the log):

* the RODBUK OSPAN/SymSPAN dataset (CC0; its download timed out from this machine);
* the Heshmati OSF project on ChatGPT and retention (no license; would need the author's permission);
* the CCAB battery (access through its own site).

## License

Code and documents: MIT (see `LICENSE`). PEERS data: CC0, by its authors,
not redistributed here.
