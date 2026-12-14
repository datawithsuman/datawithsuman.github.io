"""Role roadmaps for /roadmap/: topics made of existing lessons, and one topic graph per role.

A topic is a group of lessons. Fundamentals topics are whole modules. AI Engineering and
System Design topics are runs of lessons, from a starting lesson to the next one.
Each role lists its graph row by row (top to bottom), the edges between topics, and which
topics are only "useful" (shown faded). Everything else in a role is core.
"""

# id: (name, track, how to find its lessons)
#   ("modules", [module names])     every lesson in those Fundamentals modules
#   ("run", first lesson slug)      AI Engineering lessons from this slug up to the next run
#   ("slugs", [slugs])              exactly these lessons
#   ("group", track, group)         every lesson in that track group
TOPICS = {
    "la": ("Linear algebra", ("modules", ["Linear algebra"])),
    "calc": ("Calculus and optimisation", ("modules", ["Calculus and optimisation"])),
    "prob": ("Probability", ("modules", ["Probability", "Probability practice"])),
    "stats": ("Statistics", ("modules", ["Statistics"])),
    "info": ("Information theory", ("modules", ["Information theory"])),
    "ab": ("A/B testing", ("modules", ["Designing a test", "Reading the result", "Can you trust it?", "Beyond the fixed test"])),
    "feat": ("Data and features", ("modules", ["Data and features"])),
    "mlcore": ("ML core concepts", ("modules", ["Core concepts"])),
    "lin": ("Linear models", ("modules", ["Linear models"])),
    "trees": ("Tree-based models", ("modules", ["Tree-based models"])),
    "clf": ("Other classifiers", ("modules", ["Other classic classifiers"])),
    "unsup": ("Unsupervised learning", ("modules", ["Unsupervised learning"])),
    "ts": ("Time series", ("modules", ["Time series"])),
    "metrics": ("Evaluation metrics", ("modules", ["Evaluation metrics"])),
    "nn": ("Neural network basics", ("modules", ["Neural network basics"])),
    "train": ("Training deep nets", ("modules", ["Training deep nets", "Regularisation and debugging"])),
    "cnn": ("CNNs and vision", ("modules", ["CNNs", "Computer vision"])),
    "seq": ("Sequence models", ("modules", ["Sequence models"])),
    "attn": ("Attention and Transformers", ("modules", ["Attention and Transformers"])),
    "genm": ("Generative models", ("modules", ["Representation and generative models"])),
    "nlp": ("NLP basics", ("modules", ["Text basics", "Language models and tokenisation", "Tagging, retrieval and evaluation"])),
    "arch": ("LLM architecture", ("modules", ["Modern architecture"])),
    "pre": ("Pretraining", ("modules", ["Pretraining"])),
    "post": ("Post-training", ("modules", ["Post-training"])),
    "llmgen": ("Generation and LLM evals", ("modules", ["Generation", "Evaluating LLMs and practice"])),
    "infer": ("Inference and serving", ("run", "prefill-vs-decode")),
    "prompt": ("Prompting", ("run", "prompt-engineering-patterns")),
    "rag": ("RAG", ("run", "rag-end-to-end")),
    "agents": ("Agents and MCP", ("run", "what-is-an-agent")),
    "evals": ("Applied evals", ("run", "why-llm-apps-fail")),
    "mlops": ("MLOps", ("run", "training-serving-skew-and-feature-stores")),
    "llmops": ("LLMOps", ("run", "llmops")),
    "interp": ("AI interpretability", ("run", "why-look-inside-a-model")),
    "sdllm": ("AI and ML system design", ("group", "system-design", "designs")),
    "sdrec": ("Recommenders and ranking", ("slugs", ["recommendation-system", "design-semantic-search", "design-feed-ranking", "design-search-ranking", "design-ad-click-prediction", "design-notification-optimization", "design-interleaving", "design-image-personalisation", "design-short-video-recs", "design-job-recommendations", "design-cross-category-cold-start", "design-rec-foundation-model"])),
    "sdexp": ("Experiment design", ("slugs", ["design-llm-prompt-test", "design-ai-subject-lines", "design-network-experiment", "design-launch-decision-rule", "design-experimentation-platform"])),
    "papers": ("Key papers", ("group", "papers", None)),
}

# Every lesson has one position. A focus changes priority, never lesson IDs.
STAGES = [
    ("Core foundations", "la calc prob stats info"),
    ("Machine learning", "mlcore feat lin metrics trees clf unsup ts ab"),
    ("Deep learning", "nn train cnn seq genm nlp attn"),
    ("LLM engineering", "arch pre post llmgen"),
    ("Applied AI", "prompt rag agents evals interp"),
    ("Production engineering", "mlops infer llmops"),
    ("System design", "sdllm sdrec sdexp"),
    ("Research papers", "papers"),
]
SHARED = "la prob mlcore lin metrics".split()
FOCUS = [
    ("ai-engineering", "AI Engineer", "Build AI products with retrieval, agents, evaluation and reliable serving.",
     "nn nlp attn arch pre post llmgen prompt rag agents evals infer llmops sdllm papers"),
    ("ml-engineering", "ML Engineer", "Train, deploy and monitor predictive models and recommendation systems.",
     "calc stats feat trees nn train cnn seq attn mlops infer sdllm sdrec"),
    ("genai-engineering", "GenAI Engineer", "Adapt language models, evaluate their outputs and optimise inference.",
     "info nn train genm nlp attn arch pre post llmgen prompt rag evals interp infer llmops papers"),
    ("data-science", "Data Scientist", "Analyse data, compare models and design experiments for product decisions.",
     "stats feat trees clf unsup ts ab sdexp"),
]
# Direct topic prerequisites. The existing lesson-level links remain available.
BEFORE = {
    "stats":"prob", "info":"prob", "mlcore":"la prob", "feat":"mlcore",
    "lin":"la mlcore", "metrics":"prob lin", "trees":"feat mlcore", "clf":"lin",
    "unsup":"la feat", "ts":"metrics", "ab":"stats", "nn":"lin",
    "train":"nn", "cnn":"train", "seq":"train", "genm":"nn", "attn":"nn nlp",
    "arch":"attn", "pre":"arch", "post":"pre", "llmgen":"arch", "prompt":"llmgen",
    "rag":"prompt", "agents":"prompt", "evals":"metrics llmgen", "interp":"arch",
    "mlops":"metrics", "infer":"arch", "llmops":"infer", "sdrec":"metrics",
    "sdexp":"ab", "sdllm":"metrics", "papers":"attn",
}
ORDER = [t for _,ids in STAGES for t in ids.split()]
if len(set(ORDER)) != len(ORDER) or set(ORDER) != set(TOPICS):
    raise ValueError("Each topic must occur exactly once")
EDGES = [(a,b) for b,deps in BEFORE.items() for a in deps.split()]
if any(ORDER.index(a)>=ORDER.index(b) for a,b in EDGES):
    raise ValueError("The roadmap must introduce prerequisites first")

def focus(id, name, blurb, keys):
    core=set(SHARED + keys.split())
    if core-set(ORDER):
        raise ValueError(f"Unknown topics in {id}")
    for a,b in reversed(sorted(EDGES,key=lambda edge:ORDER.index(edge[1]))):
        if b in core:
            core.add(a)
    return dict(id=id, name=name, blurb=blurb, rows=[v.split() for _,v in STAGES],
                edges=EDGES, useful=[t for t in ORDER if t not in core])

ROLES = [focus("all", "Full roadmap", "Work through all eight stages or choose a specialisation to prioritise the lessons you need.", " ".join(ORDER))]
ROLES.extend(focus(*spec) for spec in FOCUS)


def build_data(ordered, type_label):
    """Turn lessons into {topics, lessons, roles} for assets/roadmap-data.js. Fails loudly if the map and lessons disagree."""
    ai = [l for l in ordered if l["track"]["id"] == "ai-engineering"]
    starts = {spec[1]: tid for tid, (_, spec) in TOPICS.items() if spec[0] == "run"}
    run_of, current = {}, None
    for l in ai:
        current = starts.get(l["slug"], current)
        run_of[l["key"]] = current
    topics, used = {}, {}
    for tid, (name, spec) in TOPICS.items():
        kind = spec[0]
        if kind == "modules":
            ls = [l for l in ordered if l["track"]["id"] == "fundamentals" and l["module"]["name"] in spec[1]]
        elif kind == "run":
            ls = [l for l in ai if run_of[l["key"]] == tid]
        elif kind == "slugs":
            ls = [l for l in ordered if l["slug"] in spec[1]]
        else:
            # A whole track group, minus lessons another topic lists by name.
            named = {x for _, (_, sp) in TOPICS.items() if sp[0] == "slugs" for x in sp[1]}
            ls = [l for l in ordered if l["track"]["id"] == spec[1] and (spec[2] is None or l.get("group") == spec[2]) and l["slug"] not in named]
        if not ls:
            raise SystemExit(f"roadmap topic {tid} has no lessons")
        for l in ls:
            if l["key"] in used:
                raise SystemExit(f'{l["key"]} is in both {used[l["key"]]} and {tid}')
            used[l["key"]] = tid
        tracks = sorted({l["track"]["id"] for l in ls})
        topics[tid] = {"name": name, "track": tracks[0], "lessons": [l["key"] for l in ls]}
    for role in ROLES:
        ids = [t for row in role["rows"] for t in row]
        for a, b in role["edges"]:
            if a not in ids or b not in ids:
                raise SystemExit(f'{role["id"]}: edge {a}->{b} uses a topic not on the graph')
        for t in ids + role["useful"]:
            if t not in topics:
                raise SystemExit(f'{role["id"]}: unknown topic {t}')
    lessons = {l["key"]: [l["title"], l["url"], type_label[l["type"]], l.get("minutes") or 0] for l in ordered if l["key"] in used}
    roles = [{**r, "edges": [list(e) for e in r["edges"]]} for r in ROLES]
    if set(lessons) != {l["key"] for l in ordered}:
        raise ValueError("At least one lesson is missing from the roadmap")
    return {"topics": topics, "lessons": lessons, "roles": roles, "stages": [name for name,_ in STAGES]}
