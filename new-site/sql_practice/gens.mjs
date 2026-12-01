// Random test-data generators, one per question (like a judge's larger hidden cases).
// gen(h, n) returns { table: [rowArray, ...] } for the question's tables; n = rough size.
// make_questions.mjs seeds them, renders INSERTs, and computes expected answers from the solution.

export function helpers(rng) {
  const int = (a, b) => a + Math.floor(rng() * (b - a + 1));
  const pick = (arr) => arr[Math.floor(rng() * arr.length)];
  const chance = (p) => rng() < p;
  const shuffle = (arr) => { const a = [...arr]; for (let i = a.length - 1; i > 0; i--) { const j = Math.floor(rng() * (i + 1)); [a[i], a[j]] = [a[j], a[i]]; } return a; };
  const day = (start, offset) => { const d = new Date(start + "T00:00:00Z"); d.setUTCDate(d.getUTCDate() + offset); return d.toISOString().slice(0, 10); };
  const date = (start, span) => day(start, int(0, span - 1));
  const pad = (x) => String(x).padStart(2, "0");
  const time = () => `${pad(int(0, 23))}:${pad(int(0, 59))}:${pad(int(0, 59))}`;
  const ts = (start, span) => `${date(start, span)} ${time()}`;
  const money = (a, b) => (int(a * 100, b * 100) / 100).toFixed(2);
  const uniq = (n, f) => { const s = new Set(); let guard = 0; while (s.size < n && guard++ < n * 50) s.add(f()); return [...s]; };
  return { rng, int, pick, chance, shuffle, day, date, ts, money, uniq, pad };
}

const SKILLS = ["Python", "PyTorch", "SQL", "Docker", "Rust", "TensorFlow", "Spark"];
const NAMES = ["Asha", "Ben", "Chen", "Dara", "Eli", "Femi", "Gita", "Hugo", "Ines", "Jo", "Kai", "Lin", "Mo", "Nia", "Omar", "Priya", "Ravi", "Sara", "Tomas", "Uma"];

export const GENS = {
  E1: (h, n) => {
    const ids = h.shuffle([...Array(n * 3).keys()].map((i) => i + 1)).slice(0, n);
    const models = ids.map((id) => [id, `model-${id}`, h.pick([1, 3, 7, 8, 13, 34, 70])]);
    const cards = []; let c = 1;
    for (const id of ids) if (h.chance(0.6)) cards.push([c++, id, h.pick(["MIT", "Apache-2.0", "CC-BY-4.0", "Llama-3"]), h.int(2022, 2026)]);
    for (let k = 0; k < h.int(0, 3); k++) cards.push([c++, n * 3 + 1 + k, "MIT", 2025]);
    return { models, model_cards: cards };
  },
  E2: (h, n) => ({ runs: [...Array(n)].map((_, i) => [i + 1, `run-${i + 1}`, (h.int(500, 990) / 1000).toFixed(3), i === 0 || h.chance(0.1) ? null : h.int(1, i)]) }),
  E3: (h, n) => {
    const pool = [...Array(Math.max(3, Math.floor(n / 3)))].map((_, i) => h.pick(["Summarise", "Explain", "Translate", "Classify", "Define"]) + ` item ${i}`);
    return { eval_prompts: [...Array(n)].map((_, i) => [i + 1, h.chance(0.1) ? h.pick(pool).toLowerCase() : h.pick(pool)]) };
  },
  E4: (h, n) => {
    const users = [...Array(n)].map((_, i) => [i + 1, `user${i + 1}@example.com`, h.date("2026-01-01", 200)]);
    const calls = [...Array(h.int(0, n * 2))].map((_, i) => [i + 1, h.chance(0.1) ? n + h.int(1, 5) : h.int(1, n), h.ts("2026-01-01", 300), h.int(1, 5000)]);
    return { api_users: users, api_calls: calls };
  },
  E5: (h, n) => {
    const days = h.shuffle([...Array(n * 2).keys()]).slice(0, n);
    return { daily_latency: days.map((d) => [h.day("2025-12-15", d), h.int(300, 600)]) };
  },
  E6: (h, n) => {
    const edges = ["2026-11-01 00:00:00", "2026-11-30 23:59:59", "2026-10-31 23:59:59", "2026-12-01 00:00:00"];
    return { chat_sessions: [...Array(n)].map((_, i) => [i + 1, h.int(1, Math.max(2, Math.floor(n / 3))), h.chance(0.1) ? h.pick(edges) : h.ts("2026-10-20", 50)]) };
  },
  E7: (h, n) => {
    const rows = [];
    for (let c = 1; c <= Math.max(2, Math.floor(n / 2)); c++) for (const s of SKILLS) if (h.chance(s === "Python" || s === "SQL" || s === "PyTorch" ? 0.7 : 0.3)) { rows.push([c, s]); if (h.chance(0.15)) rows.push([c, s]); }
    return { candidate_skills: h.shuffle(rows) };
  },
  E8: (h, n) => {
    const k = Math.max(2, Math.floor(n / 2));
    return { datasets: [...Array(k)].map((_, i) => [i + 1, `dataset-${i + 1}`]), training_runs: [...Array(n)].map((_, i) => [i + 1, h.chance(0.2) ? null : h.int(1, k)]) };
  },
  E9: (h, n) => {
    const rows = []; let id = 1;
    for (let i = 0; i < n; i++) {
      const f = h.pick(["autocomplete", "smart-reply", "summarise", "code-fix"]);
      const t = h.chance(0.05) ? h.pick(["2026-01-01 00:00:00", "2026-12-31 23:59:59", "2025-12-31 23:59:59", "2027-01-01 00:00:00"]) : h.ts("2025-11-01", 480);
      rows.push([id++, f, "shown", t]);
      if (h.chance(0.4)) rows.push([id++, f, "accepted", t]);
    }
    return { suggestion_events: rows };
  },
  E10: (h, n) => ({ deployments: [...Array(n)].map((_, i) => [i + 1, h.pick(["search-api", "embedder", "reranker", "gateway"]), h.ts("2025-10-01", 500)]) }),

  M1: (h, n) => {
    const prices = [...Array(Math.max(2, Math.floor(n / 2)))].map(() => h.money(1, 9));
    return { gpu_offers: [...Array(n)].map((_, i) => [i + 1, `provider-${h.int(1, 9)}`, h.pick(["H100", "H100", "A100", "L4"]), h.pick(prices)]) };
  },
  M2: (h, n) => {
    const rows = [];
    for (const b of h.shuffle(["mmlu", "gsm8k", "humaneval", "arc", "hellaswag"]).slice(0, h.int(1, 4))) {
      const scores = [...Array(h.int(1, 6))].map(() => (h.int(400, 990) / 10).toFixed(1));
      for (let m = 0; m < h.int(1, n); m++) rows.push([`model-${m}`, b, h.pick(scores)]);
    }
    return { leaderboard: rows };
  },
  M3: (h, n) => {
    const scores = [...Array(Math.max(1, Math.floor(n / 2)))].map(() => (h.int(300, 1000) / 10).toFixed(1));
    return { hackathon_scores: [...Array(n)].map((_, i) => [`team-${String(i + 1).padStart(3, "0")}`, h.pick(scores)]) };
  },
  M4: (h, n) => {
    const rows = []; let id = 0, tool = "search";
    for (let i = 0; i < n; i++) { id += h.chance(0.2) ? h.int(2, 4) : 1; if (h.chance(0.45)) tool = h.pick(["search", "calculator", "browser", "python"]); rows.push([id, tool]); }
    return { agent_steps: rows };
  },
  M5: (h, n) => {
    const k = h.int(1, 5);
    const teams = [...Array(k)].map((_, i) => [i + 1, ["vision", "nlp", "speech", "search", "ranking"][i]]);
    const accs = [...Array(4)].map(() => (h.int(700, 990) / 1000).toFixed(3));
    return { teams, models: [...Array(n)].map((_, i) => [i + 1, `model-${String(i + 1).padStart(3, "0")}`, h.int(1, k + 1), h.pick(accs)]) };
  },
  M6: (h, n) => {
    const rows = [];
    for (let u = 1; u <= Math.max(1, Math.floor(n / 3)); u++) {
      let d = h.int(0, 20); rows.push([u, h.day("2026-11-01", d)]);
      for (let k = 0; k < h.int(0, 4); k++) { d += h.pick([0, 1, 1, 2, 5]); rows.push([u, h.day("2026-11-01", d)]); }
    }
    return { app_logins: h.shuffle(rows) };
  },
  M7: (h, n) => ({ engineers: [...Array(n)].map((_, i) => [i + 1, h.pick(NAMES.slice(0, 8)), i < 3 || h.chance(0.15) ? null : h.int(1, Math.min(i, 6))]) }),
  M8: (h, n) => {
    const k = Math.max(3, Math.floor(n / 2)), seen = new Set(), rows = [];
    for (let t = 0; t < n * 4 && rows.length < n; t++) {
      const a = h.int(1, k), b = h.int(1, k), key = [Math.min(a, b), Math.max(a, b)].join();
      if (a !== b && !seen.has(key)) { seen.add(key); rows.push([a, b, h.date("2026-01-01", 200)]); }
    }
    return { collaborations: rows };
  },
  M9: (h, n) => ({ checkpoints: h.shuffle([...Array(n)].map((_, i) => [i + 1, i === 0 || h.chance(0.05) ? null : h.int(1, i)])) }),
  M10: (h, n) => ({ talk_slots: [...Array(n)].map((_, i) => [i + 1, `${h.pick(NAMES)}-${i + 1}`]) }),
  M11: (h, n) => {
    const cat = ["m-small", "m-medium", "m-large", "m-vision", "m-audio"].slice(0, h.int(1, 5));
    const rows = [];
    for (let u = 1; u <= Math.max(2, Math.floor(n / 3)); u++) for (const m of [...cat, "old-xl", "old-base"]) if (h.chance(m.startsWith("old") ? 0.3 : 0.75)) { rows.push([u, m]); if (h.chance(0.2)) rows.push([u, m]); }
    return { catalogue: cat.map((m) => [m]), usage_log: h.shuffle(rows) };
  },
  M12: (h, n) => {
    const rows = [];
    for (const m of ["alpha", "beta", "gamma", "delta", "eps", "zeta"].slice(0, h.int(1, 6))) {
      const offs = h.shuffle([...Array(120).keys()]).slice(0, h.int(1, Math.max(1, Math.floor(n / 3))));
      for (const o of offs) rows.push([m, h.int(1, 20), h.day("2026-06-17", o)]);
    }
    return { price_changes: h.shuffle(rows) };
  },
  M13: (h, n) => ({ support_chats: h.uniq(n, () => h.ts("2026-11-01", 30)).map((t, i) => [i + 1, h.int(1, Math.max(2, Math.floor(n / 2))), t, h.pick([1, 2, 4, 5, 5, 6, 12, 30, 90])]) }),
  M14: (h, n) => ({ invoices: [...Array(n)].map((_, i) => [i + 1, h.pick(["eu", "us", "apac"]), h.pick(["paid", "paid", "failed"]), h.int(5, 500), h.date("2026-10-15", 120)]) }),
  M15: (h, n) => { const ids = h.shuffle([...Array(n)].map((_, i) => i + 100)); return { retrieved_chunks: h.shuffle([...Array(n)].map((_, i) => [ids[i], `doc-${h.int(1, 40)}.md#${i + 1}`, i + 1, h.int(50, 1500)])) }; },
  M16: (h, n) => {
    const rows = [];
    for (let d = 0; d < Math.max(7, n); d++) for (const t of h.shuffle(["vision", "nlp", "speech"]).slice(0, h.int(1, 3))) rows.push([h.day("2026-09-01", d), t, h.int(10, 300)]);
    return { gpu_spend: h.shuffle(rows) };
  },
  M17: (h, n) => {
    const users = h.shuffle(["maya", "arun", "zoe", "li", "omar", "nina", "ravi"]).slice(0, h.int(2, 7));
    const models = h.shuffle(["orca", "heron", "wren", "kite", "lark", "swift"]).slice(0, h.int(2, 6));
    const rows = [];
    for (const u of users) for (const m of models) if (h.chance(0.6)) rows.push([u, m, h.int(1, 5), h.date("2026-01-01", 90)]);
    if (!rows.length) rows.push([users[0], models[0], 3, "2026-02-10"]);
    return { model_ratings: rows };
  },
  M18: (h, n) => ({ requests: [...Array(h.int(0, n))].map((_, i) => [i + 1, h.chance(0.15) ? h.pick([999, 1000, 8000, 8001]) : h.int(1, 20000)]) }),
  M19: (h, n) => {
    const k = Math.max(1, Math.floor(n / 3));
    return {
      console_users: [...Array(k)].map((_, i) => [i + 1, `u${i + 1}@example.com`]),
      otp_attempts: [...Array(n)].map(() => [h.chance(0.1) ? k + 5 : h.int(1, k), h.ts("2026-10-01", 30), h.pick(["verified", "verified", "expired"])]),
    };
  },
  M20: (h, n) => ({ top_ups: h.uniq(n, () => h.ts("2026-04-01", 120)).map((t) => [h.int(1, Math.max(2, Math.floor(n / 3))), h.pick([5, 10, 20, 25, 50, 100]), t]) }),
  M21: (h, n) => {
    const k = Math.max(2, Math.floor(n / 3));
    return {
      user_plans: [...Array(k)].map((_, i) => [i + 1, h.pick(["free", "pro", "team", "enterprise"])]),
      mode_minutes: [...Array(n)].map(() => [h.int(1, k), h.pick(["chat", "code", "search"]), h.int(1, 120)]),
    };
  },
  M22: (h, n) => {
    const rows = [];
    for (let u = 1; u <= h.int(1, 4); u++) for (const d of h.shuffle([...Array(20).keys()]).slice(0, h.int(1, Math.max(1, Math.floor(n / 2))))) rows.push([u, h.day("2026-06-01", d), h.int(100, 5000)]);
    return { daily_tokens: h.shuffle(rows) };
  },
  M23: (h, n) => {
    const plugins = { coding: ["linter-pro", "test-gen", "doc-bot", "refactor-ai"], data: ["sql-helper", "chart-ai", "csv-clean"], voice: ["tts-max", "dub-it"] };
    return { plugin_sales: [...Array(n)].map(() => { const c = h.pick(Object.keys(plugins)); return [c, h.pick(plugins[c]), h.int(5, 300), h.date("2025-10-01", 500)]; }) };
  },
  M24: (h, n) => {
    const k = Math.max(1, Math.floor(n / 2));
    const ev = [];
    for (let i = 1; i <= k; i++) for (let e = 0; e < h.int(0, 3); e++) ev.push([i, h.pick(["accepted", "bounced", "accepted"]), h.ts("2026-09-01", 20)]);
    return { invites: [...Array(k)].map((_, i) => [i + 1, `p${i + 1}@example.com`, h.date("2026-09-01", 10)]), invite_events: ev };
  },
  M25: (h, n) => {
    const hist = [], seen = new Set();
    for (let t = 0; t < n; t++) { const u = h.int(1, 4), tp = h.int(10, 14); if (!seen.has(u + "," + tp)) { seen.add(u + "," + tp); hist.push([u, tp, h.int(1, 30)]); } }
    const week = [...Array(n)].map(() => [h.int(1, 5), h.int(10, 14), h.chance(0.1) ? h.pick(["2026-08-04 23:59:59", "2026-08-05 00:00:00"]) : h.ts("2026-08-01", 7)]);
    return { usage_history: hist, usage_this_week: week };
  },
  M26: (h, n) => ({ gpu_temps: h.uniq(n, () => h.ts("2026-07-01", Math.max(1, Math.floor(n / 4)))).map((t, i) => [i + 1, t, h.int(40, 90)]) }),
  M27: (h, n) => {
    const rows = [];
    for (const p of ["voice-api", "vision-api", "rerank-api", "ocr-api", "embed-api"].slice(0, h.int(1, 5)))
      for (const m of h.shuffle([...Array(12).keys()]).slice(0, h.int(1, 6))) rows.push([p, `2026-${String(m + 1).padStart(2, "0")}-01`, h.int(50, 2000)]);
    return { monthly_signups: h.shuffle(rows) };
  },
  M28: (h, n) => ({ commits: [...Array(n)].map((_, i) => [i + 1, h.int(1, Math.max(2, Math.floor(n / 4))), h.ts("2026-03-25", 14)]) }),
  M29: (h, n) => ({ eval_runs: [...Array(n)].map((_, i) => [i + 1, h.int(1, Math.max(2, Math.floor(n / 3))), h.ts("2026-09-28", 8)]) }),
  M30: (h, n) => {
    const k = Math.max(3, Math.floor(n / 3)), seen = new Set(), fr = [], fo = [];
    for (let t = 0; t < n; t++) { const a = h.int(1, k), b = h.int(1, k), key = [Math.min(a, b), Math.max(a, b)].join(); if (a !== b && !seen.has(key)) { seen.add(key); fr.push([a, b], [b, a]); } }
    const repos = ["vllm", "dspy", "axolotl", "llama-recipes", "trl", "peft", "litgpt"];
    for (let u = 1; u <= k; u++) for (const r of repos) if (h.chance(0.3)) fo.push([u, r]);
    return { friends: h.shuffle(fr), follows: h.shuffle(fo) };
  },

  H1: (h, n) => {
    const k = h.int(1, 3), rates = [...Array(6)].map(() => h.int(15, 60));
    return { projects: [...Array(k)].map((_, i) => [i + 1, ["medical-ocr", "chat-safety", "code-review"][i]]), annotators: [...Array(n)].map((_, i) => [i + 1, `${NAMES[i % NAMES.length]}-${i + 1}`, h.int(1, k), h.pick(rates)]) };
  },
  H2: (h, n) => {
    const r = Math.max(2, Math.floor(n / 4)), accounts = [];
    for (let i = 1; i <= r; i++) accounts.push([i, h.chance(0.2), "renter"]);
    for (let i = 1; i <= r; i++) accounts.push([100 + i, h.chance(0.2), "host"]);
    return { accounts, bookings: [...Array(n)].map((_, i) => [i + 1, h.int(1, r), 100 + h.int(1, r), h.pick(["completed", "completed", "cancelled_by_renter", "cancelled_by_host"]), h.date("2026-09-29", 7)]) };
  },
  H3: (h, n) => {
    const rows = []; let id = 0, hot = false;
    for (let i = 0; i < n; i++) { id += h.chance(0.1) ? 2 : 1; if (h.chance(0.3)) hot = !hot; rows.push([id, `2026-11-11 ${h.pad(Math.floor(id / 60) % 24)}:${h.pad(id % 60)}:00`, hot ? h.int(1000, 3000) : h.int(100, 999)]); }
    return { traffic: rows };
  },
  H4: (h, n) => ({ user_actions: [...Array(n)].map((_, i) => [h.int(1, Math.max(2, Math.floor(n / 3))), i + 1, h.pick(["chat", "upload", "search"]), h.chance(0.08) ? h.pick(["2026-06-30 23:59:59", "2026-07-01 00:00:00", "2026-07-31 23:59:59", "2026-08-01 00:00:00"]) : h.ts("2026-05-15", 90)]) }),
  H5: (h, n) => {
    const rows = []; let id = 1;
    for (const p of ["embeddings", "vision", "tts", "rerank"].slice(0, h.int(1, 4))) {
      const y0 = h.int(2022, 2025), y1 = h.int(y0, 2026);
      for (let y = y0; y <= y1; y++) for (let k = 0; k < h.int(1, Math.max(1, Math.floor(n / 6))); k++) rows.push([id++, p, h.int(10, 2000), h.date(`${y}-01-01`, 365)]);
    }
    return { api_spend: rows };
  },
  H6: (h, n) => ({ prompt_freq: h.uniq(Math.max(1, Math.floor(n / 4)), () => h.int(1, 60)).map((v) => [v, h.int(1, 30)]) }),
  H7: (h, n) => {
    const ids = h.shuffle([...Array(n).keys()].map((i) => `u${String(i + 1).padStart(3, "0")}`));
    const subs = ids.slice(0, Math.floor(n * 0.7)).map((u) => [u, h.pick(["NEW", "EXISTING", "CHURN", "RESURRECT"])]);
    const pays = ids.filter(() => h.chance(0.5)).map((u) => [u, h.int(5, 50)]);
    return { subscribers: subs, payments_today: pays };
  },
  H8: (h, n) => ({ api_calls: [...Array(n)].map((_, i) => [i + 1, h.pick(["k1", "k2"]), h.pick(["/embed", "/chat"]), h.pick(["aa", "bb"]), `2026-09-09 ${h.pad(h.int(10, 13))}:${h.pad(h.int(0, 59))}:${h.pick(["00", "00", "30", "01"])}`]) }),
  H9: (h, n) => {
    const rows = [];
    for (let node = 1; node <= h.int(1, 4); node++) {
      let t = new Date("2026-08-01T00:00:00Z").getTime() + h.int(0, 600) * 60000;
      for (let k = 0; k < h.int(1, Math.max(1, Math.floor(n / 4))); k++) {
        const fmt = (ms) => new Date(ms).toISOString().slice(0, 19).replace("T", " ");
        rows.push([node, "start", fmt(t)]); t += h.int(10, 1500) * 60000;
        rows.push([node, "stop", fmt(t)]); t += h.int(5, 600) * 60000;
      }
    }
    return { node_events: h.shuffle(rows) };
  },
  H10: (h, n) => ({ staff: h.shuffle([...Array(n)].map((_, i) => [i + 1, `${NAMES[i % NAMES.length]}-${i + 1}`, i === 0 ? null : h.int(1, Math.max(1, Math.min(i, Math.ceil(n / 3))))])) }),
};

const fmtTs = (ms) => new Date(ms).toISOString().slice(0, 19).replace("T", " ");
const STEP = (h, startIso, n, maxGapMin) => { let t = new Date(startIso + "Z").getTime(); return [...Array(n)].map(() => (t += h.int(1, maxGapMin) * 60000)); };
Object.assign(GENS, {
  M31: (h, n) => {
    const months = h.int(1, 12), rows = []; let id = 1;
    for (let m = 1; m <= months; m++) {
      const mm = String(m).padStart(2, "0");
      for (let k = 0; k < h.int(1, Math.max(1, Math.floor(n / months))); k++) rows.push([id++, h.int(1, 5), "debit", h.money(5, 400), `2026-${mm}-${h.pad(h.int(1, 28))} ${h.pad(h.int(0, 23))}:${h.pad(h.int(0, 59))}:00`]);
      if (h.chance(0.5)) rows.push([id++, h.int(1, 5), "credit", h.money(5, 600), `2026-${mm}-15 12:00:00`]);
    }
    if (h.chance(0.5)) rows.push([id++, 1, "debit", h.money(5, 900), "2025-12-31 23:59:59"]);
    if (h.chance(0.5)) rows.push([id++, 1, "debit", h.money(5, 900), "2027-01-01 00:00:00"]);
    return { transactions: h.shuffle(rows) };
  },
  M32: (h, n) => {
    const cats = ["groceries", "travel", "cloud", "dining", "books", "fuel"].slice(0, h.int(1, 6)), rows = [];
    for (let i = 1; i <= n; i++) { const c = h.pick(cats); rows.push([i, h.int(1, 6), c, "debit", h.money(5, 300), h.ts("2026-04-01", 30)]); }
    for (let i = 1; i <= Math.floor(n / 5); i++) rows.push([n + i, h.int(1, 6), rows[h.int(0, n - 1)][2], "refund", h.money(1, 4), h.ts("2026-04-01", 30)]);
    return { card_spend: rows };
  },
  M33: (h, n) => ({ account_txns: h.uniq(n, () => h.ts("2025-11-01", 200)).map((t, i) => [i + 1, h.int(1, Math.max(2, Math.floor(n / 4))), h.money(1, 300), t]) }),
  M34: (h, n) => ({ card_txns: h.uniq(n, () => h.ts("2026-01-01", 150)).map((t, i) => [i + 1, h.int(1, Math.max(2, Math.floor(n / 3))), h.money(5, 500), t]) }),
  H11: (h, n) => {
    const k = Math.max(1, Math.floor(n / 5)), acc = [...Array(k)].map((_, i) => [i + 1, h.money(0, 300)]), rows = [];
    let id = 1;
    for (let a = 1; a <= k; a++) for (const t of STEP(h, "2026-05-01T00:00:00", h.int(1, Math.max(1, Math.floor(n / k))), 3000)) {
      rows.push([id++, a, h.chance(0.6) ? "debit" : "credit", h.money(1, 200), fmtTs(t)]);
      if (h.chance(0.15)) rows.push([id++, a, h.chance(0.5) ? "debit" : "credit", h.money(1, 200), fmtTs(t)]);
    }
    return { accounts: acc, account_txns: h.shuffle(rows) };
  },
  H12: (h, n) => {
    const rows = []; let id = 1;
    for (let a = 1; a <= Math.max(1, Math.floor(n / 6)); a++) {
      const base = h.int(5, 80);
      for (const t of STEP(h, "2026-06-01T00:00:00", h.int(2, 10), 2000)) rows.push([id++, a, (h.chance(0.15) ? base * h.int(3, 8) : h.int(Math.ceil(base / 2), base * 2)).toFixed(2), fmtTs(t)]);
    }
    return { card_txns: h.shuffle(rows) };
  },
  H13: (h, n) => {
    const rows = []; let id = 1;
    for (let a = 1; a <= Math.max(1, Math.floor(n / 5)); a++) {
      const exact = h.chance(0.35); // some accounts land on exactly 1,000.00
      STEP(h, "2026-01-01T00:00:00", h.int(exact ? 2 : 1, 8), 9000).forEach((t, k) => rows.push([id++, a, exact && k < 2 ? (k ? "600.00" : "400.00") : h.money(10, 450), fmtTs(t)]));
    }
    return { card_txns: h.shuffle(rows) };
  },
  H14: (h, n) => {
    const rows = [];
    for (let a = 1; a <= h.int(1, 4); a++) for (const d of h.shuffle([...Array(30).keys()]).slice(0, h.int(1, Math.max(1, Math.floor(n / 2))))) rows.push([a, h.day("2026-06-01", d), h.money(1, 120)]);
    return { daily_card_spend: h.shuffle(rows) };
  },
});
