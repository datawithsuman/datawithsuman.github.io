// Runs PostgreSQL (PGlite, WebAssembly) off the main thread, so a slow query can be stopped
// by terminating this worker without freezing the page.
const V = new URL(import.meta.url).search;
const { PGlite } = await import("https://cdn.jsdelivr.net/npm/@electric-sql/pglite@0.6.1/dist/index.js");
const { runCase, compare } = await import("./sql-core.js" + V);

const db = new PGlite();
await db.waitReady;
const ver = await db.query("SHOW server_version");
postMessage({ type: "ready", version: ver.rows[0].server_version });

// One job at a time: {id, schema, cases: [{data, expected?}], query, ordered}
let queue = Promise.resolve();
onmessage = ({ data: job }) => {
  queue = queue.then(async () => {
    const results = [];
    for (const c of job.cases) {
      const got = await runCase(db, job.schema + "\n" + c.data, job.query);
      const verdict = got.error || !c.expected ? null : compare(got, c.expected, job.ordered);
      results.push({ got, verdict });
      if (got.error || (verdict && !verdict.ok)) break; // stop at the first failure, like LeetCode
    }
    // On a wrong answer, read back that test's input tables so the page can show them.
    let inputs = null;
    const last = results[results.length - 1];
    if (last.verdict && !last.verdict.ok && job.tableNames) {
      const data = job.cases[results.length - 1].data;
      inputs = [];
      for (const t of job.tableNames) {
        const r = await runCase(db, job.schema + "\n" + data, `SELECT * FROM ${t}`);
        inputs.push({ name: t, columns: r.columns || [], rows: r.rows || [] });
      }
    }
    postMessage({ type: "result", id: job.id, results, inputs });
  });
};
