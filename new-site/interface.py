"""Reusable navigation, interactive home and practice surfaces for the static builder."""
import json
from html import escape as esc

PILOT = "tracks/fundamentals/#classical-ml"

def navigation(root, path, tracks):
    def item(url, label):
        current = ' aria-current="page"' if path == url else ''
        return f'<a href="{root}{url}"{current}>{esc(label)}</a>'
    def menu(label, items):
        return f'<details class="u-menu"><summary>{label}</summary><div>{"".join(items)}</div></details>'
    learn = [item('tracks/'+t['id']+'/',t['name']) for t in tracks] + [item(PILOT,'Classical ML')]
    practice = [item('coding/', 'Python challenge'), item('sql/', 'SQL practice'), item('mock/', 'Mock interviews')]
    return ('<button type="button" class="u-toggle" aria-expanded="false" aria-controls="primaryNav" aria-label="Menu"><svg width="22" height="22" viewBox="0 0 22 22" stroke="currentColor" stroke-width="2" aria-hidden="true"><path d="M2 5H20M2 11H20M2 17H20"/></svg></button>'
            '<nav id="primaryNav" aria-label="Main">' + menu("Learn",learn) + item("roadmap/","Roadmap") + menu("Practice",practice) + item("jobs/","Jobs") + item("progress/","My progress") + '</nav>')

def feature(tokens,weights,total):
    buttons = ''.join(f'<button aria-pressed="{str(i==3).lower()}">{w}</button>' for i,w in enumerate(tokens))
    return f'''<section class="page u-hero">
<div><p class="u-label"><i></i> AI &amp; machine learning</p>
<h1>Learn AI until you<br>can <em>explain it.</em></h1>
<p class="u-blurb">Explore {total} visual lessons, write code and practise answering real interview questions out loud.</p>
<div class="btn-row"><a class="btn btn-primary" href="#roadmap">Choose your path &nbsp; ↓</a><a class="btn btn-secondary" href="#tracks">Browse lessons</a></div></div>
<div class="u-demo" data-weights="{esc(json.dumps(weights))}">
<div><span class="u-label">Interactive lesson</span><a href="tracks/fundamentals/self-attention/">Self-attention ↗</a></div>
<svg viewBox="0 0 500 158" aria-hidden="true"></svg>
<div class="u-words">{buttons}</div>
<p aria-live="polite">Select a word to see its attention weights.</p>
<small>Illustrative weights · Select any word</small></div></section>'''

def role_icon(rid):
    paths = {
    'ai-engineering':'M4 5h6v6H4zM18 5h6v6h-6zM11 19h6v6h-6zM7 11v4h14v-4M14 15v4',
    'ml-engineering':'M4 23V5m0 18h21M7 18l5-6 4 3 8-10M19 5h5v5',
    'data-science':'M4 23h20M7 19v-6h3v6zM14 19V5h3v14zM21 19v-9h3v9z'}
    return f'<svg aria-hidden="true" width="28" height="28" viewBox="0 0 28 28" stroke="currentColor" stroke-width="1.8" stroke-linejoin="round" fill="none"><path d="{paths[rid]}"/></svg>'

def course_tools(t, lessons):
    counts = {}
    for l in lessons:
        key = l["module"].get("part") or l["module"]["name"]
        counts[key] = counts.get(key,0)+1
    opts = ''.join(f'<option value="{esc(x)}">{esc(x)} ({n})</option>' for x,n in counts.items())
    return f'''<div class="u-controls"><div><strong id="freeTab">Lessons <span>{len(lessons)}</span></strong></div>
<select id="areaPick" aria-label="Filter by topic"><option value="">All topics</option>{opts}</select>
<input type="search" id="courseQuery" aria-label="Filter lessons" placeholder="Filter lessons"></div>
<p id="courseStatus" class="note" role="status"></p>'''

def pages(b):
    root="../"
    slug='coding'
    title='Find the out-of-bag rows'
    intro='Python · Classical ML · Random forests'
    body='''
<div class="u-run"><section class="panel"><h2>Which rows did the tree miss?</h2>
<p>A bootstrap sample draws row indices with replacement. Return the indices that never appeared, in ascending order.</p>
<p>Rows are numbered from <code>0</code> through <code>n - 1</code>. All draws are valid. Return a Python list. Aim for linear time.</p>
<pre>n = 6
draws = [2, 2, 0, 5, 0, 2]
expected = [1, 3, 4]</pre>
<details><summary>Hint</summary><p>Store the sampled indices in a set. Loop over every original index and check membership.</p></details>
<p><a href="../tracks/fundamentals/random-forest/">Review Random Forest →</a></p></section>
<section class="panel"><label for="codeArea"><b>Python editor</b></label>
<textarea id="codeArea" spellcheck="false" autocorrect="off" autocapitalize="off" aria-describedby="codeHelp">def out_of_bag(n, draws):
    # Return the missing indices
    return []</textarea>
<div class="btn-row"><button id="runCode" class="btn btn-secondary">Run sample</button><button id="gradeCode" class="btn btn-primary">Submit · 5 tests</button></div>
<pre id="codeResult" role="status">Ready for your first run.</pre><p class="note" id="codeHelp">Python runs in your browser. The first run loads the runtime. Your draft is saved on this device. Run only code you trust.</p></section></div>'''
    text=b.head_html(title+" · AIML Rounds",intro,root,page=slug,path=slug+'/')
    text+=f'<main id="main" class="page u-extra"><p class="u-label">AIML Rounds / {slug}</p><h1 class="h1-track">{title}</h1><p class="lead">{intro}</p>{body}</main>'
    b.write(slug+'/index.html',text+b.foot_html(root))

def classical_banner():
    return '''<section id="classicalIntro" hidden>
<div><a class="u-label" href="./">← Fundamentals</a><h2 class="h1-track">Classical ML</h2>
<p class="lead">Learn how models make predictions, then test your judgement on real deployment problems.</p>
<a class="btn btn-primary" href="random-forest/">Try Random Forest &nbsp; →</a></div>
<img src="../../assets/course-tree.svg" alt="" width="420" height="240"></section>'''
