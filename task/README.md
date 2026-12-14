# Task prototype (PROTOTYPE – not an approved study instrument)

Static HTML/JS, no backend, no AI model. Open it through any static file server,
for example:

```bash
python3 -m http.server 8765 --directory task
```

then visit <http://127.0.0.1:8765/index.html> (add `?fast=1` for short timings
when testing).

* **Setup screen:** participant ID, week (1–4), condition, phase (weekly session or 24-h
  delayed test). The word-list and quiz version is assigned by the same
  rotation as `src/simulate.py` (`"ABCD"[(id number + week) % 4]`).
* **Weekly session:** attention check → forward digit span (from 3 digits) →
  backward digit span (from 2) → two 15-word study lists with typed immediate
  free recall → short passage + 4 quiz items → attention check → effort (1–7).
  Two trials per length, stop after two failures at one length.
* **24-h delayed test:** typed free recall of both lists, unaided in every
  condition.
* **Assistant panel** (`ai_always` every week, `ai_withdrawn` weeks 1–3 only):
  appears during list study and passage reading, with scripted replies from
  `stimuli.js` ("save this list", "memory tip", "summarise", "explain"). It
  never appears during any test. Use of the panel is logged as
  `assistant_used`.
* **Export:** *Download CSV* writes one row per trial with exactly the columns in
  `src/schema.py` (`data_label = PROTOTYPE`). `src/analysis.py` reads the file
  as is; `tests/` check that the column list in `task.js` matches the schema.

`sample_export_PROTOTYPE.csv` is the export from one automated test run of
the prototype in a browser (scripted clicks and typed answers, `?fast=1`).
It is a format example, not data.

Before any real use: norm-matched word lists, timing checked on target
devices, accessibility review, and IRB approval.
