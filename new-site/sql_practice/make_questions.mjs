// Builds sql_practice/questions.json for the site (build.py reads it; the site itself never needs Node).
//   cd new-site/sql_practice && npm install && node make_questions.mjs
// For every question it: checks the reference solution returns the hand-written sample answer,
// computes the expected answer for each hidden test from that solution, and snapshots the sample tables.
import { PGlite } from "@electric-sql/pglite";
import { execFileSync } from "node:child_process";
import fs from "node:fs";
import { runCase, compare } from "../assets/sql-core.js";
import { GENS, helpers } from "./gens.mjs";

// Generated hidden tests per question (on top of the hand-written edge cases), LeetCode-style.
const N_GEN = 12;
const SIZES = [5, 8, 10, 12, 15, 20, 25, 30, 40, 60, 90, 150];
function mulberry32(a) { return () => { a |= 0; a = (a + 0x6d2b79f5) | 0; let t = Math.imul(a ^ (a >>> 15), 1 | a); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }; }
const hash = (str) => [...str].reduce((h, c) => (Math.imul(h, 31) + c.charCodeAt(0)) | 0, 7);
const lit = (v) => (v === null ? "NULL" : typeof v === "boolean" ? (v ? "TRUE" : "FALSE") : typeof v === "number" ? String(v) : `'${String(v).replace(/'/g, "''")}'`);
const render = (data, order = (r) => r) => Object.entries(data).filter(([, rows]) => rows.length)
  .map(([t, rows]) => `INSERT INTO ${t} VALUES\n  ` + order(rows).map((r) => `(${r.map(lit).join(", ")})`).join(",\n  ") + ";").join("\n");

const SETS = [["easy", "EASY", "tests_easy", "Easy"], ["medium", "MEDIUM", "tests_medium", "Medium"], ["hard", "HARD", "tests_hard", "Hard"], ["bank", "BANK_MEDIUM", "tests_bank", "Medium"], ["bank", "BANK_HARD", "tests_bank", "Hard"]];
const py = SETS.map(([mod, name, tmod, diff]) => `import ${mod}, ${tmod}; out += [dict(q, difficulty='${diff}', tests=${tmod}.TESTS.get(q['id'], [])) for q in ${mod}.${name}]`).join("\n");
const raw = execFileSync("python3", ["-c", `import json\nout = []\n${py}\nprint(json.dumps(out))`], { cwd: new URL(".", import.meta.url).pathname });
const questions = JSON.parse(raw);

const SHORT = { "timestamp without time zone": "timestamp", "character varying": "varchar", "double precision": "float" };
const db = new PGlite();
const out = [];
let failed = 0;

for (const q of questions) {
  const schema = (q.setup.match(/CREATE TABLE[\s\S]*?\);/g) || []).join("\n");
  const sampleData = q.setup.replace(/CREATE TABLE[\s\S]*?\);/g, "").trim();
  const tableNames = [...schema.matchAll(/CREATE TABLE (\w+)/g)].map((m) => m[1]);

  // 1. The reference solution must reproduce the hand-written sample answer.
  //    Questions without one get it computed here and printed for review.
  const got = await runCase(db, schema + "\n" + sampleData, q.solution);
  if (!q.expected) {
    if (got.error) { failed++; console.log(`${q.id} SOLUTION ERROR: ${got.error}`); continue; }
    q.columns = got.columns; q.expected = got.rows;
    console.log(`${q.id} SAMPLE (review) ${JSON.stringify(got.columns)} ${JSON.stringify(got.rows)}`);
  }
  const exp = { columns: q.columns, rows: q.expected.map((r) => r.map((v) => (v === null ? null : String(v)))) };
  const check = got.error ? { ok: false, reason: got.error } : compare(got, exp);
  if (!check.ok || JSON.stringify(got.columns) !== JSON.stringify(q.columns)) {
    failed++;
    console.log(`${q.id} SAMPLE FAIL: ${check.reason || "column names"}\n  got ${JSON.stringify(got)}`);
    continue;
  }

  // 2. Snapshot the tables (column types + rows) so pages can show inputs as tables.
  async function snapshot(data) {
    const tables = [];
    for (const t of tableNames) {
      const rows = await runCase(db, schema + "\n" + data, `SELECT * FROM ${t}`);
      const cols = await db.query(`SELECT column_name, data_type FROM information_schema.columns WHERE table_schema = 'practice' AND table_name = $1 ORDER BY ordinal_position`, [t]);
      tables.push({ name: t, columns: cols.rows.map((c) => [c.column_name, SHORT[c.data_type] || c.data_type]), rows: rows.rows });
    }
    return tables;
  }
  const tables = await snapshot(sampleData);

  // 3. Expected answers for the hidden tests, from the checked solution.
  const tests = [];
  for (const t of q.tests) {
    const r = await runCase(db, schema + "\n" + t.data.trim(), q.solution);
    if (r.error) { failed++; console.log(`${q.id} TEST ERROR (${t.why}): ${r.error}`); continue; }
    tests.push({ why: t.why, data: t.data.trim(), expected: { columns: r.columns, rows: r.rows } });
  }

  // 4. Generated tests: random data of growing size. Each dataset is also run with its rows inserted in two
  //    other orders; if the answer changes, the task's ordering is ambiguous for it and the dataset is redrawn.
  const gen = GENS[q.id];
  if (!gen) { failed++; console.log(`${q.id} has no generator`); continue; }
  const seen = new Set(tests.map((t) => t.data));
  let made = 0, redrawn = 0;
  for (let k = 0; k < N_GEN; k++) {
    let ok = false;
    for (let attempt = 0; attempt < 60 && !ok; attempt++) {
      const h = helpers(mulberry32(hash(q.id) + k * 7919 + attempt * 104729));
      const data = gen(h, SIZES[k]);
      const a = render(data);
      if (seen.has(a)) continue;
      const ra = await runCase(db, schema + "\n" + a, q.solution);
      if (ra.error) { failed++; console.log(`${q.id} GEN ERROR: ${ra.error}\n${a.slice(0, 400)}`); break; }
      const rb = await runCase(db, schema + "\n" + render(data, (r) => h.shuffle(r)), q.solution);
      const rc = await runCase(db, schema + "\n" + render(data, (r) => [...r].reverse()), q.solution);
      if (JSON.stringify(ra.rows) !== JSON.stringify(rb.rows) || JSON.stringify(ra.rows) !== JSON.stringify(rc.rows)) { redrawn++; continue; }
      if (!ra.rows.length && attempt < 15) continue; // prefer datasets with a non-empty answer
      const nrows = Object.values(data).reduce((s, r) => s + r.length, 0);
      tests.push({ why: `random data, ${nrows} rows`, data: a, expected: { columns: ra.columns, rows: ra.rows } });
      seen.add(a); ok = true; made++;
    }
  }
  if (made < N_GEN) console.log(`${q.id} WARNING: only ${made}/${N_GEN} generated tests`);

  const { based_on, setup, expected, columns, ...pub } = q; // based_on stays internal
  out.push({ ...pub, schema, sample: sampleData, tables, sampleExpected: exp, tests });
  console.log(`${q.id} ok (${tests.length} hidden tests: ${tests.length - made} hand-written + ${made} generated; ${redrawn} ambiguous draws redrawn)`);
}

await db.close();
if (failed) { console.log(`\n${failed} problem(s), questions.json NOT written.`); process.exit(1); }
fs.writeFileSync(new URL("questions.json", import.meta.url), JSON.stringify(out, null, 1) + "\n");
console.log(`\nWrote questions.json: ${out.length} questions.`);
