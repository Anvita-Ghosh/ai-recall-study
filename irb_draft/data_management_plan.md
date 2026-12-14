# DRAFT – not submitted to any IRB

> Student draft of a short data-management plan. Not reviewed or approved by
> any IRB or data office. To be adapted to the institution's policies.

---

## 1. Data collected

| Data | Form | Identifiable? |
|---|---|---|
| Consent record and contact details (name, email) | consent platform export | Yes: kept separately |
| Intake questionnaire (age range, field of study, prior AI use) | CSV | Indirect (combination of fields) |
| Trial-level task data (columns in `src/schema.py`) | CSV, one file per session | No (code number only) |
| Assistant interaction log (prompts and replies) | JSON | May contain typed personal information |
| Payment records | institution finance system | Yes: handled by finance office |

No audio, video, EEG or location data are collected.

## 2. Identifiers and coding

* Each participant gets a random code (e.g. `P0137`) at consent.
* The code–identity key lives in one encrypted file on [institution-approved
  storage], accessible only to the PI and the student researcher, and is
  destroyed [after final payment / at study end + N months].
* Task software stores only the code.

## 3. Storage and security

* Raw data are stored on [institution-approved encrypted storage], never on personal
  laptops or consumer cloud accounts.
* Access is limited to named study personnel who have completed human-subjects training.
* Assistant logs are screened by script and by hand for names, emails, phone
  numbers and similar; any found are replaced with `[REDACTED]` before analysis.
* If a real LLM service is used, it must be one approved by the institution
  for research data, with a no-retention / no-training setting; the
  agreement is filed with the IRB.

## 4. Retention and sharing

* Identifiable data: destroyed [as above].
* De-identified data: kept [N years, per institution policy].
* Sharing: de-identified trial-level data and analysis code are deposited in
  an open repository (e.g. OSF) under CC BY 4.0 only for participants who
  opted in. Before sharing: drop free-text fields, coarsen age into bands,
  remove dates (keep day offsets), and check small cells (e.g. rare majors)
  that could identify someone.

## 5. Quality control

* Pre-registered analysis code (`src/analysis.py`) is versioned in git; the
  version used for the confirmatory analysis is tagged before unblinding.
* Automated checks on every session file: schema, ranges, duplicate codes.
* A data log records every exclusion with its pre-registered rule.

## 6. Roles

* PI: overall responsibility, approval of sharing.
* Student researcher: data collection, coding, de-identification, analysis.
