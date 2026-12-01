// SQL practice: the question list (/sql/) and the LeetCode-style workspace (/sql/<slug>/).
const SOLVED_KEY = "sql-solved";
const solved = new Set(JSON.parse(localStorage.getItem(SOLVED_KEY) || "[]"));
const esc = (s) => String(s).replace(/[&<>"]/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" })[c]);
const V = new URL(import.meta.url).search;

// ---------- List page ----------
const list = document.getElementById("sqlList");
if (list) {
  const rows = [...list.querySelectorAll("[data-sql-id]")];
  rows.forEach((a) => { if (solved.has(a.dataset.sqlId)) a.classList.add("is-solved"); });
  const n = rows.filter((a) => solved.has(a.dataset.sqlId)).length;
  document.getElementById("sqlSolvedNote").textContent = `${n} of ${rows.length} solved`;
  document.querySelectorAll("[data-diff]").forEach((btn) => btn.addEventListener("click", () => {
    document.querySelectorAll("[data-diff]").forEach((b) => b.setAttribute("aria-pressed", String(b === btn)));
    rows.forEach((a) => { a.parentElement.hidden = btn.dataset.diff !== "all" && !a.querySelector(`.sql-${btn.dataset.diff.toLowerCase()}`); });
  }));
}

// ---------- Workspace ----------
const qEl = document.getElementById("sqlQ");
if (qEl) workspace(JSON.parse(qEl.textContent));

function tabs(tablist) {
  const btns = [...tablist.querySelectorAll('[role="tab"]')];
  const select = (b, focus) => {
    btns.forEach((x) => {
      const on = x === b;
      x.setAttribute("aria-selected", String(on));
      x.tabIndex = on ? 0 : -1;
      document.getElementById(x.getAttribute("aria-controls")).hidden = !on;
    });
    if (focus) b.focus();
  };
  btns.forEach((b, i) => {
    b.addEventListener("click", () => select(b));
    b.addEventListener("keydown", (e) => {
      const d = e.key === "ArrowRight" ? 1 : e.key === "ArrowLeft" ? -1 : 0;
      if (d) { e.preventDefault(); select(btns[(i + d + btns.length) % btns.length], true); }
    });
  });
  return (id) => select(document.getElementById(id));
}

function table(columns, rows) {
  const head = columns.map((c) => `<th scope="col">${esc(c)}</th>`).join("");
  const body = rows.length
    ? rows.map((r) => `<tr>${r.map((v) => `<td>${v === null ? "<i>NULL</i>" : esc(v)}</td>`).join("")}</tr>`).join("")
    : `<tr><td colspan="${columns.length || 1}" class="sql-empty">No rows</td></tr>`;
  return `<div class="sql-scroll"><table><thead><tr>${head}</tr></thead><tbody>${body}</tbody></table></div>`;
}
const inputTables = (tables) => tables.map((t) => `<p class="sqa-tname"><code>${esc(t.name)}</code></p>${table(t.columns.map((c) => c[0]), t.rows)}`).join("");

async function workspace(Q) {
  const out = document.getElementById("sqlOut");
  const runBtn = document.getElementById("sqlRun");
  const subBtn = document.getElementById("sqlSubmit");
  const engine = document.getElementById("sqlEngine");
  const CODE_KEY = `sql-code:${Q.id}`, SUBS_KEY = `sql-subs:${Q.id}`;
  const STARTER = "-- Write your PostgreSQL query below\n\n";
  const TIME_LIMIT = 8000;
  const showLeft = tabs(document.querySelector(".sqa-left .sqa-tabs"));
  const showConsole = tabs(document.querySelector(".sqa-console .sqa-tabs"));
  const markSolved = () => {
    document.getElementById("sqlSolved").hidden = !solved.has(Q.id);
    document.querySelectorAll("#sqlDrawerList [data-sql-id]").forEach((a) => a.classList.toggle("is-solved", solved.has(a.dataset.sqlId)));
    const all = document.querySelectorAll("#sqlDrawerList [data-sql-id]").length;
    document.getElementById("sqlDrawerSolved").textContent = `${[...solved].length} / ${all} solved`;
  };
  // --- problem list drawer (like LeetCode's)
  const drawer = document.getElementById("sqlDrawer");
  document.getElementById("sqlDrawerOpen").addEventListener("click", () => {
    drawer.showModal();
    const cur = drawer.querySelector('[aria-current="page"]');
    if (cur) { cur.scrollIntoView({ block: "center" }); cur.focus(); }
  });
  document.getElementById("sqlDrawerClose").addEventListener("click", () => drawer.close());
  drawer.addEventListener("click", (e) => { if (e.target === drawer) drawer.close(); });
  drawer.querySelectorAll("[data-dr]").forEach((btn) => btn.addEventListener("click", () => {
    drawer.querySelectorAll("[data-dr]").forEach((x) => x.setAttribute("aria-pressed", String(x === btn)));
    drawer.querySelectorAll("#sqlDrawerList li").forEach((li) => { li.hidden = btn.dataset.dr !== "all" && !li.querySelector(`.sql-${btn.dataset.dr.toLowerCase()}`); });
  }));
  markSolved();

  // --- resizable panes (sizes remembered on this device)
  const main = document.querySelector(".sqa");
  const right = document.querySelector(".sqa-right");
  const split = Object.assign({ left: 44, top: 58 }, JSON.parse(localStorage.getItem("sqa-split") || "{}"));
  const apply = () => { main.style.setProperty("--left", split.left + "%"); right.style.setProperty("--top", split.top + "%"); };
  apply();
  const clamp = (v, a, b) => Math.min(b, Math.max(a, v));
  function drag(gutter, axis) {
    const set = (v) => { split[axis === "x" ? "left" : "top"] = axis === "x" ? clamp(v, 25, 72) : clamp(v, 18, 85); apply(); localStorage.setItem("sqa-split", JSON.stringify(split)); };
    gutter.addEventListener("pointerdown", (e) => {
      e.preventDefault(); gutter.setPointerCapture(e.pointerId); document.body.classList.add("sqa-dragging", axis === "x" ? "is-x" : "is-y");
      const box = (axis === "x" ? main : right).getBoundingClientRect();
      const move = (ev) => set(axis === "x" ? ((ev.clientX - box.left) / box.width) * 100 : ((ev.clientY - box.top) / box.height) * 100);
      const up = () => { gutter.removeEventListener("pointermove", move); document.body.classList.remove("sqa-dragging", "is-x", "is-y"); };
      gutter.addEventListener("pointermove", move);
      gutter.addEventListener("pointerup", up, { once: true });
    });
    gutter.addEventListener("keydown", (e) => {
      const d = { ArrowLeft: -2, ArrowUp: -2, ArrowRight: 2, ArrowDown: 2 }[e.key];
      if (d) { e.preventDefault(); set(split[axis === "x" ? "left" : "top"] + d); }
    });
  }
  drag(document.getElementById("gutV"), "x");
  drag(document.getElementById("gutH"), "y");

  // --- editor (CodeMirror; a plain textarea if it can't load)
  const host = document.getElementById("sqlEditor");
  const saved = localStorage.getItem(CODE_KEY) || STARTER;
  let saveT;
  const onChange = (t) => { clearTimeout(saveT); saveT = setTimeout(() => localStorage.setItem(CODE_KEY, t), 300); };
  let ed;
  try {
    const { createEditor } = await import("./sql-editor.js" + V);
    ed = createEditor({ parent: host, doc: saved, schema: Q.complete, onChange, onRun: () => go(false), onSubmit: () => go(true) });
  } catch (e) {
    console.error(e);
    const ta = Object.assign(document.createElement("textarea"), { value: saved, className: "sqa-fallback", spellcheck: false });
    ta.setAttribute("aria-label", "SQL editor");
    ta.addEventListener("input", () => onChange(ta.value));
    ta.addEventListener("keydown", (e) => { if (e.key === "Enter" && (e.ctrlKey || e.metaKey)) { e.preventDefault(); go(false); } });
    host.append(ta);
    ed = { get: () => ta.value, set: (t) => { ta.value = t; }, focus: () => ta.focus() };
  }
  document.getElementById("sqlReset").addEventListener("click", () => { ed.set(STARTER); localStorage.removeItem(CODE_KEY); ed.focus(); });
  document.getElementById("sqlUseSol").addEventListener("click", () => {
    ed.set(document.querySelector("#p-sol .sql-code").textContent + "\n"); onChange(ed.get()); ed.focus();
  });

  // --- Postgres in a worker; restarted if a query runs too long
  let worker, ready = false, busy = false, pending = null, jobId = 0;
  const setButtons = () => { runBtn.disabled = subBtn.disabled = !ready || busy; };
  function startWorker() {
    ready = false; setButtons(); engine.textContent = "Loading Postgres…";
    worker = new Worker(new URL("sql-worker.js" + V, import.meta.url), { type: "module" });
    worker.onmessage = ({ data }) => {
      if (data.type === "ready") { ready = true; setButtons(); engine.textContent = `PostgreSQL ${data.version.split(" ")[0]} · runs in your browser`; }
      else if (data.type === "result" && pending && pending.id === data.id) { clearTimeout(pending.timer); const p = pending; pending = null; p.resolve(data); }
    };
    worker.onerror = (e) => { engine.textContent = "Postgres didn't load. Reload the page."; console.error(e); };
  }
  startWorker();
  const run = (cases, query) => new Promise((resolve) => {
    const id = ++jobId;
    const timer = setTimeout(() => { pending = null; worker.terminate(); startWorker(); resolve({ results: [{ got: { timeout: true } }] }); }, TIME_LIMIT);
    pending = { id, resolve, timer };
    worker.postMessage({ id, schema: Q.schema, cases, query, ordered: Q.ordered, tableNames: Q.tables.map((t) => t.name) });
  });

  // --- Run / Submit
  async function go(submit) {
    if (!ready || busy) return;
    const query = ed.get();
    showConsole("tab-res");
    if (!query.replace(/--.*$/gm, "").trim()) { out.innerHTML = '<p class="sqa-note">Write a query first.</p>'; return; }
    busy = true; setButtons();
    out.innerHTML = `<p class="sqa-pending">${submit ? "Judging…" : "Running…"}</p>`;
    const cases = [{ data: Q.sample, expected: Q.sampleExpected, tables: Q.tables, label: "Case 1" }]
      .concat(submit ? Q.tests.map((t, i) => ({ ...t, label: `Hidden test ${i + 1}` })) : []);
    const t0 = performance.now();
    const { results, inputs } = await run(cases.map(({ data, expected }) => ({ data, expected })), query);
    const ms = Math.round(performance.now() - t0);
    busy = false; setButtons();

    const i = results.length - 1, last = results[i], c = cases[i];
    const passed = results.filter((r) => r.verdict && r.verdict.ok).length;
    let status;
    if (last.got.timeout) {
      status = "Time Limit Exceeded";
      out.innerHTML = `<p class="sqa-verdict is-bad">${status}</p><p class="sqa-err">Your query ran longer than ${TIME_LIMIT / 1000} seconds and was stopped.</p>`;
    } else if (last.got.error) {
      status = "Runtime Error";
      out.innerHTML = `<p class="sqa-verdict is-bad">${status}</p><pre class="sqa-err">${esc(last.got.error)}</pre>`;
    } else if (!last.verdict.ok) {
      status = "Wrong Answer";
      const head = submit ? `<span class="sqa-sub">${passed} / ${cases.length} testcases passed</span>` : "";
      const which = submit && i > 0 ? `<p class="sqa-note">Failed on <b>${esc(c.label.toLowerCase())}</b>: ${esc(c.why)}.</p>` : "";
      out.innerHTML = `<p class="sqa-verdict is-bad">${status} ${head}</p>${which}<p class="sqa-note">${esc(last.verdict.reason)}</p>
<div class="sqa-io"><p class="sqa-label">Input</p>${inputs ? inputs.map((t) => `<p class="sqa-tname"><code>${esc(t.name)}</code></p>${table(t.columns, t.rows)}`).join("") : inputTables(c.tables)}<p class="sqa-label">Output</p>${table(last.got.columns, last.got.rows)}<p class="sqa-label">Expected</p>${table(c.expected.columns, c.expected.rows)}</div>`;
    } else if (!submit) {
      status = "Accepted";
      out.innerHTML = `<p class="sqa-verdict is-ok">${status} <span class="sqa-sub">Runtime: ${ms} ms</span></p><div class="sqa-cases"><span class="sqa-case is-on is-ok">✓ Case 1</span></div>
<div class="sqa-io"><p class="sqa-label">Output</p>${table(last.got.columns, last.got.rows)}<p class="sqa-label">Expected</p>${table(c.expected.columns, c.expected.rows)}</div>
<p class="sqa-note">The sample passed. Submit to run the ${cases.length === 1 ? Q.tests.length : cases.length - 1} hidden test cases too.</p>`;
    } else {
      status = "Accepted";
      solved.add(Q.id); localStorage.setItem(SOLVED_KEY, JSON.stringify([...solved])); markSolved();
      const next = document.querySelector(".sql-next");
      out.innerHTML = `<p class="sqa-verdict is-ok">${status} <span class="sqa-sub">${cases.length} / ${cases.length} testcases passed · ${ms} ms</span></p>
<ul class="sqa-testlist">${cases.map((k) => `<li>✓ ${esc(k.label)}${k.why ? ` <span>· ${esc(k.why)}</span>` : ""}</li>`).join("")}</ul>
<p class="sqa-note">Now compare with the Solution tab and its common mistake.${next ? ` Or try the <a href="${next.getAttribute("href")}">next question</a>.` : ""}</p>`;
    }
    if (submit) {
      const subs = JSON.parse(localStorage.getItem(SUBS_KEY) || "[]");
      subs.unshift({ t: Date.now(), status, passed, total: cases.length, ms, code: query });
      localStorage.setItem(SUBS_KEY, JSON.stringify(subs.slice(0, 20)));
      renderSubs();
    }
  }
  runBtn.addEventListener("click", () => go(false));
  subBtn.addEventListener("click", () => go(true));

  // --- Submissions tab
  const subsEl = document.getElementById("sqlSubs");
  function renderSubs() {
    const subs = JSON.parse(localStorage.getItem(SUBS_KEY) || "[]");
    subsEl.innerHTML = subs.length ? subs.map((s, i) => `<li><span class="${s.status === "Accepted" ? "is-ok" : "is-bad"}">${esc(s.status)}</span>
<span class="sqa-note">${new Date(s.t).toLocaleString(undefined, { dateStyle: "medium", timeStyle: "short" })} · ${s.passed}/${s.total} passed</span>
<button type="button" class="sqa-ghost" data-load="${i}">Load code</button></li>`).join("") : '<li class="sqa-note">No submissions yet.</li>';
  }
  subsEl.addEventListener("click", (e) => {
    const b = e.target.closest("[data-load]"); if (!b) return;
    const s = JSON.parse(localStorage.getItem(SUBS_KEY) || "[]")[+b.dataset.load];
    if (s) { ed.set(s.code); onChange(s.code); ed.focus(); }
  });
  renderSubs();
}
