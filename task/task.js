// PROTOTYPE of the memory tasks (no backend, no AI model).
// Writes trial-level rows with exactly the columns src/schema.py defines.
"use strict";

const COLUMNS = [
  "data_label", "participant_id", "condition", "week", "phase", "task",
  "trial", "list_version", "set_size", "n_presented", "n_correct",
  "assistant_available", "assistant_used", "effort", "rt_ms",
];

const params = new URLSearchParams(location.search);
const FAST = params.get("fast") === "1";          // short timings for testing
const T = { digit: FAST ? 150 : 1000, word: FAST ? 120 : 1500, gap: FAST ? 50 : 300 };
const stage = document.getElementById("stage");
const panel = document.getElementById("assistant");
const S = { rows: [], usedThisBlock: 0 };

const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
const el = (html) => { stage.innerHTML = html; return stage; };
const esc = (s) => String(s).replace(/[&<>"]/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]));

function waitClick(id) {
  return new Promise((res) => document.getElementById(id).addEventListener("click", res, { once: true }));
}

// Counterbalancing: same Latin-square rotation as src/simulate.py
function listVersion(pid, week) {
  const num = parseInt(String(pid).replace(/\D/g, ""), 10) || 0;
  return "ABCD"[(num + week) % 4];
}

function aiAvailable() {
  if (S.phase !== "session") return 0;
  if (S.condition === "ai_always") return 1;
  if (S.condition === "ai_withdrawn" && S.week <= 3) return 1;
  return 0;
}

function addRow(r) {
  S.rows.push({
    data_label: "PROTOTYPE", participant_id: S.pid, condition: S.condition,
    week: S.week, phase: S.phase, list_version: S.version, set_size: "",
    assistant_available: aiAvailable(), assistant_used: 0, effort: "", ...r,
  });
}

// ---------------- assistant panel (scripted) ----------------
function showAssistant(actions) {
  const log = document.getElementById("assistant-log");
  const box = document.getElementById("assistant-actions");
  log.innerHTML = "";
  box.innerHTML = "";
  S.usedThisBlock = 0;
  if (!aiAvailable()) { panel.hidden = true; return; }
  panel.hidden = false;
  const labels = { save_list: "Save this list for me", memory_tip: "Give me a memory tip",
    summarise: "Summarise the passage", explain: "Explain it simply" };
  for (const a of actions) {
    const b = document.createElement("button");
    b.className = "secondary";
    b.textContent = labels[a];
    b.dataset.action = a;
    b.onclick = () => {
      S.usedThisBlock = 1;
      const p = document.createElement("p");
      p.textContent = ASSISTANT_SCRIPT[a];
      log.appendChild(p);
    };
    box.appendChild(b);
  }
}
const hideAssistant = () => { panel.hidden = true; };

// ---------------- screens ----------------
async function setup() {
  el(`<h1>Session setup</h1>
    <p class="muted">Researcher fills this in. In a real study the condition comes
    from the randomisation list, not from a menu.</p>
    <div class="row">
      <div><label for="pid">Participant ID</label><input id="pid" value="P001"></div>
      <div><label for="week">Week</label><select id="week"><option>1</option><option>2</option><option>3</option><option>4</option></select></div>
    </div>
    <div class="row">
      <div><label for="cond">Condition</label><select id="cond">
        <option value="no_ai">no_ai</option><option value="ai_always">ai_always</option>
        <option value="ai_withdrawn">ai_withdrawn</option></select></div>
      <div><label for="phase">Phase</label><select id="phase">
        <option value="session">weekly session</option><option value="delayed24h">24-h delayed test</option></select></div>
    </div>
    <p><button id="go">Start</button></p>`);
  await waitClick("go");
  S.pid = document.getElementById("pid").value.trim() || "P000";
  S.week = parseInt(document.getElementById("week").value, 10);
  S.condition = document.getElementById("cond").value;
  S.phase = document.getElementById("phase").value;
  S.version = listVersion(S.pid, S.week);
}

async function attentionCheck(n) {
  const target = ["purple", "seven", "triangle"][n % 3];
  const opts = ["blue", "purple", "seven", "triangle", "none of these"];
  el(`<h2>Quick question</h2><p>To show you are reading carefully, select “${target}”.</p>
    <div class="choices">${opts.map((o, i) => `<label><input type="radio" name="ac" value="${o}" id="ac${i}">${o}</label>`).join("")}</div>
    <p><button id="next">Next</button></p>`);
  const t0 = performance.now();
  await waitClick("next");
  const v = (document.querySelector("input[name=ac]:checked") || {}).value;
  addRow({ task: "attention_check", trial: n, n_presented: 1, n_correct: v === target ? 1 : 0,
    assistant_available: 0, rt_ms: Math.round(performance.now() - t0) });
}

async function digitSpan(task) {
  const backward = task === "digit_bwd";
  hideAssistant();
  el(`<h2>${backward ? "Backward" : "Forward"} digit span</h2>
    <p>Digits appear one at a time. Then type them ${backward ? "<strong>in reverse order</strong>" : "in the same order"}.</p>
    <p><button id="go">Begin</button></p>`);
  await waitClick("go");
  let len = backward ? 2 : 3, trial = 0;
  const maxLen = backward ? 9 : 10;
  while (len <= maxLen) {
    let fails = 0;
    for (let k = 0; k < 2; k++) {
      trial++;
      const seq = Array.from({ length: len }, () => 1 + Math.floor(Math.random() * 9));
      el(`<div class="big" id="d"></div>`);
      const d = document.getElementById("d");
      for (const x of seq) { d.textContent = x; await sleep(T.digit); d.textContent = ""; await sleep(T.gap); }
      el(`<label for="resp">Type the digits${backward ? " in reverse order" : ""}:</label>
        <input id="resp" inputmode="numeric" autocomplete="off"><p><button id="ok">OK</button></p>`);
      document.getElementById("resp").focus();
      const t0 = performance.now();
      await waitClick("ok");
      const resp = document.getElementById("resp").value.replace(/\D/g, "");
      const want = (backward ? [...seq].reverse() : seq).join("");
      const correct = resp === want ? 1 : 0;
      if (!correct) fails++;
      addRow({ task, trial, set_size: len, n_presented: 1, n_correct: correct,
        assistant_available: 0, rt_ms: Math.round(performance.now() - t0) });
    }
    if (fails === 2) break;
    len++;
  }
}

function scoreRecall(text, list) {
  const said = new Set(text.toLowerCase().split(/[^a-z]+/).filter(Boolean));
  return list.filter((w) => said.has(w)).length;
}

async function wordList(j) {
  const list = STIMULI[S.version].lists[j - 1];
  el(`<h2>Word list ${j} of 2</h2><p>Words appear one at a time. Try to remember them.
    You will be asked to recall them now and again tomorrow.</p><p><button id="go">Begin</button></p>`);
  await waitClick("go");
  showAssistant(["save_list", "memory_tip"]);
  el(`<div class="big" id="w"></div>`);
  const w = document.getElementById("w");
  for (const word of list) { w.textContent = word; await sleep(T.word); w.textContent = ""; await sleep(T.gap); }
  const used = S.usedThisBlock;
  hideAssistant();
  el(`<label for="rec">Type every word you remember from list ${j}, in any order:</label>
    <textarea id="rec"></textarea><p><button id="ok">Done</button></p>`);
  document.getElementById("rec").focus();
  const t0 = performance.now();
  await waitClick("ok");
  addRow({ task: "word_immediate", trial: j, n_presented: list.length,
    n_correct: scoreRecall(document.getElementById("rec").value, list),
    assistant_used: used, rt_ms: Math.round(performance.now() - t0) });
}

async function delayedRecall(j) {
  hideAssistant();
  const list = STIMULI[S.version].lists[j - 1];
  el(`<h2>Yesterday's list ${j}</h2><label for="rec">Type every word you remember from
    list ${j} of yesterday's session. No notes, no assistant.</label>
    <textarea id="rec"></textarea><p><button id="ok">Done</button></p>`);
  const t0 = performance.now();
  await waitClick("ok");
  addRow({ task: "word_delayed", trial: j, n_presented: list.length,
    n_correct: scoreRecall(document.getElementById("rec").value, list),
    assistant_available: 0, rt_ms: Math.round(performance.now() - t0) });
}

async function learningAndQuiz() {
  const st = STIMULI[S.version];
  showAssistant(["summarise", "explain"]);
  el(`<h2>Read this short passage</h2><p>${esc(st.passage)}</p><p><button id="ok">I have read it</button></p>`);
  await waitClick("ok");
  const used = S.usedThisBlock;
  hideAssistant();
  for (let i = 0; i < st.quiz.length; i++) {
    const it = st.quiz[i];
    el(`<h2>Question ${i + 1} of ${st.quiz.length}</h2><p>${esc(it.q)}</p>
      <div class="choices">${it.options.map((o, k) => `<label><input type="radio" name="q" value="${k}">${esc(o)}</label>`).join("")}</div>
      <p><button id="ok">Next</button></p>`);
    const t0 = performance.now();
    await waitClick("ok");
    const v = (document.querySelector("input[name=q]:checked") || {}).value;
    addRow({ task: "quiz", trial: i + 1, n_presented: 1, n_correct: Number(v) === it.answer ? 1 : 0,
      assistant_used: used, rt_ms: Math.round(performance.now() - t0) });
  }
}

async function effort() {
  el(`<h2>How much effort did you put into this session?</h2>
    <div class="choices">${[1, 2, 3, 4, 5, 6, 7].map((k) => `<label><input type="radio" name="e" value="${k}">${k}${k === 1 ? " (very little)" : k === 7 ? " (as much as I could)" : ""}</label>`).join("")}</div>
    <p><button id="ok">Next</button></p>`);
  await waitClick("ok");
  const v = (document.querySelector("input[name=e]:checked") || {}).value || "";
  for (const r of S.rows) if (r.phase === S.phase && r.effort === "") r.effort = v;
}

function toCSV(rows) {
  const q = (v) => (/[",\n]/.test(String(v)) ? `"${String(v).replace(/"/g, '""')}"` : String(v));
  return [COLUMNS.join(","), ...rows.map((r) => COLUMNS.map((c) => q(r[c] ?? "")).join(","))].join("\n") + "\n";
}

async function finish() {
  const csv = toCSV(S.rows);
  window.__exportCSV = csv;   // for automated checks in a browser
  const name = `PROTOTYPE_${S.pid}_week${S.week}.csv`;
  el(`<h2>Finished</h2><p>${S.rows.length} rows recorded.</p>
    <p><button id="dl">Download CSV</button>
    ${S.phase === "session" ? '<button id="delayed" class="secondary">Demo: continue to the 24-h delayed test now</button>' : ""}</p>
    <pre>${esc(csv)}</pre>`);
  document.getElementById("dl").onclick = () => {
    const a = document.createElement("a");
    a.href = URL.createObjectURL(new Blob([csv], { type: "text/csv" }));
    a.download = name;
    a.click();
  };
  if (S.phase === "session") {
    await waitClick("delayed");
    S.phase = "delayed24h";
    await runDelayed();
  }
}

async function runSession() {
  await attentionCheck(1);
  await digitSpan("digit_fwd");
  await digitSpan("digit_bwd");
  await wordList(1);
  await wordList(2);
  await learningAndQuiz();
  await attentionCheck(2);
  await effort();
  await finish();
}

async function runDelayed() {
  await delayedRecall(1);
  await delayedRecall(2);
  await effort();
  await finish();
}

(async function main() {
  await setup();
  if (S.phase === "session") await runSession();
  else await runDelayed();
})();
