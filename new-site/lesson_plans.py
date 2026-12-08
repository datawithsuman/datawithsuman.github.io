# Lessons in the seven-section format, shown as tabs. Intuition: situation, idea, play. Then how it works,
# then in practice and the answer that sounds right, then say it. Moved lessons name their source chapters here, and the
# build fails if a chapter has no section, so nothing can go missing.

LOGISTIC_PICTURE = """<svg viewBox="0 0 480 170" role="img" aria-label="Evidence adds up to a score, a curve squashes the score, and out comes a chance between 0 and 100 percent">
  <g font-size="15" fill="var(--ink)">
    <rect x="4" y="30" width="128" height="30" rx="7" fill="none" stroke="var(--ok)" stroke-width="2"/><text x="68" y="50" text-anchor="middle">+2 more study</text>
    <rect x="4" y="68" width="128" height="30" rx="7" fill="none" stroke="var(--ok)" stroke-width="2"/><text x="68" y="88" text-anchor="middle">+1 good sleep</text>
    <rect x="4" y="106" width="128" height="30" rx="7" fill="none" stroke="var(--bad)" stroke-width="2"/><text x="68" y="126" text-anchor="middle">−1 missed class</text>
    <text x="68" y="18" text-anchor="middle" font-weight="600">Evidence</text>
    <text x="240" y="18" text-anchor="middle" font-weight="600">Squash it</text>
    <text x="410" y="18" text-anchor="middle" font-weight="600">Chance</text>
  </g>
  <path d="M140 83h26m-8-7 8 7-8 7" fill="none" stroke="var(--dim)" stroke-width="2"/>
  <path d="M180 136V30M180 136H300" fill="none" stroke="var(--dim)" stroke-width="1.5"/>
  <path d="M182 130C225 130 225 36 298 36" fill="none" stroke="var(--b)" stroke-width="3"/>
  <path d="M314 83h26m-8-7 8 7-8 7" fill="none" stroke="var(--dim)" stroke-width="2"/>
  <text x="410" y="96" text-anchor="middle" font-size="36" font-weight="700" fill="var(--ink)">82%</text>
</svg>"""

VECTOR_PICTURE = """<svg viewBox="0 0 480 190" role="img" aria-label="Three arrows from one point. The customer and the small restaurant point almost the same way. The popular restaurant is much longer but points elsewhere.">
  <defs><marker id="arrowV" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0 0 10 5 0 10z" fill="context-stroke"/></marker></defs>
  <path d="M30 170H470M30 170V10" stroke="var(--line)" stroke-width="1.5" fill="none"/>
  <line x1="30" y1="170" x2="110" y2="90" stroke="var(--a)" stroke-width="3" marker-end="url(#arrowV)"/>
  <line x1="30" y1="170" x2="110" y2="74" stroke="var(--st)" stroke-width="3" marker-end="url(#arrowV)"/>
  <line x1="30" y1="170" x2="350" y2="130" stroke="var(--b)" stroke-width="3" marker-end="url(#arrowV)"/>
  <g font-size="15" font-weight="600">
    <text x="124" y="100" fill="var(--a)">You</text>
    <text x="118" y="66" fill="var(--st)">Small restaurant: same taste</text>
    <text x="360" y="128" fill="var(--b)">Popular</text>
    <text x="360" y="146" fill="var(--b)">restaurant</text>
  </g>
</svg>"""

FUNNEL_PICTURE = """<svg viewBox="0 0 480 170" role="img" aria-label="A funnel: all items narrow to a few hundred candidates, then to the few items shown to the user">
  <g font-size="15" text-anchor="middle" fill="var(--ink)">
    <rect x="10" y="6" width="460" height="42" rx="8" fill="var(--tint)"/><text x="240" y="32" font-weight="600">Every item in the catalogue</text>
    <text x="240" y="66" fill="var(--muted)" font-size="14">cheap step</text>
    <rect x="110" y="74" width="260" height="38" rx="8" fill="var(--tint)"/><text x="240" y="98" font-weight="600">A few hundred candidates</text>
    <text x="240" y="130" fill="var(--muted)" font-size="14">smart, slow step</text>
    <rect x="175" y="136" width="130" height="30" rx="8" fill="var(--c)"/><text x="240" y="156" fill="#fff" font-weight="600">A few shown</text>
  </g>
</svg>"""

PLANS = {
    "fundamentals/logistic-regression": {
        "tabs": ["Intuition", "Maths", "In practice"],
        "situation": "You have 20 students, their hours studied, and whether each one passed. You need a yes or no, and how sure you are. The interviewer asks:",
        "q": "What is logistic regression, and why is it called regression?",
        "analogy": "Think of a judge weighing evidence. Each fact adds or takes away points, and the total can be any number. A curve then squashes that total into a chance between 0 and 100%.",
        "picture": LOGISTIC_PICTURE,
        "caption": "Illustrative. In the model, the points are the weights and the curve is the sigmoid.",
        "situation_chapters": ["c1"],
        "play": {"chapter": "c6",
                 "try": "<b>Try to break it.</b> Here w is how much each hour counts, and b is where the judge starts. Lower log-loss means a better fit. Drag w as high as it goes.",
                 "why": "<b>Now say why:</b> why does the steepest curve get punished, even though it looks so confident?"},
        "how": ["c2", "c5", "c7", "c8", "c9", "c10", "c13"],
        "practice": ["c4", "c12", "c14", "c17"],
        "trap": ["c3", "c11", "c15"],
        "reference": ["c16", "src"],
        "edits": [
            (", as chapter 3 shows", ""),
            ("which makes the gradient in chapter 8 so simple", "which keeps the gradient simple"),
            (" (chapter 8), and it never", ", and it never"),
            ("(chapter 13)", "(see the family tree below)"),
            ("when one exists (chapter 11)", "when one exists (perfectly separable data has none)"),
            ('in chapter 8 <span', 'above <span'),
        ],
        "checklist": [
            "It is a linear classifier that outputs a probability.",
            "It models the log-odds as a weighted sum, and the sigmoid turns that into a probability.",
            "It is trained by maximum likelihood, which means minimising log-loss. That loss is convex.",
            "A weight multiplies the odds. It is not a direct change in probability.",
            "In practice it is regularised, which also handles separable data.",
            "It is called regression because it regresses the log-odds.",
        ],
    },
    "fundamentals/vectors-and-cosine-similarity": {
        "tabs": ["Intuition", "Maths", "In practice"],
        "situation": "Your food app recommends the same popular restaurant to almost everyone, even people whose taste points elsewhere. The interviewer asks:",
        "q": "What is the difference between a dot product and cosine similarity, and which would you use here?",
        "analogy": "Think of two arrows. Cosine only asks whether they point the same way. The dot product also rewards length, so a very long arrow can win even when it points the wrong way.",
        "picture": VECTOR_PICTURE,
        "caption": "You (1, 1). Popular (4, 0.5). Small (1, 1.2). Dot product picks popular, 4.5 against 2.2. Cosine picks small, 0.996 against 0.79.",
        "situation_chapters": ["c1"],
        "play": {"chapter": "c6",
                 "try": "<b>Try to break it.</b> Make the restaurant much longer without changing its angle. Then rotate it until it sits at 90° from the customer.",
                 "why": "<b>Now say why:</b> which measure ignored the extra length, and why did two of them hit zero at 90°?"},
        "how": ["c2", "c5", "c4"],
        "practice": ["c7", "c8", "cNext"],
        "trap": ["c3", "c9"],
        "reference": ["c10", "src"],
        "edits": [
            ("they answer different questions (chapter 6)", "they answer different questions (see In practice)"),
        ],
        "checklist": [
            "A dot product multiplies matching entries and adds them, which equals the two lengths times the cosine of the angle.",
            "So a dot product measures direction and size together.",
            "Cosine divides by both lengths, so it compares direction only, from −1 to 1.",
            "Vectors of length one get the same ranking from dot product, cosine and Euclidean distance.",
            "Use cosine when length is an artefact, like text. Use dot product when length carries signal, like popularity.",
        ],
    },
    "system-design/recommendation-system": {
        "tabs": ["Intuition", "Architecture", "Numbers"],
        "situation": "You are designing the home feed for a video app with millions of videos. Each user sees only a few. The interviewer asks:",
        "q": "How would you pick a few videos for each user? Walk me through the design.",
        "analogy": "Think of hiring. A quick CV screen cuts thousands of applicants to a shortlist, and only the shortlist gets a slow, careful interview. You cannot score every item for every user, so you narrow in stages. Each stage trades accuracy for speed.",
        "picture": FUNNEL_PICTURE,
        "caption": "Illustrative stages. Real counts depend on your latency budget.",
        "body": "recsys",
        "trap_title": "\"Just rank every item with your best model\"",
        "trap_html": "<p>It sounds right, because the best model gives the best scores. But cost grows with the catalogue size times the model cost per item. A cheap first stage cuts the catalogue to a few hundred, so the expensive model only runs where it can change the answer.</p>",
        "checklist": [
            "You cannot score everything, so you narrow in stages.",
            "A fast candidate step aims for high recall.",
            "A slower ranking model aims for high precision.",
            "A final step applies business rules and diversity.",
            "A feature store and an event log sit underneath all the stages.",
            "You named at least one trade-off.",
        ],
        "followups": [
            ("How many candidates should you keep?",
             "Enough that good items survive the first stage, and few enough to meet the ranker's latency budget. There is no universal number, so you measure recall at different counts against that budget."),
            ("Why two towers for retrieval and a richer model for ranking?",
             "Two towers encode the user and item separately, so item vectors can be computed ahead of time and searched quickly. The ranker runs on only a few hundred items, so it can afford features that combine the user and the item."),
            ("What happens if your features go stale?",
             "Relevance drops, but fresher features cost more to serve. Keep fast-changing signals fresh and compute slow ones in batches. Logging features at serving time also keeps training consistent with what the model saw."),
        ],
        "answer": "<h3>The 30-second answer</h3><p class=\"say30\">You can't score every item for every user, so I'd narrow in stages. A fast candidate step finds a few hundred items with high recall. A slower ranking model orders those for precision. A final step applies business rules and diversity. Underneath, a feature store serves fresh user and item features, and an event log feeds training. The main trade-offs are candidate count against latency, and feature freshness against serving cost.</p>",
    },
}

HARNESS_PICTURE = """<svg viewBox="0 0 480 186" role="img" aria-label="The model sits in the centre. Seven parts surround it: agent loop, LLM integration, tools, memory and context, safety, orchestration and extensibility.">
  <g font-size="14" text-anchor="middle" fill="var(--ink)">
    <g fill="none" stroke="var(--a)" stroke-width="2">
      <rect x="4" y="6" width="148" height="44" rx="8"/><rect x="166" y="6" width="148" height="44" rx="8"/><rect x="328" y="6" width="148" height="44" rx="8"/>
      <rect x="4" y="71" width="148" height="44" rx="8"/><rect x="328" y="71" width="148" height="44" rx="8"/>
      <rect x="85" y="136" width="148" height="44" rx="8"/><rect x="247" y="136" width="148" height="44" rx="8"/>
    </g>
    <text x="78" y="33">Agent loop</text><text x="240" y="33">LLM integration</text><text x="402" y="33">Tools</text>
    <text x="78" y="98">Memory, context</text><text x="402" y="98">Safety</text>
    <text x="159" y="163">Orchestration</text><text x="321" y="163">Extensibility</text>
    <rect x="166" y="66" width="148" height="54" rx="10" fill="var(--b)"/><text x="240" y="99" fill="#fff" font-weight="700" font-size="17">The model</text>
  </g>
</svg>"""

AIAYN_PICTURE = """<svg viewBox="0 0 480 190" role="img" aria-label="Top row: a recurrent model passes information along a chain, one word at a time. Bottom row: attention connects every word directly to every other word.">
  <g font-size="14" fill="var(--ink)">
    <text x="4" y="16" font-weight="600">One word at a time</text>
    <text x="4" y="94" font-weight="600">Every word sees every word</text>
  </g>
  <g fill="var(--tint)" stroke="var(--c)" stroke-width="1.5">
    <circle cx="40" cy="44" r="13"/><circle cx="130" cy="44" r="13"/><circle cx="220" cy="44" r="13"/><circle cx="310" cy="44" r="13"/><circle cx="400" cy="44" r="13"/>
    <circle cx="40" cy="170" r="13"/><circle cx="130" cy="170" r="13"/><circle cx="220" cy="170" r="13"/><circle cx="310" cy="170" r="13"/><circle cx="400" cy="170" r="13"/>
  </g>
  <path d="M55 44h60M145 44h60M235 44h60M325 44h60" stroke="var(--muted)" stroke-width="2" fill="none"/>
  <path d="M40 157Q85 134 130 157M40 157Q130 120 220 157M40 157Q175 108 310 157M40 157Q220 100 400 157M130 157Q175 134 220 157M220 157Q265 134 310 157M310 157Q355 134 400 157" stroke="var(--c)" stroke-width="1.5" fill="none"/>
</svg>"""

R1_PICTURE = """<svg viewBox="0 0 480 190" role="img" aria-label="One question, sixteen sampled answers, each checked right or wrong, then right answers are made more likely and wrong ones less likely.">
  <g font-size="14" fill="var(--ink)"><text x="4" y="16" font-weight="600">1 question</text><text x="130" y="16" font-weight="600">16 answers, checked</text><text x="350" y="16" font-weight="600">Update</text></g>
  <rect x="4" y="70" width="96" height="50" rx="10" fill="var(--tint)" stroke="var(--c)" stroke-width="1.5"/><text x="52" y="100" font-size="13" text-anchor="middle" fill="var(--ink)">maths problem</text>
  <path d="M100 95L130 95" stroke="var(--muted)" stroke-width="2"/>
  <g font-size="13" text-anchor="middle"><rect x="134" y="30" width="40" height="32" rx="7" fill="var(--tint)" stroke="var(--c)" stroke-width="1.5"/><text x="154" y="51" fill="var(--ink)">✓</text><rect x="182" y="30" width="40" height="32" rx="7" fill="var(--tint)" stroke="var(--c)" stroke-width="1.5"/><text x="202" y="51" fill="var(--ink)">✓</text><rect x="230" y="30" width="40" height="32" rx="7" fill="var(--tint)" stroke="var(--c)" stroke-width="1.5"/><text x="250" y="51" fill="var(--ink)">✓</text><rect x="278" y="30" width="40" height="32" rx="7" fill="var(--tint)" stroke="var(--c)" stroke-width="1.5"/><text x="298" y="51" fill="var(--ink)">✓</text><rect x="134" y="70" width="40" height="32" rx="7" fill="var(--tint)" stroke="var(--muted)" stroke-width="1.5"/><text x="154" y="91" fill="var(--ink)">✗</text><rect x="182" y="70" width="40" height="32" rx="7" fill="var(--tint)" stroke="var(--muted)" stroke-width="1.5"/><text x="202" y="91" fill="var(--ink)">✗</text><rect x="230" y="70" width="40" height="32" rx="7" fill="var(--tint)" stroke="var(--muted)" stroke-width="1.5"/><text x="250" y="91" fill="var(--ink)">✗</text><rect x="278" y="70" width="40" height="32" rx="7" fill="var(--tint)" stroke="var(--muted)" stroke-width="1.5"/><text x="298" y="91" fill="var(--ink)">✗</text><rect x="134" y="110" width="40" height="32" rx="7" fill="var(--tint)" stroke="var(--muted)" stroke-width="1.5"/><text x="154" y="131" fill="var(--ink)">✗</text><rect x="182" y="110" width="40" height="32" rx="7" fill="var(--tint)" stroke="var(--muted)" stroke-width="1.5"/><text x="202" y="131" fill="var(--ink)">✗</text><rect x="230" y="110" width="40" height="32" rx="7" fill="var(--tint)" stroke="var(--muted)" stroke-width="1.5"/><text x="250" y="131" fill="var(--ink)">✗</text><rect x="278" y="110" width="40" height="32" rx="7" fill="var(--tint)" stroke="var(--muted)" stroke-width="1.5"/><text x="298" y="131" fill="var(--ink)">✗</text><rect x="134" y="150" width="40" height="32" rx="7" fill="var(--tint)" stroke="var(--muted)" stroke-width="1.5"/><text x="154" y="171" fill="var(--ink)">✗</text><rect x="182" y="150" width="40" height="32" rx="7" fill="var(--tint)" stroke="var(--muted)" stroke-width="1.5"/><text x="202" y="171" fill="var(--ink)">✗</text><rect x="230" y="150" width="40" height="32" rx="7" fill="var(--tint)" stroke="var(--muted)" stroke-width="1.5"/><text x="250" y="171" fill="var(--ink)">✗</text><rect x="278" y="150" width="40" height="32" rx="7" fill="var(--tint)" stroke="var(--muted)" stroke-width="1.5"/><text x="298" y="171" fill="var(--ink)">✗</text></g>
  <path d="M326 95L346 95" stroke="var(--muted)" stroke-width="2"/>
  <g font-size="13" fill="var(--ink)"><text x="350" y="80">✓ more likely</text><text x="350" y="104">✗ less likely</text><text x="350" y="128" fill="var(--muted)">vs group average</text></g>
</svg>"""

SL_PICTURE = """<svg viewBox="0 0 480 190" role="img" aria-label="Two rectangles with the same area: a tall, narrow one for Gopher (big model, little data) and a short, wide one for Chinchilla (smaller model, much more data).">
  <g font-size="14" fill="var(--ink)"><text x="4" y="16" font-weight="600">Same compute = same area</text></g>
  <rect x="20" y="30" width="44" height="150" rx="6" fill="var(--tint)" stroke="var(--muted)" stroke-width="1.5"/>
  <text x="76" y="60" font-size="13" fill="var(--ink)">Gopher</text><text x="76" y="78" font-size="12" fill="var(--muted)">280B params</text><text x="76" y="94" font-size="12" fill="var(--muted)">300B tokens</text>
  <rect x="190" y="142" width="280" height="38" rx="6" fill="var(--tint)" stroke="var(--c)" stroke-width="1.5"/>
  <text x="190" y="114" font-size="13" fill="var(--ink)">Chinchilla: 70B params, 1.4T tokens</text><text x="190" y="132" font-size="12" fill="var(--muted)">wins on almost every task</text>
  <text x="4" y="186" font-size="11" fill="var(--muted)">↑ model size</text><text x="400" y="132" font-size="11" fill="var(--muted)">tokens →</text>
</svg>"""

IG_PICTURE = """<svg viewBox="0 0 480 190" role="img" aria-label="Three steps: people write example answers for supervised fine-tuning, people rank answers to train a reward model, then reinforcement learning optimises the model against the reward model.">
  <g font-size="14" fill="var(--ink)" font-weight="600"><text x="10" y="18">1 · Show</text><text x="170" y="18">2 · Rank</text><text x="330" y="18">3 · Optimise</text></g>
  <g fill="var(--tint)" stroke-width="1.5"><rect x="10" y="34" width="130" height="120" rx="10" stroke="var(--muted)"/><rect x="170" y="34" width="130" height="120" rx="10" stroke="var(--muted)"/><rect x="330" y="34" width="140" height="120" rx="10" stroke="var(--c)"/></g>
  <g font-size="12" fill="var(--ink)"><text x="22" y="62">people write</text><text x="22" y="80">good answers</text><text x="22" y="112" fill="var(--muted)">fine-tune GPT-3</text><text x="22" y="130" fill="var(--muted)">(SFT)</text>
  <text x="182" y="62">people rank</text><text x="182" y="80">A &gt; C &gt; B &gt; D</text><text x="182" y="112" fill="var(--muted)">train a reward</text><text x="182" y="130" fill="var(--muted)">model</text>
  <text x="342" y="62">PPO: maximise</text><text x="342" y="80">reward − KL</text><text x="342" y="112" fill="var(--muted)">stay close to</text><text x="342" y="130" fill="var(--muted)">the SFT model</text></g>
  <path d="M140 94h30M300 94h30" stroke="var(--muted)" stroke-width="2"/>
  <text x="10" y="180" font-size="12" fill="var(--muted)">Result: a 1.3B InstructGPT preferred to the 175B GPT-3</text>
</svg>"""

LORA_PICTURE = """<svg viewBox="0 0 480 190" role="img" aria-label="A large frozen weight matrix W next to a thin trainable path: a tall narrow matrix B times a short wide matrix A, whose outputs are added.">
  <g font-size="14" fill="var(--ink)" font-weight="600"><text x="10" y="18">Frozen</text><text x="250" y="18">Trained</text></g>
  <rect x="10" y="30" width="150" height="150" rx="8" fill="var(--tint)" stroke="var(--muted)" stroke-width="1.5"/><text x="85" y="100" font-size="15" text-anchor="middle" fill="var(--ink)">W₀</text><text x="85" y="122" font-size="12" text-anchor="middle" fill="var(--muted)">d × d, frozen</text>
  <text x="196" y="110" font-size="22" fill="var(--muted)">+</text>
  <rect x="250" y="30" width="24" height="150" rx="5" fill="var(--tint)" stroke="var(--c)" stroke-width="1.5"/><text x="262" y="196" font-size="12" text-anchor="middle" fill="var(--ink)">B</text>
  <text x="288" y="110" font-size="18" fill="var(--muted)">×</text>
  <rect x="310" y="93" width="150" height="24" rx="5" fill="var(--tint)" stroke="var(--c)" stroke-width="1.5"/><text x="385" y="138" font-size="12" text-anchor="middle" fill="var(--ink)">A (r × d)</text>
  <text x="310" y="60" font-size="12" fill="var(--muted)">rank r, often 1–16</text>
</svg>"""

RIT_PICTURE = """<svg viewBox="0 0 480 200" role="img" aria-label="Retrieved chunks act as pins in two document trees. Only the pinned sections and their ancestors are shown, and the agent reads one of them.">
  <g font-size="14" fill="var(--ink)" font-weight="600"><text x="10" y="18">1. Retrieve chunks</text><text x="250" y="18">2. Show the sub-tree, agent reads</text></g>
  <g stroke="var(--muted)" stroke-width="1.4" fill="none"><path d="M60 58 L30 98 M60 58 L95 98 M95 120 L95 150"/><path d="M180 58 L150 98 M180 58 L210 98 M210 120 L210 150"/></g>
  <g fill="var(--tint)" stroke="var(--muted)" stroke-width="1.3"><rect x="30" y="38" width="60" height="20" rx="5"/><rect x="10" y="98" width="40" height="22" rx="5"/><rect x="75" y="98" width="40" height="22" rx="5"/><rect x="75" y="150" width="40" height="22" rx="5"/><rect x="150" y="38" width="60" height="20" rx="5"/><rect x="130" y="98" width="40" height="22" rx="5"/><rect x="190" y="98" width="40" height="22" rx="5"/><rect x="190" y="150" width="40" height="22" rx="5"/></g>
  <g fill="var(--c)"><circle cx="88" cy="182" r="4"/><circle cx="100" cy="182" r="4"/><circle cx="208" cy="182" r="4"/><circle cx="30" cy="130" r="4"/></g>
  <g stroke="var(--c)" stroke-width="1.4" fill="none"><path d="M300 58 L300 98 M300 120 L300 150"/><path d="M410 58 L410 98 M410 120 L410 150"/></g>
  <g fill="var(--tint)" stroke="var(--c)" stroke-width="1.5"><rect x="265" y="38" width="70" height="20" rx="5"/><rect x="280" y="98" width="40" height="22" rx="5"/><rect x="375" y="38" width="70" height="20" rx="5"/><rect x="390" y="98" width="40" height="22" rx="5"/><rect x="390" y="150" width="40" height="22" rx="5"/></g>
  <rect x="280" y="150" width="40" height="22" rx="5" fill="var(--tint)" stroke="var(--ink)" stroke-width="2.4"/>
  <g font-size="11" fill="var(--muted)" text-anchor="middle"><text x="300" y="52">v2 guide</text><text x="410" y="52">v1 guide</text></g>
  <text x="300" y="192" font-size="12" text-anchor="middle" fill="var(--ink)" font-weight="600">read</text>
</svg>"""

PAPER_PLANS = {
    "papers/rit-rag": {
        "analogy": "Think of a huge library with a search kiosk. The kiosk drops pins on the shelves where matching pages sit, but a pinned page on its own doesn't say which edition of a book it's from. So instead of handing you the loose pages, a librarian shows you each pinned page's spot in its book's table of contents, edition and chapter included. You pick the right one and read that section.",
        "picture": RIT_PICTURE,
        "caption": "Retrieved chunks pick the sections. Only those sections and their ancestors are shown, and the agent decides what to read.",
        "problem": ["example", "c1"],
        "play": {"lab": "subLab", "chapter": "c5",
                 "try": "<b>Try it.</b> Change how many sections are kept, then switch the ancestors off, and watch what the agent would see.",
                 "why": "<b>Notice:</b> keep only one section and the right one is cut, because a v1 lookalike scores higher. Turn ancestors off and the two \"Server setup\" sections look identical. Ancestors are what tell them apart."},
        "how": ["c2", "c3", "c4", "c5"],
        "found": ["c6", "c7", "c8"],
        "limits": ["c9"],
        "changed_chapters": ["c10"],
        "verdict": ["c12"],
        "reference": ["c11", "src"],
        "hidden": ["iv"],
        "changed_html": """<p>The paper came out in October 2026, so it's too early to say what it changed. Its lasting idea is that a corpus's own structure, its tables of contents and sitemaps, can be a navigation tool at any scale, once retrieval picks the few branches worth showing.</p>
<p><b>What to remember.</b> Retrieve broadly, score each section by its best chunk, show the agent those sections plus their ancestors, and let it choose what to read or search again. It wins most where many structured documents look alike.</p>""",
        "strip": [r'<h3>Try it: build the sub-forest</h3>\s*'],
        "edits": [],
    },
    "papers/lora": {
        "analogy": "Think of a huge printed encyclopedia that needs a few corrections for each customer. Reprinting the whole book for every customer is absurd. Instead you keep one copy and give each customer a thin booklet of corrections that you apply on top. LoRA's A and B matrices are that booklet.",
        "picture": LORA_PICTURE,
        "caption": "LoRA keeps the pretrained weights frozen and learns the update as two thin matrices, B × A.",
        "problem": ["example", "c1"],
        "play": {"lab": "paramLab", "chapter": "c5",
                 "try": "<b>Try it.</b> Pick a model and a rank, and see how many numbers LoRA trains compared with full fine-tuning, and how big the adapter file is.",
                 "why": "<b>Notice:</b> on GPT-3 with rank 4, LoRA trains about 19 million numbers instead of 175 billion, and the adapter is a file of tens of megabytes. That's why one base model can serve hundreds of tuned versions."},
        "how": ["c2", "c3", "c4", "c5", "c6"],
        "found": ["c7", "c8"],
        "limits": ["c9"],
        "changed_chapters": ["c10"],
        "verdict": ["c12"],
        "reference": ["c11", "src"],
        "hidden": ["iv"],
        "changed_html": """<p>LoRA made fine-tuning cheap enough for anyone with one GPU, and with QLoRA, for models of tens of billions of parameters. It became the default way to customise open models, and serving one base model with many swappable adapters became a standard product pattern.</p>
<p><b>What to remember.</b> Freeze W, learn ΔW = BA with a small rank, start B at zero, scale by α/r, and merge BA into W for serving. It matches full fine-tuning on most adaptation tasks, but can fall short when teaching a lot of genuinely new knowledge.</p>""",
        "strip": [r'<h3>Try it: size an adapter</h3>\s*'],
        "edits": [],
    },
    "papers/instructgpt": {
        "analogy": "Think of training a new support agent. First they shadow experts and copy their replies. Then a supervisor learns what customers rate highly. Finally the agent practises on new tickets, getting feedback from the supervisor's judgement, but is told not to stray far from what the experts taught.",
        "picture": IG_PICTURE,
        "caption": "The three steps of RLHF as InstructGPT ran them. Steps 2 and 3 can repeat with fresh rankings.",
        "problem": ["example", "c1"],
        "play": {"lab": "klLab", "chapter": "c5",
                 "try": "<b>Try it.</b> RL pushes the model to score well with the reward model, while a KL penalty pulls it back towards the SFT model. Slide the penalty down to zero and watch what happens to true quality.",
                 "why": "<b>Notice:</b> the reward model's score keeps climbing as the policy drifts, but true quality peaks and then falls. That gap is reward hacking, and the KL penalty is what stops the policy from chasing it."},
        "how": ["c2", "c3", "c4", "c5", "c6"],
        "found": ["c7", "c8", "c9"],
        "limits": ["c10"],
        "changed_chapters": ["c11"],
        "verdict": ["c13"],
        "reference": ["c12", "src"],
        "hidden": ["iv"],
        "changed_html": """<p>InstructGPT showed that a small amount of human feedback changes behaviour more than a 100× bigger model, for a fraction of the compute. ChatGPT followed eight months later, built the same way, and SFT then preference optimisation became the standard way to turn a base model into an assistant.</p>
<p><b>What to remember.</b> Fine-tune on demonstrations, train a reward model on rankings with a Bradley–Terry loss, then optimise it with PPO while a KL penalty keeps the model close to SFT. Later methods such as DPO and rule-based rewards simplify or replace parts of this pipeline, but keep its shape.</p>""",
        "strip": [r'<h3>Try it: why the KL penalty is there</h3>\s*'],
        "edits": [],
    },
    "papers/scaling-laws-and-chinchilla": {
        "analogy": "Think of a fixed budget for a student: you can pay for a bigger brain or more books, but not both. Kaplan said buy mostly brain. Chinchilla showed you should split it evenly: every time the brain doubles, double the books too.",
        "picture": SL_PICTURE,
        "caption": "Illustrative. Training compute is about 6 × parameters × tokens, so a fixed budget is a fixed area: tall and narrow, or short and wide.",
        "problem": ["example", "c1"],
        "play": {"lab": "isoLab", "chapter": "c6",
                 "try": "<b>Try it.</b> You have Gopher's compute budget. Drag the model size and see how many tokens you can afford and what loss Chinchilla's formula predicts.",
                 "why": "<b>Notice:</b> the loss curve is a valley. Gopher's 280B model sits up the right-hand slope with barely one token per parameter; a smaller model trained on more data reaches lower loss for the same compute."},
        "how": ["c2", "c3", "c4", "c5", "c6", "c7"],
        "found": ["c8", "c9", "c10"],
        "limits": ["c11"],
        "verdict": ["c13"],
        "reference": ["c12", "src"],
        "hidden": ["iv"],
        "changed_html": """<p>Chinchilla changed how every lab sizes a model: about 20 training tokens per parameter became the default for compute-optimal training, and data, not just parameters, became the thing to scale. Later models went further, training small models on far more tokens because they are cheaper to serve.</p>
<p><b>What to remember.</b> Loss falls as a predictable power law, training compute is about 6ND, and for a fixed budget you should grow model size and data together. Count inference cost too, and the best model gets smaller still.</p>""",
        "strip": [r'<h3>Try it: spend one budget</h3>\s*'],
        "edits": [],
    },
    "papers/deepseek-r1": {
        "analogy": "Think of learning chess. One way is to copy grandmasters' games move by move. The other is to play thousands of games and only be told who won. R1-Zero did the second: it was told only whether its final answer was right, and it worked out for itself that thinking longer and checking its work wins more often.",
        "picture": R1_PICTURE,
        "caption": "Illustrative. GRPO samples a group of answers, checks each, and scores every answer against the group's average.",
        "problem": ["example", "c1"],
        "play": {"lab": "grpoLab", "chapter": "c4",
                 "try": "<b>Try it.</b> The model wrote 16 answers to one maths question. Change how many were right and watch each answer's advantage.",
                 "why": "<b>Notice:</b> when all 16 answers are right, or all wrong, every advantage is 0 and the question teaches nothing. GRPO learns most from questions the model only sometimes solves."},
        "how": ["c2", "c3", "c4", "c5", "c7", "c8"],
        "found": ["c6", "c9", "c10", "c11"],
        "limits": ["c12"],
        "changed_chapters": ["c13"],
        "verdict": ["c15"],
        "reference": ["c14", "src"],
        "hidden": ["iv"],
        "changed_html": """<p>R1 was the first openly released model to match OpenAI's o1 on maths and code, with its weights, its method and six distilled small models. Reinforcement learning on rewards a program can check became a standard post-training stage, and GRPO, with fixes such as DAPO and Dr. GRPO, became the default algorithm for it.</p>
<p><b>What to remember.</b> Reward only checkable answers, compare each answer with its group instead of a critic, and a large base model learns to reason on its own. Then add a little SFT for readability, and distil the result into small models.</p>""",
        "strip": [r'<h3>Try it: what one question teaches</h3>\s*'],
        "edits": [],
    },
    "papers/harness-engineering": {
        "analogy": "Think of an engine on a workbench. It has all the power, but it goes nowhere until you build a car around it, with steering, brakes and a fuel gauge. The model is the engine. The harness is everything else, and this paper opens up eleven real cars to see how they are built.",
        "picture": HARNESS_PICTURE,
        "caption": "The paper's seven subsystems around the model. Every system in the study takes a position on all seven.",
        "problem": ["example", "c1"],
        "play": {"lab": "stuckLab", "chapter": "c6",
                 "try": "<b>Try it.</b> Your agent keeps running the same test without changing anything. Drag the slider to repeat the call, and see when each real agent steps in.",
                 "why": "<b>Notice:</b> some production agents never step in at all. The paper still calls them production-quality, and that's why it warns against over-engineering stuck detection."},
        "how": ["c2", "c3", "c5", "c6", "c7", "c8", "c9", "c10", "c11", "c12"],
        "found": ["c13", "c15"],
        "limits": ["c16"],
        "verdict": ["c18"],
        "changed_chapters": ["c14"],
        "reference": ["c4", "c17", "src"],
        "hidden": ["iv"],
        "changed_html": """<p>The paper is only a few months old, so it's too early to say what it changed. What it gives you today is a shared map: one vocabulary for parts that every agent has, and evidence from real source code instead of opinion.</p>
<p><b>What to remember.</b> A coding agent is a small loop surrounded by a large amount of engineering whose job is not to make the model smarter but to make it safe, affordable, recoverable and extensible. The field converged fast: the same seven parts, hand-rolled loops, deterministic retrieval, threshold compaction, coordinator–worker sub-agents and skills. And it copies itself: Codex adopted Claude Code's hook vocabulary verbatim; Hermes' code comments credit OpenCode, Codex and OpenClaw <span class="src"><a href="https://arxiv.org/pdf/2609.00006#page=62" target="_blank" rel="noopener">p. 62</a></span>.</p>
<h3>Since the paper</h3>
<p>Gemini CLI's consumer tier was retired in June 2026 in a move toward the closed-source Antigravity CLI, so the paper's v0.50.0 pin captures the last major open-source state of that lineage (p. 8). Controlled harness × model studies have started (see the update card under What they found, in the Results tab).</p>""",
        "edits": [
            ("Every chapter below shows which part", "The Method tab shows which part"),
            ("As chapter 13 shows, no production", "As the Results tab shows, no production"),
            ("Each system reacts differently. Drag the slider to repeat the same call.", "Each system reacts differently, and you can try that in the Play section of the Gist tab."),
            ("<h2>What to remember, and how far to trust it</h2>", "<h2>How far to trust it</h2>"),
            ("Interview-angle reading:", "Further reading:"),
            ("<h2>A minimum viable harness in about 90 lines</h2>", "<h2>What the authors recommend</h2>"),
            ('<details class="deep"><summary>Go deeper: all 18 recommendations in one list</summary>', '<details class="deep" open><summary>All 18 recommendations</summary>'),
            ('Deliberately omitted, because the right answer depends on context:', 'The paper closes with these 18 recommendations and a 90-line scaffold that implements 10 of them (Listing 3, p. 71–72). The scaffold deliberately omits, because the right answer depends on context:'),
        ],
        "strip": [
            r'<p><b>The lesson\.</b>.*?</p>\s*',
            r'<h3>Since the paper</h3>\s*<p>.*?</p>\s*',
            r'<p>The paper closes with a scaffold.*?</ol>\s*</div>\s*',
        ],
        "tldr_replace": [("draw a harness from memory, explain how real agents handle loops, context, tools, safety, sub-agents and extensions, and answer agent-design interview questions with concrete examples", "draw a harness from memory, and explain how real agents handle loops, context, tools, safety, sub-agents and extensions")],
    },
    "papers/context-language-models": {
        "analogy": "A normal agent is like a person who can only add lines to the bottom of a notebook, while an assistant occasionally tears pages out and replaces them with a summary. A Context Language Model is the person holding the eraser and pen. They cross out stale notes, rewrite a messy page, and keep one important quote exactly as written.",
        "picture_chapter": "flow",
        "problem": ["problem", "why"],
        "how": ["approach", "challenges"],
        "found": ["results"],
        "found_first_figure": True,
        "limits": ["critique"],
        "changed_chapters": ["future"],
        "verdict": ["verdict"],
        "reference": ["related", "terms"],
        "hidden": ["interview"],
        "changed_html": """<p>The paper came out in September 2026, so it's too early to say what it changed. Its lasting claim is the shift in who controls memory: the model edits its own context directly, instead of outside code deciding what to keep.</p>
<p><b>What to remember.</b> Letting the model edit its context can beat fixed rules on long tasks while using less compute, but the gain is largest at small context budgets, and editable context is also a new safety risk.</p>""",
        "strip": [r'<div class="analogy">.*?</div>\s*'],
        "edits": [],
    },
    "papers/attention-is-all-you-need": {
        "analogy": "Think of a meeting. In a recurrent model, a message passes from person to person down a line, and it fades on the way. With attention, everyone in the room can hear everyone else directly, and each person decides who to listen to.",
        "picture": AIAYN_PICTURE,
        "caption": "Illustrative. A recurrent model reads a sentence in order. Attention connects every word in one step.",
        "problem": ["example", "c1"],
        "play": {"lab": "attnLab", "chapter": "c3",
                 "try": "<b>Try it.</b> The word \"its\" is looking for what it refers to. Change the key size, then switch off the scaling.",
                 "why": "<b>Notice:</b> without dividing by √d<sub>k</sub>, bigger keys make softmax pick one word almost completely, and the head stops learning. That one division is why the paper calls it <i>scaled</i> dot-product attention."},
        "how": ["c2", "c3", "c4", "c5", "c6", "c7"],
        "found": ["c8", "c9", "c10"],
        "limits": ["c11"],
        "changed_chapters": ["c12"],
        "verdict": ["c14"],
        "reference": ["c13", "src"],
        "hidden": ["iv"],
        "changed_html": """<p>Training could now run in parallel across a whole sequence, and any two words were one step apart. Within two years the same blocks, split into encoder-only and decoder-only models, became BERT and GPT, and the architecture now underlies almost every large language model.</p>
<p><b>What to remember.</b> Attention alone, with multiple heads, position signals and residual layers, replaced recurrence. The core equation, softmax(QK<sup>T</sup>/√d<sub>k</sub>)V, is still the heart of today's models.</p>""",
        "strip": [r'<h3>Try it: what "its" attends to</h3>\s*'],
        "edits": [],
    },
}

from maths_plans import MATHS_PLANS  # noqa: E402
from ml_plans import ML_PLANS  # noqa: E402
from dl_plans import DL_PLANS  # noqa: E402
from nlp_plans import NLP_PLANS  # noqa: E402
from llm_plans import LLM_PLANS  # noqa: E402
from ai_plans import AI_PLANS, SD_PLANS  # noqa: E402
from design_plans import DESIGN_PLANS  # noqa: E402
from ab_plans import AB_PLANS  # noqa: E402
from la_plans import LA_PLANS  # noqa: E402
from calc_plans import CALC_PLANS  # noqa: E402
from prob_plans import PROB_PLANS  # noqa: E402
from stat_plans import STAT_PLANS  # noqa: E402
from info_plans import INFO_PLANS  # noqa: E402
from ml2_plans import ML2_PLANS  # noqa: E402
from dl2_plans import DL2_PLANS  # noqa: E402
from nlp2_plans import NLP2_PLANS  # noqa: E402
from llm2_plans import LLM2_PLANS  # noqa: E402
from ab2_plans import AB2_PLANS  # noqa: E402
from rag2_plans import RAG2_PLANS  # noqa: E402
from inf2_plans import INF2_PLANS  # noqa: E402
from pe2_plans import PE2_PLANS  # noqa: E402
from ops2_plans import OPS2_PLANS  # noqa: E402
from ag2_plans import AG2_PLANS  # noqa: E402

PLANS.update(MATHS_PLANS)
PLANS.update(ML_PLANS)
PLANS.update(DL_PLANS)
PLANS.update(NLP_PLANS)
PLANS.update(LLM_PLANS)
PLANS.update(AI_PLANS)
PLANS.update(SD_PLANS)
PLANS.update(DESIGN_PLANS)
PLANS.update(AB_PLANS)
PLANS.update(LA_PLANS)
PLANS.update(CALC_PLANS)
PLANS.update(PROB_PLANS)
PLANS.update(STAT_PLANS)
PLANS.update(INFO_PLANS)
PLANS.update(ML2_PLANS)
PLANS.update(DL2_PLANS)
PLANS.update(NLP2_PLANS)
PLANS.update(LLM2_PLANS)
PLANS.update(AB2_PLANS)
PLANS.update(RAG2_PLANS)
PLANS.update(INF2_PLANS)
PLANS.update(PE2_PLANS)
PLANS.update(OPS2_PLANS)
PLANS.update(AG2_PLANS)

from mech_interp_plans import MECH_PLANS  # noqa: E402
PAPER_PLANS.update(MECH_PLANS)
from mi_plans import MI_PLANS  # noqa: E402
PLANS.update(MI_PLANS)

# Applied Evals (15 Nov 2026): new lessons, plus the eval pages moved in from RAG, Agentic AI and Fundamentals.
from ev_plans import EV_PLANS  # noqa: E402
PLANS.update(EV_PLANS)
PLANS["ai-engineering/rag-evals"] = PLANS.pop("ai-engineering/evaluating-llm-apps")
PLANS["ai-engineering/llm-as-a-judge"] = PLANS.pop("fundamentals/llm-as-a-judge")
PLANS["ai-engineering/llm-as-a-judge"]["how"] = PLANS["ai-engineering/llm-as-a-judge"]["how"] + ["c4b"]
PLANS["ai-engineering/agent-and-tool-evaluation-metrics"]["practice"] = ["c4b"] + PLANS["ai-engineering/agent-and-tool-evaluation-metrics"]["practice"]

# When each lesson's sources were last checked, for pages whose own text doesn't say. It's the date the lesson
# was written or reviewed in its area's audit (Nov 2026); where an area spanned days, the earliest day is used,
# so the date never claims a later check than happened. Older imported pages keep their own "checked" date.
CHECKED_ON = {}
for _plans, _date in [
    (PLANS, "5 Nov 2026"),  # the first lesson plans and AI/system-design plans, from the 5 Nov site rebuild
    (DESIGN_PLANS, "5 Nov 2026"),
    (MATHS_PLANS, "6 Nov 2026"), (LA_PLANS, "6 Nov 2026"), (CALC_PLANS, "6 Nov 2026"), (PROB_PLANS, "6 Nov 2026"),
    (STAT_PLANS, "6 Nov 2026"), (INFO_PLANS, "6 Nov 2026"), (ML_PLANS, "6 Nov 2026"), (ML2_PLANS, "6 Nov 2026"),
    (DL_PLANS, "6 Nov 2026"), (DL2_PLANS, "6 Nov 2026"),
    (NLP_PLANS, "7 Nov 2026"), (NLP2_PLANS, "7 Nov 2026"), (LLM_PLANS, "7 Nov 2026"), (LLM2_PLANS, "7 Nov 2026"),
    (AB_PLANS, "7 Nov 2026"), (AB2_PLANS, "7 Nov 2026"), (RAG2_PLANS, "7 Nov 2026"), (INF2_PLANS, "7 Nov 2026"),
    (PE2_PLANS, "7 Nov 2026"), (OPS2_PLANS, "7 Nov 2026"), (AG2_PLANS, "7 Nov 2026"),
    (MI_PLANS, "13 Nov 2026"), (EV_PLANS, "15 Nov 2026"),
]:
    for _k in _plans:
        CHECKED_ON[_k] = _date
# keys renamed when the Applied Evals part moved pages in (15 Nov)
CHECKED_ON["ai-engineering/rag-evals"] = CHECKED_ON["ai-engineering/llm-as-a-judge"] = "15 Nov 2026"
