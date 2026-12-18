"""Attach the free, browser-only walkthroughs to existing AI Engineering lessons."""
import hashlib
import json
from html import escape
from pathlib import Path

ASSETS = Path(__file__).resolve().parent / 'assets'

def version(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()[:12]

def attach(rel, text):
    if not rel.startswith('tracks/ai-engineering/') or rel.count('/') != 3 or not rel.endswith('/index.html'):
        return text
    if 'class="lesson-meta"' not in text:
        return text
    layout = (f'<link rel="stylesheet" href="../../../assets/lesson-layout.css?v={version(ASSETS / "lesson-layout.css")}">\n'
              f'<script defer src="../../../assets/lesson-layout.js?v={version(ASSETS / "lesson-layout.js")}"></script>\n')
    text = text.replace('</head>', layout + '</head>', 1)
    slug = rel.split('/')[2]
    data = ASSETS / 'explore' / (slug + '.json')
    if not data.exists():
        return text
    units = json.loads(data.read_text(encoding='utf-8'))
    label = escape(units[0]['title'])
    if len(units)>1:
        label += f' + {len(units)-1} more'
    root = '../../../assets/'
    css = f'<link rel="stylesheet" href="{root}explore.css?v={version(ASSETS / "explore.css")}">'
    script = f'<script defer src="{root}explore.js?v={version(ASSETS / "explore.js")}"></script>'
    panel = (f'<details class="xp" id="experiment" data-src="{root}explore/{slug}.json?v={version(data)}">'
             f'<summary><span><small>Learn &amp; experiment</small><b>{label}</b></span></summary>'
             '<div class="xp-body"><noscript>Enable JavaScript for the interactive example.</noscript></div></details>')
    marker = '  <div class="lesson-meta">'
    if text.count(marker)!=1 or 'id="experiment"' in text:
        raise ValueError(f'Unexpected lesson layout for {slug}')
    pos = text.index('\n',text.index(marker))
    return (text[:pos]+'\n  '+panel+text[pos:]).replace('</head>',css+'\n'+script+'\n</head>',1)
