"""SQL practice pages: /sql/ (question list) and /sql/<slug>/ (problem + editor + Run/Submit).

Questions come from sql_practice/questions.json, made by sql_practice/make_questions.mjs.
Postgres (PGlite) runs in the visitor's browser in a Web Worker, so there is no server.
"""
import json
import re
from html import escape as esc
from pathlib import Path

HERE = Path(__file__).parent
QFILE = HERE / "sql_practice" / "questions.json"
DIFF_ORDER = {"Easy": 0, "Medium": 1, "Hard": 2}


def load():
    if not QFILE.exists():
        return []
    qs = json.loads(QFILE.read_text(encoding="utf-8"))
    return sorted(qs, key=lambda q: (DIFF_ORDER[q["difficulty"]], int(q["id"][1:])))


def urls():
    return ["sql/"] + [f'sql/{q["slug"]}/' for q in load()]


def diff_chip(d):
    return f'<span class="sql-diff sql-{d.lower()}">{d}</span>'


def table_html(t):
    head = "".join(f'<th scope="col">{esc(c)}<span class="sql-type">{esc(ty)}</span></th>' for c, ty in t["columns"])
    body = "".join("<tr>" + "".join(f'<td>{"<i>NULL</i>" if v is None else esc(v)}</td>' for v in r) + "</tr>" for r in t["rows"])
    return (f'<figure class="sql-table"><figcaption><code>{esc(t["name"])}</code></figcaption>'
            f'<div class="sql-scroll" tabindex="0"><table><thead><tr>{head}</tr></thead><tbody>{body}</tbody></table></div></figure>')


def result_table_html(columns, rows):
    head = "".join(f'<th scope="col">{esc(c)}</th>' for c in columns)
    body = "".join("<tr>" + "".join(f'<td>{"<i>NULL</i>" if v is None else esc(v)}</td>' for v in r) + "</tr>" for r in rows)
    if not rows:
        body = f'<tr><td colspan="{len(columns)}" class="sql-empty">No rows</td></tr>'
    return f'<div class="sql-scroll" tabindex="0"><table><thead><tr>{head}</tr></thead><tbody>{body}</tbody></table></div>'


def build(b):
    """b = the build module (for head_html, foot_html, write, ASSET_V)."""
    qs = load()
    if not qs:
        return
    desc = f"Solve {len(qs)} free SQL interview questions. Run PostgreSQL queries in your browser and check your answers against hidden test cases."
    counts = {d: sum(q["difficulty"] == d for q in qs) for d in DIFF_ORDER}
    rows = "".join(
        f'<li><a class="sql-row" href="{q["slug"]}/" data-sql-id="{q["id"]}"><span class="sql-status" aria-hidden="true"></span>'
        f'<span class="sql-num">{q["id"]}</span><span class="sql-title">{esc(q["title"])}</span>'
        f'{diff_chip(q["difficulty"])}</a></li>'
        for q in qs)
    filters = "".join(f'<button type="button" data-diff="{d}" aria-pressed="{"true" if d == "all" else "false"}">{n}</button>'
                      for d, n in [("all", "All")] + [(d, f"{d} ({c})") for d, c in counts.items() if c])
    root = "../"
    html = b.head_html("SQL practice · AIML Rounds", desc, root, page="sql", path="sql/")
    html += f"""<main id="main"><section class="page sql-hub"><p class="eyebrow">SQL PRACTICE</p><h1 class="h1-track">SQL practice</h1><p class="lead">{desc}</p>
<p class="note"><strong>Coming soon</strong> · More SQL challenges and practice in other programming languages.</p>
<div class="sql-hub-tools"><div class="depth" role="group" aria-label="Filter by difficulty">{filters}</div><p class="note" id="sqlSolvedNote" aria-live="polite"></p></div>
<ul class="panel sql-list" id="sqlList">{rows}</ul>
<section class="panel block sql-how"><h2>How it works</h2><ol class="mock-how"><li>Read the problem and look at the sample tables.</li><li><b>Run</b> checks your query against the sample data and shows your output next to the expected output.</li><li><b>Submit</b> also runs hidden test cases: empty tables, NULLs, ties and date edges. Pass them all to solve the question.</li><li>Stuck? Open the hint first, then the solution and the common mistake.</li></ol>
<p class="note">Your queries run in real PostgreSQL inside your browser. Nothing is sent to a server, and your progress is saved on this device only.</p></section>
</section></main>
<script type="module" src="{root}assets/sql.js?v={b.ASSET_V}"></script>
"""
    b.write("sql/index.html", html + b.foot_html(root))

    for i, q in enumerate(qs):
        b.write(f'sql/{q["slug"]}/index.html', question_page(b, q, qs[i - 1] if i else None, qs[i + 1] if i + 1 < len(qs) else None, qs, i))


ICON = {
    "list": '<path d="M4 6h16M4 12h16M4 18h16"/>',
    "prev": '<path d="m15 6-6 6 6 6"/>',
    "next": '<path d="m9 6 6 6-6 6"/>',
    "play": '<path d="M8 5.5v13l10-6.5z" fill="currentColor" stroke="none"/>',
    "up": '<path d="M12 19V6M6 11l6-6 6 6"/>',
    "reset": '<path d="M4 12a8 8 0 1 0 2.4-5.7M4 4v4h4"/>',
    "code": '<path d="m8 8-4 4 4 4M16 8l4 4-4 4"/>',
    "check": '<path d="m5 12.5 4.5 4.5L19 7.5"/>',
}


def icon(name, size=16):
    return (f'<svg width="{size}" height="{size}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" '
            f'stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{ICON[name]}</svg>')


def question_page(b, q, prv, nxt, qs, idx):
    root = "../../"
    payload = {"id": q["id"], "schema": q["schema"], "sample": q["sample"], "tables": q["tables"],
               "sampleExpected": q["sampleExpected"], "ordered": q.get("ordered", True),
               "complete": {t["name"]: [c for c, _ in t["columns"]] for t in q["tables"]},
               "tests": q["tests"]}
    n_tests = 1 + len(q["tests"])
    schema_tables = "".join(
        f'<p class="sqa-tname">Table: <code>{esc(t["name"])}</code></p><div class="sql-scroll"><table class="sqa-schema"><thead><tr><th scope="col">Column</th><th scope="col">Type</th></tr></thead><tbody>'
        + "".join(f"<tr><td>{esc(c)}</td><td>{esc(ty)}</td></tr>" for c, ty in t["columns"]) + "</tbody></table></div>"
        for t in q["tables"])
    example_in = "".join(f'<p class="sqa-tname"><code>{esc(t["name"])}</code></p>' + result_table_html([c for c, _ in t["columns"]], t["rows"]) for t in q["tables"])
    drawer_rows = "".join(
        f'<li><a href="../{x["slug"]}/" data-sql-id="{x["id"]}"{' aria-current="page"' if x is q else ""}><span class="sql-status" aria-hidden="true"></span>'
        f'<span class="sqa-dr-title">{esc(x["title"])}</span>{diff_chip(x["difficulty"])}</a></li>'
        for x in qs)
    nav_prev = f'<a class="sqa-icon" href="../{prv["slug"]}/" aria-label="Previous question: {esc(prv["title"])}" title="Previous question">{icon("prev")}</a>' if prv else f'<span class="sqa-icon is-off" aria-hidden="true">{icon("prev")}</span>'
    nav_next = f'<a class="sqa-icon sql-next" href="../{nxt["slug"]}/" aria-label="Next question: {esc(nxt["title"])}" title="Next question">{icon("next")}</a>' if nxt else f'<span class="sqa-icon is-off" aria-hidden="true">{icon("next")}</span>'

    html = b.head_html(f'{q["title"]} · SQL practice · AIML Rounds', q["scenario"], root, page="sql", path=f'sql/{q["slug"]}/')
    html = re.sub(r'<header class="site-head">.*?</header>\n', "", html, flags=re.S).replace("<body data-root", '<body class="sqa-body" data-root', 1)
    html += f"""<header class="sqa-bar">
<div class="sqa-bar-l"><a class="sqa-brand" href="{root}" aria-label="AIML Rounds home">{b.LOGO}</a>
<button type="button" class="sqa-list" id="sqlDrawerOpen" aria-haspopup="dialog" aria-controls="sqlDrawer">{icon("list")}<span>SQL practice</span></button><span class="sqa-arrows">{nav_prev}<span class="sqa-pos">{idx + 1} / {len(qs)}</span>{nav_next}</span></div>
<div class="sqa-bar-c"><button type="button" class="sqa-run" id="sqlRun" disabled title="Run on the sample (Ctrl/⌘ + Enter)">{icon("play")}<span>Run</span></button><button type="button" class="sqa-submit" id="sqlSubmit" disabled title="Submit against all test cases (Ctrl/⌘ + ')">{icon("up")}<span>Submit</span></button></div>
<div class="sqa-bar-r"><span class="sqa-engine" id="sqlEngine" aria-live="polite">Loading Postgres…</span></div>
</header>
<dialog class="sqa-drawer" id="sqlDrawer" aria-labelledby="sqlDrawerTitle">
<div class="sqa-dr-head"><h2 id="sqlDrawerTitle">SQL practice</h2><span class="sqa-note" id="sqlDrawerSolved"></span><button type="button" class="sqa-icon" id="sqlDrawerClose" aria-label="Close the question list">✕</button></div>
<div class="depth sqa-dr-filter" role="group" aria-label="Filter by difficulty"><button type="button" data-dr="all" aria-pressed="true">All</button><button type="button" data-dr="Easy" aria-pressed="false">Easy</button><button type="button" data-dr="Medium" aria-pressed="false">Medium</button><button type="button" data-dr="Hard" aria-pressed="false">Hard</button></div>
<ul class="sqa-dr-list" id="sqlDrawerList">{drawer_rows}</ul>
<a class="sqa-dr-all" href="../">Open the full list page →</a>
</dialog>
<main id="main" class="sqa">
<section class="sqa-pane sqa-left" aria-label="Problem">
<div class="sqa-tabs" role="tablist" aria-label="Problem">
<button type="button" role="tab" id="tab-desc" aria-controls="p-desc" aria-selected="true">Description</button>
<button type="button" role="tab" id="tab-hint" aria-controls="p-hint" aria-selected="false" tabindex="-1">Hint</button>
<button type="button" role="tab" id="tab-sol" aria-controls="p-sol" aria-selected="false" tabindex="-1">Solution</button>
<button type="button" role="tab" id="tab-subs" aria-controls="p-subs" aria-selected="false" tabindex="-1">Submissions</button>
</div>
<div class="sqa-scroll">
<div role="tabpanel" id="p-desc" aria-labelledby="tab-desc" class="sqa-doc">
<h1 class="sqa-h1">{q["id"][1:]}. {esc(q["title"])}</h1>
<div class="sqa-meta">{diff_chip(q["difficulty"]).replace('class="sql-diff', 'class="sqa-pill sql-diff')}<span class="sqa-solved" id="sqlSolved" hidden>{icon("check", 14)} Solved</span></div>
<p>{esc(q["scenario"])}</p>
{schema_tables}
<p><b>Task.</b> {esc(q["task"])}</p>
<h2 class="sqa-h2">Example</h2>
<p><b>Input:</b></p>
{example_in}
<p><b>Output:</b></p>
{result_table_html(q["sampleExpected"]["columns"], q["sampleExpected"]["rows"])}
<p class="sqa-note">Column names don't have to match. The number of columns, the values and the row order do.</p>
</div>
<div role="tabpanel" id="p-hint" aria-labelledby="tab-hint" class="sqa-doc" hidden>
<h2 class="sqa-h2">Hint</h2><p>{esc(q["hint"])}</p>
</div>
<div role="tabpanel" id="p-sol" aria-labelledby="tab-sol" class="sqa-doc" hidden>
<h2 class="sqa-h2">Solution</h2>
<p><b>Pattern.</b> {esc(q["pattern"])}</p>
<pre class="sql-code"><code>{esc(q["solution"].strip())}</code></pre>
<button type="button" class="sqa-ghost" id="sqlUseSol">Copy into the editor</button>
<h2 class="sqa-h2">Common mistake</h2><p>{esc(q["mistake"])}</p>
<h2 class="sqa-h2">Follow-up</h2><p>{esc(q["follow_up"])}</p>
</div>
<div role="tabpanel" id="p-subs" aria-labelledby="tab-subs" class="sqa-doc" hidden>
<h2 class="sqa-h2">Your submissions</h2><p class="sqa-note">Saved in this browser only.</p><ul class="sqa-subs" id="sqlSubs"></ul>
</div>
</div>
</section>
<div class="sqa-gutter sqa-gutter-v" id="gutV" role="separator" aria-orientation="vertical" aria-label="Resize problem and editor" tabindex="0"></div>
<section class="sqa-right" aria-label="Your solution">
<div class="sqa-pane sqa-code">
<div class="sqa-tabs sqa-tabs-static"><span class="sqa-tab-label">{icon("code")} Code</span><span class="sqa-lang">PostgreSQL</span><button type="button" class="sqa-icon" id="sqlReset" title="Reset to the starter code" aria-label="Reset to the starter code">{icon("reset")}</button></div>
<div class="sqa-editor" id="sqlEditor"></div>
</div>
<div class="sqa-gutter sqa-gutter-h" id="gutH" role="separator" aria-orientation="horizontal" aria-label="Resize editor and console" tabindex="0"></div>
<div class="sqa-pane sqa-console">
<div class="sqa-tabs" role="tablist" aria-label="Console">
<button type="button" role="tab" id="tab-case" aria-controls="p-case" aria-selected="true">Testcase</button>
<button type="button" role="tab" id="tab-res" aria-controls="p-res" aria-selected="false" tabindex="-1">Test Result</button>
</div>
<div class="sqa-scroll">
<div role="tabpanel" id="p-case" aria-labelledby="tab-case" class="sqa-doc"><div class="sqa-cases"><span class="sqa-case is-on">Case 1</span></div>{example_in}<p class="sqa-note">Run uses this case. Submit also runs {n_tests - 1} hidden test cases.</p></div>
<div role="tabpanel" id="p-res" aria-labelledby="tab-res" class="sqa-doc" hidden><p class="sqa-note" id="sqlOut">You must run your code first.</p></div>
</div>
</div>
</section>
</main>
<script type="application/json" id="sqlQ">{json.dumps(payload, ensure_ascii=False).replace("</", "<\\/")}</script>
<script type="module" src="{root}assets/sql.js?v={b.ASSET_V}"></script>
</body>
</html>
"""
    return html
