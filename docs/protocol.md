# Study protocol (design draft)

**AI-Induced Cognitive Bias and Its Effects on Learning: a 4-week
randomised experiment on AI assistance and unaided recall.**

Status: design draft written before any data collection. No participants have
been recruited, no IRB application has been submitted, and there are no
results. This document is written so it can be turned into a
pre-registration (e.g. an OSF pre-registration template) once the design is
settled with a supervisor.

---

## 1. Background in brief

People rely less on their own memory when they expect information to stay
available outside their head. Sparrow, Liu & Wegner (2011, *Science*) report
this for information saved on a computer, and Risko & Gilbert (2016, *Trends
in Cognitive Sciences*) review this kind of "cognitive offloading". In a field experiment with high-school
students, Bastani et al. (2025, *PNAS*) report that unrestricted access to a
GPT-4 tutor during practice helped practice performance but was followed by
lower performance once access was removed. Kosmyna et al. (2025, arXiv
preprint, not peer reviewed) report EEG and recall differences after
repeated essay writing with an LLM assistant. None of these tests repeated
weekly use with unaided memory measures over several weeks, or what happens
after the assistant is withdrawn. That gap is what this study targets.

## 2. Research questions and hypotheses

**RQ1.** Does habitual AI assistance during learning reduce *unaided* delayed
recall of the learned material, compared with learning without AI?

**RQ2.** Does any reduction persist, shrink, or disappear one week after the
assistant is withdrawn (washout)?

**RQ3.** Is any reduction larger for people who offload more (use the
assistant more often to store or process the material)?

**RQ4 (exploratory).** Do immediate recall, working-memory span or
domain-quiz performance follow the same pattern?

Directional hypotheses (to be tested two-sided):

* **H1 (primary).** Across weeks 1–4, 24-h delayed free recall declines
  more (or improves less) in `ai_always` than in `no_ai`: negative
  condition × week interaction.
* **H2.** In week 4, `ai_withdrawn` (AI weeks 1–3, none in week 4) scores
  lower than `no_ai` (S1) and higher than `ai_always` (S2), consistent
  with partial recovery.
* **H3.** In the AI arms, a higher offloading index predicts a steeper
  decline in delayed recall over weeks 1–3 (S3).

Null results on H1–H3 are informative and will be reported in the same way.

## 3. Design

Between-subjects, three arms, four weekly sessions plus a 24-h delayed test
after each session.

| Arm | Weeks 1–3 | Week 4 | Delayed tests |
|---|---|---|---|
| `no_ai` | learning without assistant | without assistant | always unaided |
| `ai_always` | assistant available | assistant available | always unaided |
| `ai_withdrawn` | assistant available | **withdrawn** (washout test) | always unaided |

Per participant: intake survey, then weeks 1–4, each with a lab or proctored
online session (~40 min) and a 24-h delayed test online (~10 min). Total
about 3.5 h over 4 weeks.

**Session structure (weekly):** attention check 1 → forward digit span →
backward digit span → two 15-word study lists, each followed by typed immediate free recall →
short learning passage + quiz → attention check 2 → effort rating (1–7).
The assistant panel (scripted in the prototype; a constrained LLM interface
in the real study, see §9) is available only during *study* phases (word lists
and passage), never during any test. **Week-1 baseline:** before the first
study list, all arms complete the digit-span tasks unaided; these provide the
baseline span covariate.

**Delayed test (24 h ± 4 h):** typed free recall of both word lists and a
second form of the quiz items, unaided in every arm. Assistant interface
closed.

The prototype in `task/` implements this sequence (shortened quiz).

## 4. Outcomes and covariates

| Type | Measure | Score | Planned role |
|---|---|---|---|
| Primary | 24-h delayed free recall of the week's two lists | proportion of 30 words correctly recalled | H1–H3 |
| Secondary | Immediate free recall | proportion of 30 words | RQ4 |
| Secondary | Forward / backward digit span | longest length passed (2 trials per length, stop after two failures) | RQ4; week-1 value = baseline covariate |
| Secondary | Domain-learning quiz at immediate and 24-h delays | proportion correct | RQ4 |
| Process | Offloading index | proportion of study lists where the assistant was used | H3 moderator |
| Covariates | prior AI use (1–7 at intake), baseline forward span, major, self-reported effort per session | – | adjustment / descriptives |

### Mapping to the real dataset used in this repo (PEERS, OpenNeuro ds004395)

| This study | PEERS ltpFR | Same? |
|---|---|---|
| Immediate free recall, 2 x 15 words, typed | Immediate free recall, 16 x 16 words, spoken | Same paradigm; list number, length and response mode differ |
| 24-h delayed free recall | Final free recall of all 16 lists at the end of the session (minutes) | **Different delay.** PEERS gives variance and reliability for a delayed free-recall score, not for 24 h |
| Weekly sessions over 4 weeks | 7 sessions, median 3.7 days apart | Similar repeated-session structure; shorter spacing |
| Digit span | not collected | **Not covered**; parameters from Woods et al. (2011) |
| Quiz, offloading, AI arms | not collected | **Not covered** |

PEERS participants (here restricted to ages 18–30) were paid, practised
volunteers in an EEG study. Their recall levels and variances are used only
to set plausible simulation parameters (§10).

## 5. Materials and counterbalancing

* **Word lists:** 8 lists of 15 words (4 versions x 2 lists), one version per
  week. Before use, lists will be matched on word frequency, length and
  concreteness using a published norm set and checked for no semantic
  clustering; the words in `task/stimuli.js` are placeholders.
* **Version order:** Latin square over weeks: version = "ABCD"[(participant
  number + week) mod 4], so each version appears equally often in each week
  and each arm.
* **Quiz forms:** one passage and item set per version, plus a parallel 24-h
  form; difficulty piloted (target mean 0.5–0.7).
* **Digit sequences:** random digits 1–9, no immediate repeats in the final
  version, 1 digit/s, as in Woods et al. (2011).

## 6. Procedure controls

* **Randomisation:** 1:1:1, permuted blocks of 6 and 9, stratified by
  prior AI use at intake (above vs at-or-below the scale midpoint, 4 of 7). The list is generated by a seeded
  script before recruitment and held by someone who does not run sessions;
  the session software reads the arm from the list.
* **Blinding:** participants know whether an assistant is available, so they cannot be
  blinded. Experimenters scoring free recall are blind to arm (typed
  responses are scored automatically; ambiguous spellings are resolved by a
  rater blind to arm).
* **Attention checks:** two per session (instructed-response items).
* **Exclusion rules (fixed in advance):**
  1. Exclude a participant who fails attention checks in **two or more**
     sessions.
  2. Exclude a session in which an attention check is failed (the person stays).
  3. Exclude a participant with no week-1 session (no baseline).
  4. Exclude a delayed test taken outside 20–28 h after the session.
  5. Exclude a delayed test where the participant reports writing words down or using any tool
     (asked neutrally, no penalty).
  6. No exclusions based on outcome values.
* **Attrition:** participants keep all completed sessions. The mixed model uses all available
  observations (valid under missing-at-random given the model terms). Reported:
  CONSORT-style flow per arm and per week; dropout by arm tested with a
  logistic model; sensitivity analysis with pattern-mixture
  delta adjustment (−0.5 and −1 SD shifts for dropouts in the AI arms).

## 7. Threats to validity and mitigations

| Threat | Why it matters | Mitigation |
|---|---|---|
| Demand effects | People told they are in an "AI" arm may expect worse memory and try less | Neutral cover story ("study tools and learning"); same instructions for all arms; effort rated each session and used as a covariate in a sensitivity model; funnel debrief asks what the study was about |
| Practice effects | Recall improves with repeated sessions (in PEERS, immediate recall rises by about 1.3 percentage points per session) | Present in all arms equally; modelled by the week term; new counterbalanced lists each week; the test is the *difference* in trends |
| Differential dropout | If weaker or less motivated people leave AI arms more, arms become non-comparable | Same compensation schedule in all arms, paid per session with a completion bonus; reminders; dropout compared by arm; sensitivity analyses (§6) |
| Contamination (AI use outside the study) | `no_ai` participants may use AI elsewhere, which weakens the contrast | Weekly self-report of AI use outside the study (frequency and purpose); measured as a covariate, not an exclusion; per-protocol sensitivity analysis excluding heavy outside users (pre-defined cut-off) |
| Offloading at test | Writing words down or looking them up at the 24-h test | Instruction plus an honesty question; delayed tests proctored online or time-limited; exclusion rule 5 |
| Ceiling / floor | Recall near 0 or 1 hides effects | List length set from PEERS levels (immediate around 0.55, delayed around 0.2 at session 1); pilot to adjust list length |
| Non-equivalent lists | Version difficulty confounded with week | Latin square; version as a fixed effect in a sensitivity model |
| Assistant quality varies | A real LLM varies in its replies | Fixed system prompt, logged replies, same model version throughout |

## 8. Pre-registration-style analysis plan

**Software.** Python, `statsmodels` MixedLM, REML. Code in `src/analysis.py`;
the same code has been checked on simulated data with no effect and with a
known planted effect (`tests/`).

**Primary model** (H1), all non-excluded sessions, weeks 1–4:

```
word_delayed ~ condition * week_c + baseline_span_z + prior_ai_z + (1 | participant)
```

`condition` uses treatment coding with `no_ai` as reference; `week_c` = week − 1
(0–3, linear); `baseline_span_z` and `prior_ai_z` are z-scored.

**Primary contrast:** the `condition[ai_always] : week_c` coefficient,
i.e. the difference in weekly change in delayed recall between `ai_always`
and `no_ai`. Two-sided Wald test, α = .05. Only this one test is
confirmatory for H1, so no correction is applied to it.

**Effect size.** (a) The raw coefficient (proportion of words per week)
with a 95% CI. (b) The model-implied week-4 difference
(`condition[ai_always]` + 3 × interaction), standardised by the model-based
SD of a single weekly score, √(σ²_participant + σ²_residual), reported as d
with a 95% CI (CI of the contrast divided by the same SD).

**Secondary tests** (H2, H3), from the model with week as a categorical
factor (`condition * C(week)`, same covariates and random intercept):

* S1: week-4 difference `ai_withdrawn − no_ai`;
* S2: week-4 difference `ai_withdrawn − ai_always`;
* S3: within the AI arms, weeks 1–3: `word_delayed ~ week_c * offload_z +
  baseline_span_z + (1 | participant)`, coefficient `week_c:offload_z`.

**Multiple tests:** Holm–Bonferroni over S1–S3, family-wise α = .05.
Exploratory outcomes (immediate recall, span, quiz) are reported with
uncorrected 95% CIs and labelled exploratory.

**Model checks:** residual plots; if the random-intercept model fails to
converge, a second optimiser is tried; a random slope for week is
fitted as a sensitivity analysis. Because the outcome is a proportion, a
binomial GLMM (logit link) on correct/30 is a planned robustness check.

**Reporting:** all estimates with 95% CIs and exact p-values; means and SDs
by arm × week; full flow diagram; all deviations from this plan listed.

## 9. Assistant in the real study

The prototype uses scripted replies. In the real study the assistant would be a
current LLM behind a fixed system prompt that can (a) store the list for the
participant and (b) give summaries or explanations of the passage, and
never shows stored material during any test. All prompts and replies are
logged for the offloading index. The model, version and prompt are fixed for
the whole study and reported.

## 10. Sample size

See `docs/power_analysis.md`. In short: simulation-based power for the
primary interaction test, with variance components and practice effects
estimated from the PEERS data and digit-span parameters from Woods et al.
(2011). Under those assumptions, 80% power needs about 100 enrolled per
arm for a week-4 effect of d = 0.5 and about 250–300 per arm for d = 0.3;
d = 0.2 is out of reach below 300 per arm. Proposed target for discussion:
120 per arm (360 total). This depends on the effect size considered meaningful,
which is a judgement, not an estimate.

## 11. Ethics and data management

Drafts only, in `irb_draft/`: consent form, recruitment message,
data-management plan. Minimal risk; pseudonymous IDs; no audio or video; the
assistant logs are screened for personal information before analysis.

## References

* Bastani, H., Bastani, O., Sungu, A., Ge, H., Kabakcı, Ö., & Mariman, R. (2025). Generative AI without guardrails can harm learning: Evidence from high school mathematics. *PNAS, 122*(26), e2422633122. doi:10.1073/pnas.2422633122
* Kahana, M. J., Lohnas, L. J., Healey, M. K., et al. (2024). The Penn Electrophysiology of Encoding and Retrieval Study. *Journal of Experimental Psychology: Learning, Memory, and Cognition, 50*(9), 1421–1443. doi:10.1037/xlm0001319 (dataset: OpenNeuro ds004395, doi:10.18112/openneuro.ds004395.v2.0.0)
* Kosmyna, N., Hauptmann, E., Yuan, Y. T., Situ, J., Liao, X.-H., Beresnitzky, A. V., Braunstein, I., & Maes, P. (2025). Your Brain on ChatGPT: Accumulation of cognitive debt when using an AI assistant for essay writing task. arXiv:2506.08872 (preprint, not peer reviewed).
* Kumle, L., Võ, M. L.-H., & Draschkow, D. (2021). Estimating power in (generalized) linear mixed models: An open introduction and tutorial in R. *Behavior Research Methods, 53*(6), 2528–2543. doi:10.3758/s13428-021-01546-0
* Risko, E. F., & Gilbert, S. J. (2016). Cognitive offloading. *Trends in Cognitive Sciences, 20*(9), 676–688. doi:10.1016/j.tics.2016.07.002
* Sparrow, B., Liu, J., & Wegner, D. M. (2011). Google effects on memory: Cognitive consequences of having information at our fingertips. *Science, 333*(6043), 776–778. doi:10.1126/science.1207745
* Woods, D. L., Kishiyama, M. M., Yund, E. W., Herron, T. J., Edwards, B., Poliva, O., Hink, R. F., & Reed, B. (2011). Improving digit span assessment of short-term verbal memory. *Journal of Clinical and Experimental Neuropsychology, 33*(1), 101–111. doi:10.1080/13803395.2010.493149
