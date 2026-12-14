"""Trial-level data format shared by the task prototype, the simulator and the
analysis pipeline.

One CSV row is one trial (digit span), one study list (word recall), one quiz
item, or one attention check. The browser task in task/ writes exactly these
columns; src/simulate.py writes them too; src/analysis.py reads them.
"""
CONDITIONS = ("no_ai", "ai_always", "ai_withdrawn")
WEEKS = (1, 2, 3, 4)
TASKS = ("digit_fwd", "digit_bwd", "word_immediate", "word_delayed",
         "quiz", "attention_check")

TRIAL_COLUMNS = [
    "data_label",           # REAL | SYNTHETIC | PROTOTYPE (who made the row)
    "participant_id",
    "condition",            # no_ai | ai_always | ai_withdrawn
    "week",                 # 1..4
    "phase",                # session | delayed24h
    "task",                 # see TASKS
    "trial",                # 1-based within task x session
    "list_version",         # counterbalanced word list / quiz form (A-D)
    "set_size",             # digits in the sequence (digit tasks), else blank
    "n_presented",          # items shown (1 for a digit sequence or quiz item)
    "n_correct",            # items recalled correctly (0/1 for digit, quiz)
    "assistant_available",  # 1 if the assistant panel was enabled this session
    "assistant_used",       # 1 if the participant used the panel on this trial
    "effort",               # self-reported effort for the session, 1-7
    "rt_ms",                # response time of the trial in ms
]

PARTICIPANT_COLUMNS = [
    "data_label", "participant_id", "condition",
    "prior_ai_use",         # 1-7, self-report at intake
    "major",                # free text / coded at intake
]

SYNTHETIC_LABEL = "SYNTHETIC – for pipeline testing only"
