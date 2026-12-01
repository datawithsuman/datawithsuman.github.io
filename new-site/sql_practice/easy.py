"""SQL practice: the 10 Easy questions, rewritten with our own scenarios and data.

Each question keeps the PATTERN of a widely asked interview question (see `based_on`,
internal only, never shown on the site) but uses our own story, tables and rows.
Every `solution` is checked against real Postgres (PGlite) and must return `expected`.
"""

EASY = [
    {
        "id": "E1",
        "slug": "models-and-their-licences",
        "title": "Models and their licences",
        "pattern": "LEFT JOIN keeps rows with no match",
        "based_on": "LC 175 Combine Two Tables",
        "scenario": "Your team keeps a list of models and, separately, a model card for some of them. "
                    "Legal wants every model listed, with its licence where a card exists.",
        "task": "Return every model's name with its licence and release year. "
                "Show NULL when the model has no card. Order by model_id.",
        "setup": """
CREATE TABLE models (model_id INT PRIMARY KEY, name TEXT, params_b NUMERIC);
CREATE TABLE model_cards (card_id INT PRIMARY KEY, model_id INT, licence TEXT, release_year INT);
INSERT INTO models VALUES
  (1, 'orca-7b', 7), (2, 'heron-13b', 13), (3, 'wren-1b', 1.1), (4, 'kite-70b', 70);
INSERT INTO model_cards VALUES
  (10, 1, 'Apache-2.0', 2025), (11, 3, 'MIT', 2026), (12, 9, 'CC-BY-4.0', 2024);
""",
        "columns": ["name", "licence", "release_year"],
        "expected": [
            ["orca-7b", "Apache-2.0", 2025],
            ["heron-13b", None, None],
            ["wren-1b", "MIT", 2026],
            ["kite-70b", None, None],
        ],
        "solution": """
SELECT m.name, c.licence, c.release_year
FROM models m
LEFT JOIN model_cards c ON c.model_id = m.model_id
ORDER BY m.model_id;
""",
        "hint": "Which join keeps every row from the left table, even with no match?",
        "mistake": "An INNER JOIN drops heron-13b and kite-70b, the two models Legal most needs to see.",
        "follow_up": "Card 12 points at model 9, which doesn't exist. How would you list orphan cards like that?",
    },
    {
        "id": "E2",
        "slug": "runs-that-beat-their-parent",
        "title": "Runs that beat their parent",
        "pattern": "self-join (a table joined to itself)",
        "based_on": "LC 181 Employees Earning More Than Their Managers",
        "scenario": "Every training run is forked from a parent run, except the first one. "
                    "You want to know which forks actually improved on the run they came from.",
        "task": "Return runs whose accuracy is strictly higher than their parent's: run_name, accuracy, "
                "parent_name, parent_accuracy. Order by run_id.",
        "setup": """
CREATE TABLE runs (run_id INT PRIMARY KEY, run_name TEXT, accuracy NUMERIC(4,3), parent_run_id INT);
INSERT INTO runs VALUES
  (1, 'base', 0.812, NULL),
  (2, 'base+aug', 0.835, 1),
  (3, 'base+lr-sweep', 0.801, 1),
  (4, 'aug+distill', 0.829, 2),
  (5, 'aug+longer', 0.851, 2),
  (6, 'distill-small', 0.829, 4);
""",
        "columns": ["run_name", "accuracy", "parent_name", "parent_accuracy"],
        "expected": [
            ["base+aug", "0.835", "base", "0.812"],
            ["aug+longer", "0.851", "base+aug", "0.835"],
        ],
        "solution": """
SELECT c.run_name, c.accuracy,
       p.run_name AS parent_name, p.accuracy AS parent_accuracy
FROM runs c
JOIN runs p ON p.run_id = c.parent_run_id
WHERE c.accuracy > p.accuracy
ORDER BY c.run_id;
""",
        "hint": "Give the table two aliases: one for the child run, one for the parent.",
        "mistake": "Using >= lets distill-small through. It only ties its parent (0.829), it doesn't beat it.",
        "follow_up": "How would you compare each run with the ROOT run (base) instead of its direct parent?",
    },
    {
        "id": "E3",
        "slug": "duplicate-prompts-in-the-eval-set",
        "title": "Duplicate prompts in the eval set",
        "pattern": "GROUP BY + HAVING",
        "based_on": "LC 182 Duplicate Emails",
        "scenario": "Repeated prompts in an eval set count the same case several times and inflate the score. "
                    "Before the next eval run, you want a list of exact duplicates.",
        "task": "Return each prompt_text that appears more than once, with how many copies. "
                "Order by copies (highest first), then prompt_text.",
        "setup": """
CREATE TABLE eval_prompts (prompt_id INT PRIMARY KEY, prompt_text TEXT);
INSERT INTO eval_prompts VALUES
  (1, 'Summarise this contract'),
  (2, 'Translate to French: hello'),
  (3, 'Summarise this contract'),
  (4, 'What is 17 * 23?'),
  (5, 'Translate to French: hello'),
  (6, 'Summarise this contract'),
  (7, 'summarise this contract');
""",
        "columns": ["prompt_text", "copies"],
        "expected": [
            ["Summarise this contract", 3],
            ["Translate to French: hello", 2],
        ],
        "solution": """
SELECT prompt_text, COUNT(*) AS copies
FROM eval_prompts
GROUP BY prompt_text
HAVING COUNT(*) > 1
ORDER BY copies DESC, prompt_text;
""",
        "hint": "Group identical texts, then keep only the groups bigger than one.",
        "mistake": "Putting COUNT(*) > 1 in WHERE fails: WHERE runs before grouping, so filter groups with HAVING.",
        "follow_up": "Row 7 differs only in case. Rewrite the query so 'summarise this contract' counts as a copy too.",
    },
    {
        "id": "E4",
        "slug": "api-keys-never-used",
        "title": "API keys that were never used",
        "pattern": "anti-join (NOT EXISTS)",
        "based_on": "LC 183 Customers Who Never Order",
        "scenario": "Developers sign up for an API key, but some never make a single call. "
                    "The growth team wants to email them a quick-start guide.",
        "task": "Return the user_id and email of users with no rows in api_calls. Order by user_id.",
        "setup": """
CREATE TABLE api_users (user_id INT PRIMARY KEY, email TEXT, signed_up DATE);
CREATE TABLE api_calls (call_id INT PRIMARY KEY, user_id INT, called_at TIMESTAMP, tokens INT);
INSERT INTO api_users VALUES
  (1, 'asha@example.com', '2026-10-02'),
  (2, 'ben@example.com',  '2026-10-05'),
  (3, 'chen@example.com', '2026-10-09'),
  (4, 'dara@example.com', '2026-10-11'),
  (5, 'eli@example.com',  '2026-10-20');
INSERT INTO api_calls VALUES
  (100, 1, '2026-10-02 09:15', 820),
  (101, 1, '2026-10-03 11:40', 1210),
  (102, 3, '2026-10-10 18:05', 430),
  (103, 5, '2026-10-21 07:30', 95),
  (104, 5, '2026-10-21 07:31', 110);
""",
        "columns": ["user_id", "email"],
        "expected": [
            [2, "ben@example.com"],
            [4, "dara@example.com"],
        ],
        "solution": """
SELECT u.user_id, u.email
FROM api_users u
WHERE NOT EXISTS (
  SELECT 1 FROM api_calls c WHERE c.user_id = u.user_id
)
ORDER BY u.user_id;
""",
        "hint": "For each user, ask: does any call row exist for them?",
        "mistake": "Joining the two tables gives users WITH calls, the opposite of what you want. "
                   "A LEFT JOIN works only if you then keep rows where c.user_id IS NULL.",
        "follow_up": "Now find users whose only calls came more than 7 days after they signed up.",
    },
    {
        "id": "E5",
        "slug": "latency-up-from-yesterday",
        "title": "Latency up from yesterday",
        "pattern": "date self-join (compare with the previous calendar day)",
        "based_on": "LC 197 Rising Temperature",
        "scenario": "On-call keeps one p95 latency number per day for the chat endpoint. "
                    "Some days are missing because the metrics job failed.",
        "task": "Return the days whose p95_ms is higher than on the previous CALENDAR day. "
                "If the previous day has no row, the day doesn't count. Return day and p95_ms, ordered by day.",
        "setup": """
CREATE TABLE daily_latency (day DATE PRIMARY KEY, p95_ms INT);
INSERT INTO daily_latency VALUES
  ('2026-11-01', 410), ('2026-11-02', 445), ('2026-11-03', 430),
  ('2026-11-05', 520), ('2026-11-06', 515), ('2026-11-07', 560);
""",
        "columns": ["day", "p95_ms"],
        "expected": [
            ["2026-11-02", 445],
            ["2026-11-07", 560],
        ],
        "solution": """
SELECT t.day, t.p95_ms
FROM daily_latency t
JOIN daily_latency y ON y.day = t.day - 1
WHERE t.p95_ms > y.p95_ms
ORDER BY t.day;
""",
        "hint": "Join each day to the row whose date is exactly one day earlier.",
        "mistake": "LAG(p95_ms) compares with the previous ROW, not the previous day. It wrongly returns "
                   "2026-11-05, because 4 Nov is missing and LAG compares 5 Nov with 3 Nov instead.",
        "follow_up": "How would you return days where latency rose three days in a row?",
    },
    {
        "id": "E6",
        "slug": "chat-sessions-per-user-histogram",
        "title": "How many sessions do users have?",
        "pattern": "aggregate twice (count per user, then count the counts)",
        "based_on": "DataLemur Histogram of Tweets (Twitter)",
        "scenario": "The assistant team wants a histogram for November 2026: how many users had "
                    "1 chat session, how many had 2, and so on.",
        "task": "Using only sessions that started in November 2026, return sessions (per user) and users "
                "(how many users had that many). Order by sessions.",
        "setup": """
CREATE TABLE chat_sessions (session_id INT PRIMARY KEY, user_id INT, started_at TIMESTAMP);
INSERT INTO chat_sessions VALUES
  (1, 1, '2026-11-01 09:00'), (2, 1, '2026-11-03 10:00'), (3, 1, '2026-11-20 21:00'),
  (4, 2, '2026-11-02 08:00'),
  (5, 3, '2026-11-05 12:00'), (6, 3, '2026-11-06 12:30'), (7, 3, '2026-11-30 23:50'),
  (8, 4, '2026-11-10 14:00'), (9, 4, '2026-11-11 15:00'),
  (10, 5, '2026-10-28 09:00'), (11, 5, '2026-10-29 09:00'), (12, 5, '2026-11-15 09:00'),
  (13, 6, '2026-10-12 16:00'),
  (14, 4, '2026-12-01 00:10');
""",
        "columns": ["sessions", "users"],
        "expected": [
            [1, 2],
            [2, 1],
            [3, 2],
        ],
        "solution": """
WITH per_user AS (
  SELECT user_id, COUNT(*) AS sessions
  FROM chat_sessions
  WHERE started_at >= '2026-11-01' AND started_at < '2026-12-01'
  GROUP BY user_id
)
SELECT sessions, COUNT(*) AS users
FROM per_user
GROUP BY sessions
ORDER BY sessions;
""",
        "hint": "First count sessions per user. Then group by that count.",
        "mistake": "Filtering with started_at <= '2026-11-30' drops session 7 (23:50 on 30 Nov). "
                   "Use >= the 1st and < the 1st of next month.",
        "follow_up": "Users with zero November sessions (user 6) are missing. How would you add a 0 bucket?",
    },
    {
        "id": "E7",
        "slug": "candidates-with-every-skill",
        "title": "Candidates with every required skill",
        "pattern": "WHERE IN + HAVING COUNT(DISTINCT) = n",
        "based_on": "DataLemur Data Science Skills (LinkedIn)",
        "scenario": "An ML engineer role needs Python, PyTorch and SQL. The skills table has one row per "
                    "candidate per skill, and the import sometimes repeats a row.",
        "task": "Return the candidate_id of every candidate who has all three skills. Order by candidate_id.",
        "setup": """
CREATE TABLE candidate_skills (candidate_id INT, skill TEXT);
INSERT INTO candidate_skills VALUES
  (1, 'Python'), (1, 'PyTorch'), (1, 'SQL'), (1, 'Docker'),
  (2, 'Python'), (2, 'SQL'),
  (3, 'PyTorch'), (3, 'SQL'), (3, 'Python'),
  (4, 'Python'), (4, 'Python'), (4, 'PyTorch'),
  (5, 'TensorFlow'), (5, 'SQL'), (5, 'Python');
""",
        "columns": ["candidate_id"],
        "expected": [[1], [3]],
        "solution": """
SELECT candidate_id
FROM candidate_skills
WHERE skill IN ('Python', 'PyTorch', 'SQL')
GROUP BY candidate_id
HAVING COUNT(DISTINCT skill) = 3
ORDER BY candidate_id;
""",
        "hint": "Keep only the three skills, then check each candidate has three DIFFERENT ones.",
        "mistake": "COUNT(*) = 3 wrongly passes candidate 4: 'Python' twice plus 'PyTorch' is three rows, but no SQL.",
        "follow_up": "Return candidates missing exactly one of the three skills, and which one is missing.",
    },
    {
        "id": "E8",
        "slug": "datasets-never-trained-on",
        "title": "Datasets nobody trained on",
        "pattern": "anti-join, and the NOT IN + NULL trap",
        "based_on": "DataLemur Page With No Likes (Facebook)",
        "scenario": "Storage is expensive. You want to archive datasets that no training run has ever used. "
                    "Runs on synthetic data have a NULL dataset_id.",
        "task": "Return dataset_id and name for datasets not used by any training run. Order by dataset_id.",
        "setup": """
CREATE TABLE datasets (dataset_id INT PRIMARY KEY, name TEXT);
CREATE TABLE training_runs (run_id INT PRIMARY KEY, dataset_id INT);
INSERT INTO datasets VALUES
  (1, 'support-tickets-v1'), (2, 'support-tickets-v2'), (3, 'invoices-ocr'),
  (4, 'call-transcripts'), (5, 'legal-clauses');
INSERT INTO training_runs VALUES
  (10, 2), (11, 2), (12, 3), (13, NULL), (14, 5);
""",
        "columns": ["dataset_id", "name"],
        "expected": [
            [1, "support-tickets-v1"],
            [4, "call-transcripts"],
        ],
        "solution": """
SELECT d.dataset_id, d.name
FROM datasets d
WHERE NOT EXISTS (
  SELECT 1 FROM training_runs r WHERE r.dataset_id = d.dataset_id
)
ORDER BY d.dataset_id;
""",
        "hint": "Run 13 has a NULL dataset_id. Think about what NULL does inside NOT IN.",
        "mistake": "WHERE dataset_id NOT IN (SELECT dataset_id FROM training_runs) returns NO rows. "
                   "x NOT IN (..., NULL) is never true, so one NULL hides every answer. Use NOT EXISTS.",
        "follow_up": "Which datasets were last used more than 90 days ago? (Add a started_at column.)",
    },
    {
        "id": "E9",
        "slug": "suggestion-acceptance-rate",
        "title": "Acceptance rate of AI suggestions",
        "pattern": "conditional aggregation (COUNT ... FILTER), avoid integer division",
        "based_on": "DataLemur App Click-through Rate (Facebook)",
        "scenario": "Three AI features show suggestions. Each time one is shown, a 'shown' event is logged; "
                    "if the user takes it, an 'accepted' event is logged too.",
        "task": "For 2026 only, return each feature and its acceptance_pct = 100 × accepted ÷ shown, "
                "rounded to 2 decimals. Order by feature.",
        "setup": """
CREATE TABLE suggestion_events (event_id INT PRIMARY KEY, feature TEXT, event_type TEXT, event_time TIMESTAMP);
INSERT INTO suggestion_events VALUES
  (1,  'autocomplete', 'shown',    '2026-01-04 10:00'),
  (2,  'autocomplete', 'accepted', '2026-01-04 10:00'),
  (3,  'autocomplete', 'shown',    '2026-02-11 09:30'),
  (4,  'autocomplete', 'shown',    '2026-03-02 14:10'),
  (5,  'autocomplete', 'shown',    '2026-03-02 14:12'),
  (6,  'autocomplete', 'shown',    '2025-12-30 08:00'),
  (7,  'autocomplete', 'accepted', '2025-12-30 08:00'),
  (8,  'autocomplete', 'shown',    '2025-12-31 08:00'),
  (9,  'autocomplete', 'accepted', '2025-12-31 08:01'),
  (10, 'smart-reply',  'shown',    '2026-05-05 12:00'),
  (11, 'smart-reply',  'accepted', '2026-05-05 12:00'),
  (12, 'smart-reply',  'shown',    '2026-05-06 12:00'),
  (13, 'smart-reply',  'accepted', '2026-05-06 12:01'),
  (14, 'smart-reply',  'shown',    '2026-06-01 18:00'),
  (15, 'summarise',    'shown',    '2026-07-07 07:00'),
  (16, 'summarise',    'shown',    '2026-07-08 07:00');
""",
        "columns": ["feature", "acceptance_pct"],
        "expected": [
            ["autocomplete", "25.00"],
            ["smart-reply", "66.67"],
            ["summarise", "0.00"],
        ],
        "solution": """
SELECT feature,
       ROUND(100.0 * COUNT(*) FILTER (WHERE event_type = 'accepted')
             / NULLIF(COUNT(*) FILTER (WHERE event_type = 'shown'), 0), 2) AS acceptance_pct
FROM suggestion_events
WHERE event_time >= '2026-01-01' AND event_time < '2027-01-01'
GROUP BY feature
ORDER BY feature;
""",
        "hint": "Count accepted and shown separately inside one GROUP BY.",
        "mistake": "COUNT(...) / COUNT(...) is integer division in Postgres: 1 / 4 = 0. "
                   "Multiply by 100.0 first so the maths is decimal.",
        "follow_up": "Without the 2026 filter, autocomplete looks much better (50%). Why does that matter?",
    },
    {
        "id": "E10",
        "slug": "days-between-first-and-last-deploy",
        "title": "Days between first and last deploy",
        "pattern": "MIN/MAX per group + date arithmetic",
        "based_on": "DataLemur Average Post Hiatus Part 1 (Facebook)",
        "scenario": "The platform team wants to know how long each service has been shipping in 2026: "
                    "the gap between its first and last deploy of the year.",
        "task": "For deploys in 2026 only, return each service with at least two deploys and days_between "
                "(calendar days from first to last deploy). Order by days_between (highest first), then service.",
        "setup": """
CREATE TABLE deployments (deploy_id INT PRIMARY KEY, service TEXT, deployed_at TIMESTAMP);
INSERT INTO deployments VALUES
  (1, 'search-api', '2025-12-28 16:00'),
  (2, 'search-api', '2026-01-15 10:00'),
  (3, 'search-api', '2026-03-01 09:00'),
  (4, 'search-api', '2026-06-30 17:00'),
  (5, 'embedder',   '2026-02-01 12:00'),
  (6, 'embedder',   '2026-02-11 08:00'),
  (7, 'reranker',   '2025-12-20 11:00'),
  (8, 'reranker',   '2026-04-04 15:00'),
  (9, 'guardrail',  '2025-11-01 09:00'),
  (10, 'guardrail', '2025-12-01 09:00');
""",
        "columns": ["service", "days_between"],
        "expected": [
            ["search-api", 166],
            ["embedder", 10],
        ],
        "solution": """
SELECT service,
       MAX(deployed_at)::date - MIN(deployed_at)::date AS days_between
FROM deployments
WHERE deployed_at >= '2026-01-01' AND deployed_at < '2027-01-01'
GROUP BY service
HAVING COUNT(*) >= 2
ORDER BY days_between DESC, service;
""",
        "hint": "Filter to 2026 first, then take MIN and MAX per service.",
        "mistake": "Subtracting timestamps gives an interval ('9 days 20:00' for embedder), not whole days. "
                   "Cast to ::date first. And without the 2026 filter, reranker and guardrail sneak in with 2025 deploys.",
        "follow_up": "Return the AVERAGE gap between consecutive deploys per service (hint: LAG).",
    },
]
