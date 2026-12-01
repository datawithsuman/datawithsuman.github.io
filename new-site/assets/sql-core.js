// SQL practice core: runs a query on fresh tables and compares results.
// Shared by the browser worker (sql-worker.js) and the build script (sql_practice/make_questions.mjs),
// so the expected answers and the learner's answers are produced and compared the same way.

// Return every value as Postgres prints it (text), so dates and numbers never shift with time zones or float parsing.
const TEXT = (v) => v;
export const TEXT_PARSERS = {
  16: TEXT, 20: TEXT, 21: TEXT, 23: TEXT, 26: TEXT, 700: TEXT, 701: TEXT, 1700: TEXT,
  1082: TEXT, 1083: TEXT, 1114: TEXT, 1184: TEXT, 1186: TEXT, 114: TEXT, 3802: TEXT,
};

const MAX_ROWS = 500;

// Fresh schema per run: setup tables, then the query. Returns {columns, rows} or {error}.
export async function runCase(db, setupSql, query) {
  await db.exec("RESET ALL; DROP SCHEMA IF EXISTS practice CASCADE; CREATE SCHEMA practice; SET search_path TO practice;");
  await db.exec(setupSql);
  let results;
  try {
    results = await db.exec(query, { rowMode: "array", parsers: TEXT_PARSERS });
  } catch (e) {
    return { error: e.message || String(e) };
  }
  const withCols = results.filter((r) => r.fields && r.fields.length);
  if (!withCols.length) return { error: "Your SQL ran, but it didn't return any rows to check. End with a SELECT." };
  const last = withCols[withCols.length - 1];
  const rows = last.rows.slice(0, MAX_ROWS).map((r) => r.map((v) => (v === null || v === undefined ? null : String(v))));
  return { columns: last.fields.map((f) => f.name), rows, truncated: last.rows.length > MAX_ROWS };
}

const NUM = /^-?\d+(\.\d+)?([eE][+-]?\d+)?$/;
function sameCell(a, b) {
  if (a === null || b === null) return a === b;
  if (NUM.test(a) && NUM.test(b)) return Math.abs(Number(a) - Number(b)) < 1e-6;
  return a === b;
}

// Compare a learner's result with the expected one. Column names are not checked (like LeetCode); count and order are.
export function compare(got, exp, ordered = true) {
  if (got.columns.length !== exp.columns.length)
    return { ok: false, reason: `Expected ${exp.columns.length} column${exp.columns.length === 1 ? "" : "s"}, got ${got.columns.length}.` };
  if (got.rows.length !== exp.rows.length)
    return { ok: false, reason: `Expected ${exp.rows.length} row${exp.rows.length === 1 ? "" : "s"}, got ${got.rows.length}.` };
  const key = (r) => JSON.stringify(r.map((v) => (v !== null && NUM.test(v) ? String(Number(v)) : v)));
  const g = ordered ? got.rows : [...got.rows].sort((x, y) => key(x).localeCompare(key(y)));
  const e = ordered ? exp.rows : [...exp.rows].sort((x, y) => key(x).localeCompare(key(y)));
  for (let i = 0; i < e.length; i++) {
    for (let j = 0; j < e[i].length; j++) {
      if (!sameCell(g[i][j], e[i][j]))
        return { ok: false, reason: `Row ${i + 1} differs${ordered ? " (order matters here)" : ""}.`, row: i };
    }
  }
  return { ok: true };
}
