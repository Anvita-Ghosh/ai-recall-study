# Dataset search log

Search done on **2026-12-14** (all access dates below are this date) before
any other file in this repo was written, because the result decides which
parts of the pipeline can use real data.

## What I was looking for

In order of preference, from the data rules in the README:

1. Repeated-measures memory data from the same people over several sessions:
   digit span or other working-memory span tasks, word-list free recall
   (immediate and delayed), forgetting curves or retention over days or weeks.
   Ideally individual-level trial or session data.
2. Open license (CC0 / CC BY or similar), no personally identifying
   information, no application or data-use agreement needed.
3. Bonus: data released with studies of generative AI and learning.

## Sources and queries

| # | Where | Query / route | What came back |
|---|---|---|---|
| 1 | Web search (OSF, PMC, repositories) | `open dataset digit span repeated sessions test-retest OSF CC-BY trial-level` | Music Ensemble (OSF y97t3), CCAB (OSF x8u5z), Italian digit-span norms (OSF mna92), an OSF digit-span task project (9xkh8) |
| 2 | Web search (OSF, OpenNeuro) | `open data word list free recall immediate and delayed recall multiple sessions dataset OSF` | OpenNeuro free-recall datasets from the Penn Computational Memory Lab: ds004789, ds005411, ds004809, ds004865 (all intracranial EEG patients) |
| 3 | Web search (Zenodo, Dryad, OSF) | `forgetting curve retention over days open dataset individual participants Zenodo OR Dryad OR OSF` | Papers only (Averell & Heathcote 2011; prose-recall forgetting studies). No open data file found |
| 4 | Web search | `generative AI learning experiment open data released OSF ChatGPT students retention` | OSF project 59efs (ChatGPT practice questions and long-term retention, 2026 preprint); several studies with no data posted |
| 5 | Web search, then memory.psych.upenn.edu | `Penn Electrophysiology of Encoding and Retrieval Study PEERS behavioral free recall data` | PEERS is released on OpenNeuro in BIDS format |
| 6 | Web search (OSF, PMC) | `working memory span test-retest reliability multiple sessions open data osf.io complex span` | Data in Brief article on OSPAN/SymSPAN, online + two lab sessions (Wereszczyński et al. 2025), data on RODBUK |
| 7 | Web search, then Harvard Dataverse API | `Duolingo spaced repetition dataset half-life regression Settles Meeder 2016 Dataverse license` | Dataverse doi:10.7910/DVN/N8XJME |
| 8 | Web search | `Murre Dros 2015 replication Ebbinghaus forgetting curve PLOS ONE data` | Single-participant savings data; supplementary files not located |
| 9 | OpenNeuro S3 (`dataset_description.json`, `README`, `participants.tsv`, file listing of one subject) | ds004395, ds004789, ds005411 | License and file structure confirmed (see below) |
| 10 | OSF API v2 (`/nodes/<id>/?embed=license`) | y97t3, 59efs, x8u5z, mna92, hsqru | License field per project (see below) |
| 11 | RODBUK Dataverse API | doi:10.57903/UJ/JXOPW3 | License CC0 1.0; file list; download attempted |

Kaggle and UCI were also considered. I found no Kaggle or UCI dataset with
repeated sessions of a standard memory task from identified (pseudonymous)
participants with a clear license; the memory-related Kaggle sets I came
across were synthetic or single-session survey data, so they were not pursued.

## Candidates

| Candidate | Data | License / terms (checked) | PII | Decision |
|---|---|---|---|---|
| **PEERS, OpenNeuro ds004395 v2.0.0** (Kahana et al.) | Word-list free recall: 16 lists x 16 words per session, immediate free recall after each list, **final free recall** of all lists at the end of the session (a delayed test, minutes scale), recognition. ltpFR (Experiment 1) has 7 sessions per person (ses-0 to ses-6) on different days, with acquisition timestamps. Trial-level (event-level) behavioural files, separate from EEG. | **CC0** (in `dataset_description.json`). No application, no DUA. | Pseudonymous IDs (`LTP063`); age, sex, handedness only. Session timestamps present; my script keeps only day offsets. EEG electrode positions are generic, not individual. | **USED** as the real dataset |
| Wereszczyński, Smołka, Ilczuk, Chwiłka, Öner, Barzykowski, *Working memory (capacity) behavioral tasks in online and laboratory settings: data from SymSPAN and OSPAN tasks*, RODBUK, doi:10.57903/UJ/JXOPW3 (data paper: Data in Brief 62, 111923, 2025) | OSPAN and SymSPAN span scores; one online session + two lab sessions one week apart; ~207 lab participants | **CC0 1.0** (Dataverse metadata), files not restricted | ID, age, gender, session start date/time | **Not used: download failed.** The metadata API answered, but the file store (`s3p.cloud.cyfronet.pl`) timed out from this laptop on every attempt (IPv4 and default). Best **future option** for the span/test-retest part. |
| Music Ensemble, OSF y97t3 | Forward digit span, two blocks in one session (not repeated sessions) | CC BY-NC 4.0 | Pseudonymous | Not used: single session only, so it cannot show practice across sessions or test-retest across days. NC license is also a constraint for some uses |
| Heshmati, *Using Generative AI to Answer Practice Questions Impairs Long Term Retention*, OSF 59efs (2026) | Two experiments, Excel files | **No license set** on the OSF project (default: all rights reserved) | Unknown | Not used. **Future option**: ask the author for permission. Bonus AI-and-learning data, but reuse terms are not open |
| CCAB, OSF x8u5z | Large cognitive battery with day-2/day-3 retest | OSF license "Other"; project says data are no longer shared on OSF and points to an external site | – | Not used: terms not open on OSF and access goes through the project's own site. **Future option** |
| SPAN_Italian, OSF mna92 | Digit/non-word span norms with test-retest | No license set | – | Not used: no license |
| OSF hsqru (attention control, operation span) | Complex span, one session | No license set | – | Not used: no license; single session |
| Duolingo HLR, Harvard Dataverse doi:10.7910/DVN/N8XJME (Settles & Meeder 2016) | 13 M spaced-repetition traces, retention over days | CC BY-NC 4.0 | Pseudonymous user IDs | Not used: language-app practice logs, not a memory task; 361 MB. Could inform forgetting over days in a later version |
| OpenNeuro ds004789 / ds005411 / ds004809 (Herrema & Kahana) | Delayed free recall | CC0 | Pseudonymous | Not used: participants are neurosurgical epilepsy patients with intracranial electrodes. PEERS (healthy adults, same paradigm family) fits better |
| Murre & Dros 2015 (PLOS ONE) | One participant, savings over 20 min to 31 days | PLOS default CC BY for article | – | Not used: n = 1 |

## What PEERS can and cannot show

PEERS was collected by others for another purpose: EEG correlates of free
recall in practised young adults. It contains **no AI condition of any kind**,
and nothing in this repo uses it to say anything about AI.

It **can** support:

* individual differences in free-recall ability (between-person variance);
* practice effects across sessions on different days;
* test-retest reliability of session-level recall (session 1 vs 2, and
  odd-even sessions);
* a within-session retention contrast: immediate recall of each list vs final
  free recall of all lists at the end of the same session (minutes);
* variance components that feed the power simulation (`src/power.py`).

It **cannot** support:

* digit span (PEERS has no span task), so span parameters come from
  published values (see `docs/power_analysis.md`);
* 24-hour or multi-week delayed recall of the *same* material: the final free
  recall delay is minutes, not a day;
* anything about AI use, offloading, or the three study conditions;
* inference about students in general: PEERS participants were paid,
  highly practised volunteers at one university.

## Decision

* **Real data:** PEERS (OpenNeuro ds004395 v2.0.0, CC0), behavioural files of
  the ltpFR experiment, sessions 0-6, fetched by `src/fetch_peers.py`. Raw
  files are not committed; the script downloads them and writes
  `data/real/CHECKSUMS.sha256` for the two tidy files it derives.
* **Synthetic data:** only where real data cannot help: (a) simulated study
  data with the three conditions and a *planted, known* effect, needed for
  the power analysis and for the pipeline tests; (b) digit span, which PEERS
  lacks. All of it comes from the seeded program `src/simulate.py`, with
  parameters estimated from PEERS or taken from cited sources, and is labelled
  "SYNTHETIC – for pipeline testing only".
* **Future options** (not used now): RODBUK OSPAN/SymSPAN (CC0, download
  failed here; retry from another network), Heshmati OSF 59efs (ask for
  permission), CCAB (apply through the project's own site).

## Citation for the real dataset

Kahana, M. J., Rudoler, J. H., Lohnas, L. J., Healey, K., Aka, A., Broitman,
A., Crutchley, E., Crutchley, P., Alm, K. H., Katerman, B. S., Miller, N. E.,
Kuhn, J. R., Li, Y., Long, N. M., Miller, J., Paron, M. D., Pazdera, J. K.,
Pedisich, I., & Weidemann, C. T. *Penn Electrophysiology of Encoding and
Retrieval Study (PEERS)*. OpenNeuro, ds004395, version 2.0.0.
doi:10.18112/openneuro.ds004395.v2.0.0. License CC0. Accessed 2026-12-14.
(Author list as given in the dataset's `dataset_description.json`.)

Paper describing the study: Kahana, M. J., Lohnas, L. J., Healey, M. K., et
al. (2024). The Penn Electrophysiology of Encoding and Retrieval Study.
*Journal of Experimental Psychology: Learning, Memory, and Cognition, 50*(9),
1421–1443. doi:10.1037/xlm0001319.
