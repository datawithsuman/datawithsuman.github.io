"""SQL practice: the 30 Medium questions, rewritten with our own scenarios and data.
Same fields as easy.py. `expected` may be left out: make_questions.mjs then computes it from the
solution and prints it, and it is reviewed by hand before publishing."""

MEDIUM = [
    {
        "id": "M1", "slug": "second-highest-gpu-price", "title": "Second-highest GPU price",
        "pattern": "DISTINCT + OFFSET, wrapped so 'none' returns NULL", "based_on": "LC 176 Second Highest Salary",
        "scenario": "Procurement compares hourly prices for the same GPU across cloud providers. Several providers can quote the same price.",
        "task": "Return one row with one column, second_highest: the second-highest DISTINCT hourly_usd for gpu 'H100'. If there isn't one, return NULL (still one row).",
        "setup": """
CREATE TABLE gpu_offers (offer_id INT PRIMARY KEY, provider TEXT, gpu TEXT, hourly_usd NUMERIC(6,2));
INSERT INTO gpu_offers VALUES
  (1, 'nimbus', 'H100', 4.10), (2, 'stratus', 'H100', 3.50), (3, 'cirrus', 'H100', 4.10),
  (4, 'cumulus', 'H100', 2.99), (5, 'nimbus', 'A100', 5.00);
""",
        "solution": """
SELECT (
  SELECT DISTINCT hourly_usd
  FROM gpu_offers
  WHERE gpu = 'H100'
  ORDER BY hourly_usd DESC
  OFFSET 1 LIMIT 1
) AS second_highest;
""",
        "hint": "Remove repeated prices first. Then skip the top one.",
        "mistake": "Without DISTINCT you get 4.10 again (two providers quote it). Without the outer SELECT, 'no second price' returns zero rows instead of a NULL.",
        "follow_up": "Return the second-highest price for EVERY gpu in one query.",
    },
    {
        "id": "M2", "slug": "third-best-score-per-benchmark", "title": "Third-best score per benchmark",
        "pattern": "DENSE_RANK per group, NULL when missing", "based_on": "LC 177 Nth Highest Salary",
        "scenario": "A leaderboard stores one score per model per benchmark. Ties are common. You want the N-th distinct score with N = 3.",
        "task": "For each benchmark, return benchmark and third_score: the third-highest DISTINCT score, or NULL if the benchmark has fewer than three distinct scores. Order by benchmark.",
        "setup": """
CREATE TABLE leaderboard (model TEXT, benchmark TEXT, score NUMERIC(4,1));
INSERT INTO leaderboard VALUES
  ('orca', 'mmlu', 88.1), ('heron', 'mmlu', 86.4), ('wren', 'mmlu', 86.4), ('kite', 'mmlu', 84.0), ('lark', 'mmlu', 80.2),
  ('orca', 'gsm8k', 92.0), ('heron', 'gsm8k', 90.5),
  ('orca', 'humaneval', 75.0), ('heron', 'humaneval', 75.0), ('wren', 'humaneval', 71.0), ('kite', 'humaneval', 70.0);
""",
        "solution": """
WITH ranked AS (
  SELECT benchmark, score,
         DENSE_RANK() OVER (PARTITION BY benchmark ORDER BY score DESC) AS rk
  FROM leaderboard
)
SELECT benchmark, MAX(score) FILTER (WHERE rk = 3) AS third_score
FROM ranked
GROUP BY benchmark
ORDER BY benchmark;
""",
        "hint": "DENSE_RANK gives tied scores the same rank and leaves no gaps.",
        "mistake": "RANK leaves a gap after ties (1, 2, 2, 4), so mmlu has no rank 3 and returns NULL. ROW_NUMBER returns 86.4, a tied second.",
        "follow_up": "Make N a parameter: wrap the query in a SQL function that takes n.",
    },
    {
        "id": "M3", "slug": "rank-hackathon-teams", "title": "Rank the hackathon teams",
        "pattern": "DENSE_RANK", "based_on": "LC 178 Rank Scores",
        "scenario": "Judges scored every team in an internal AI hackathon. Equal scores share a place, and the next place follows straight on.",
        "task": "Return team, score and place (1 = best; ties share a place; no gaps). Order by score (highest first), then team.",
        "setup": """
CREATE TABLE hackathon_scores (team TEXT PRIMARY KEY, score NUMERIC(4,1));
INSERT INTO hackathon_scores VALUES
  ('atlas', 91.5), ('beacon', 88.0), ('comet', 91.5), ('delta', 75.0), ('ember', 88.0), ('flux', 60.5);
""",
        "solution": """
SELECT team, score, DENSE_RANK() OVER (ORDER BY score DESC) AS place
FROM hackathon_scores
ORDER BY score DESC, team;
""",
        "hint": "Which ranking function gives 1, 1, 2, 2, 3?",
        "mistake": "RANK gives 1, 1, 3, 3, 5: it leaves gaps after ties.",
        "follow_up": "Show only teams in the top 2 places.",
    },
    {
        "id": "M4", "slug": "tool-called-three-times-in-a-row", "title": "Tool called three times in a row",
        "pattern": "LAG over ordered rows", "based_on": "LC 180 Consecutive Numbers",
        "scenario": "An agent's trace logs one tool call per step. Calling the same tool three times in a row often means the agent is stuck in a loop.",
        "task": "Return each tool that was called in at least three consecutive steps (consecutive = next rows by step_id; ids can skip numbers). Each tool once, ordered by tool.",
        "setup": """
CREATE TABLE agent_steps (step_id INT PRIMARY KEY, tool TEXT);
INSERT INTO agent_steps VALUES
  (1, 'search'), (2, 'search'), (3, 'search'), (4, 'calculator'), (5, 'search'),
  (6, 'calculator'), (7, 'calculator'), (8, 'calculator'), (9, 'calculator'), (10, 'search'), (11, 'browser');
""",
        "solution": """
SELECT DISTINCT tool
FROM (
  SELECT tool,
         LAG(tool, 1) OVER w AS prev1,
         LAG(tool, 2) OVER w AS prev2
  FROM agent_steps
  WINDOW w AS (ORDER BY step_id)
) t
WHERE tool = prev1 AND tool = prev2
ORDER BY tool;
""",
        "hint": "Compare each row with the one and two rows before it.",
        "mistake": "Self-joining on step_id + 1 breaks when ids skip numbers. Forgetting DISTINCT lists calculator twice (steps 8 and 9).",
        "follow_up": "Return the longest streak length for each tool.",
    },
    {
        "id": "M5", "slug": "best-model-per-team", "title": "Best model per team",
        "pattern": "max per group, keeping ties", "based_on": "LC 184 Department Highest Salary",
        "scenario": "Each team owns several models. For the quarterly review, list each team's best model, and every model tied for best.",
        "task": "Return team (name), model and accuracy for the most accurate model(s) of each team. Include ties. Order by team, then model.",
        "setup": """
CREATE TABLE teams (team_id INT PRIMARY KEY, name TEXT);
CREATE TABLE models (model_id INT PRIMARY KEY, name TEXT, team_id INT, accuracy NUMERIC(4,3));
INSERT INTO teams VALUES (1, 'vision'), (2, 'nlp'), (3, 'speech');
INSERT INTO models VALUES
  (1, 'detr-lite', 1, 0.910), (2, 'segformer', 1, 0.930), (3, 'yolo-x', 1, 0.930),
  (4, 'bert-tiny', 2, 0.880), (5, 'distil-qa', 2, 0.850);
""",
        "solution": """
SELECT t.name AS team, m.name AS model, m.accuracy
FROM models m
JOIN teams t ON t.team_id = m.team_id
WHERE m.accuracy = (SELECT MAX(accuracy) FROM models x WHERE x.team_id = m.team_id)
ORDER BY team, model;
""",
        "hint": "Find each team's max first, then keep every model that equals it.",
        "mistake": "DISTINCT ON (team) or ROW_NUMBER() = 1 keeps only one of the tied models (segformer or yolo-x).",
        "follow_up": "Teams with no models (speech) are missing. Show them with NULLs.",
    },
    {
        "id": "M6", "slug": "day-one-retention", "title": "Day-1 retention",
        "pattern": "first event per user + LEFT JOIN on the next day", "based_on": "LC 550 Game Play Analysis IV",
        "scenario": "Growth tracks day-1 retention: of all users, what share came back on the day right after their first day?",
        "task": "Return one row, day1_retention: the fraction of users who logged in on the day after their first login, rounded to 2 decimals.",
        "setup": """
CREATE TABLE app_logins (user_id INT, login_date DATE);
INSERT INTO app_logins VALUES
  (1, '2026-11-01'), (1, '2026-11-02'),
  (2, '2026-11-01'), (2, '2026-11-01'), (2, '2026-11-03'),
  (3, '2026-11-02'), (3, '2026-11-03'), (3, '2026-11-04'),
  (4, '2026-11-05'),
  (5, '2026-11-03'), (5, '2026-11-04'),
  (6, '2026-11-01'), (6, '2026-11-05'), (6, '2026-11-06');
""",
        "solution": """
WITH first_day AS (
  SELECT user_id, MIN(login_date) AS d
  FROM app_logins
  GROUP BY user_id
)
SELECT ROUND(COUNT(DISTINCT a.user_id)::numeric / COUNT(DISTINCT f.user_id), 2) AS day1_retention
FROM first_day f
LEFT JOIN app_logins a ON a.user_id = f.user_id AND a.login_date = f.d + 1;
""",
        "hint": "Find each user's first day. Then check for a login on first day + 1.",
        "mistake": "Counting ANY two days in a row wrongly includes user 6 (5 and 6 Nov), whose first day was 1 Nov. Dividing two integers gives 0.",
        "follow_up": "Compute day-7 retention for each signup week (cohort).",
    },
    {
        "id": "M7", "slug": "mentors-with-three-mentees", "title": "Mentors with at least three mentees",
        "pattern": "self-join + GROUP BY id + HAVING", "based_on": "LC 570 Managers with at Least 5 Direct Reports",
        "scenario": "Each engineer can have a mentor, who is also an engineer. Names are not unique: there are two Ravis.",
        "task": "Return the name of every engineer who mentors at least three people. Order by name.",
        "setup": """
CREATE TABLE engineers (emp_id INT PRIMARY KEY, name TEXT, mentor_id INT);
INSERT INTO engineers VALUES
  (1, 'Asha', NULL), (2, 'Ben', NULL), (3, 'Ravi', NULL), (4, 'Ravi', NULL),
  (5, 'Chen', 1), (6, 'Dara', 1), (7, 'Eli', 1), (8, 'Femi', 1),
  (9, 'Gita', 2), (10, 'Hugo', 2), (11, 'Ines', 2),
  (12, 'Jo', 3), (13, 'Kai', 3), (14, 'Lin', 4), (15, 'Mo', 4);
""",
        "solution": """
SELECT m.name
FROM engineers e
JOIN engineers m ON m.emp_id = e.mentor_id
GROUP BY m.emp_id, m.name
HAVING COUNT(*) >= 3
ORDER BY m.name;
""",
        "hint": "Group by the mentor's id, not their name.",
        "mistake": "GROUP BY name merges the two Ravis (2 + 2 = 4 mentees) and wrongly returns Ravi.",
        "follow_up": "Also return how many mentees each mentor has.",
    },
    {
        "id": "M8", "slug": "most-collaborators", "title": "Who has the most collaborators?",
        "pattern": "UNION ALL both sides of a pair, then count", "based_on": "LC 602 Friend Requests II",
        "scenario": "On a model hub, a collaboration is stored once: the person who sent the invite and the person who accepted it. Both count it.",
        "task": "Return user_id and collaborators for the user(s) with the most collaborators. If several tie, return them all. Order by user_id.",
        "setup": """
CREATE TABLE collaborations (inviter_id INT, accepter_id INT, accepted_on DATE);
INSERT INTO collaborations VALUES
  (1, 2, '2026-06-01'), (1, 3, '2026-06-02'), (2, 3, '2026-06-03'), (4, 3, '2026-06-09');
""",
        "solution": """
WITH sides AS (
  SELECT inviter_id AS user_id FROM collaborations
  UNION ALL
  SELECT accepter_id FROM collaborations
), counts AS (
  SELECT user_id, COUNT(*) AS collaborators FROM sides GROUP BY user_id
)
SELECT user_id, collaborators
FROM counts
WHERE collaborators = (SELECT MAX(collaborators) FROM counts)
ORDER BY user_id;
""",
        "hint": "Stack the inviter column on top of the accepter column.",
        "mistake": "UNION (without ALL) removes repeated ids, so every user ends up counted once.",
        "follow_up": "Return the top 3 users instead, with ties.",
    },
    {
        "id": "M9", "slug": "checkpoint-tree", "title": "Root, inner or leaf checkpoint?",
        "pattern": "CASE + EXISTS (and the NOT IN + NULL trap)", "based_on": "LC 608 Tree Node",
        "scenario": "Fine-tuned checkpoints form a tree: each has the checkpoint it was trained from, except the base one.",
        "task": "Return ckpt_id and kind: 'Root' (no parent), 'Leaf' (nothing trained from it) or 'Inner' (both). Order by ckpt_id.",
        "setup": """
CREATE TABLE checkpoints (ckpt_id INT PRIMARY KEY, parent_id INT);
INSERT INTO checkpoints VALUES (1, NULL), (2, 1), (3, 1), (4, 2), (5, 2), (6, 5);
""",
        "solution": """
SELECT c.ckpt_id,
       CASE
         WHEN c.parent_id IS NULL THEN 'Root'
         WHEN EXISTS (SELECT 1 FROM checkpoints k WHERE k.parent_id = c.ckpt_id) THEN 'Inner'
         ELSE 'Leaf'
       END AS kind
FROM checkpoints c
ORDER BY c.ckpt_id;
""",
        "hint": "A checkpoint is a parent if some row points to it.",
        "mistake": "Testing leaves with ckpt_id NOT IN (SELECT parent_id ...) finds no leaves at all, because the root's parent_id is NULL.",
        "follow_up": "Return each checkpoint's depth (root = 0) with a recursive CTE.",
    },
    {
        "id": "M10", "slug": "swap-talk-slots", "title": "Swap neighbouring talk slots",
        "pattern": "CASE on id parity", "based_on": "LC 626 Exchange Seats",
        "scenario": "At a meetup, speakers in slots 1 and 2 swap, 3 and 4 swap, and so on. If the number of slots is odd, the last speaker stays put. Slot ids run 1, 2, 3, … with no gaps.",
        "task": "Return slot_id and speaker after the swap. Order by slot_id.",
        "setup": """
CREATE TABLE talk_slots (slot_id INT PRIMARY KEY, speaker TEXT);
INSERT INTO talk_slots VALUES (1, 'Asha'), (2, 'Ben'), (3, 'Chen'), (4, 'Dara'), (5, 'Eli');
""",
        "solution": """
SELECT CASE
         WHEN slot_id % 2 = 0 THEN slot_id - 1
         WHEN slot_id = (SELECT MAX(slot_id) FROM talk_slots) THEN slot_id
         ELSE slot_id + 1
       END AS slot_id,
       speaker
FROM talk_slots
ORDER BY slot_id;
""",
        "hint": "Odd slots move down one, even slots move up one. Watch the last slot.",
        "mistake": "Forgetting the last odd slot moves Eli to slot 6, which doesn't exist.",
        "follow_up": "Do it with LAG and LEAD instead of arithmetic on ids.",
    },
    {
        "id": "M11", "slug": "users-who-tried-every-model", "title": "Users who tried every model",
        "pattern": "relational division (COUNT DISTINCT = total)", "based_on": "LC 1045 Customers Who Bought All Products",
        "scenario": "The catalogue lists the models on sale today. The usage log also has calls to a retired model.",
        "task": "Return the user_id of users who have called every model in the catalogue. Order by user_id.",
        "setup": """
CREATE TABLE catalogue (model TEXT PRIMARY KEY);
CREATE TABLE usage_log (user_id INT, model TEXT);
INSERT INTO catalogue VALUES ('m-small'), ('m-medium'), ('m-large');
INSERT INTO usage_log VALUES
  (1, 'm-small'), (1, 'm-medium'), (1, 'm-large'),
  (2, 'm-small'), (2, 'm-medium'), (2, 'old-xl'),
  (3, 'm-large'), (3, 'm-small'), (3, 'm-medium'), (3, 'm-large'),
  (4, 'm-large');
""",
        "solution": """
SELECT u.user_id
FROM usage_log u
JOIN catalogue c ON c.model = u.model
GROUP BY u.user_id
HAVING COUNT(DISTINCT u.model) = (SELECT COUNT(*) FROM catalogue)
ORDER BY u.user_id;
""",
        "hint": "Count each user's distinct catalogue models and compare with the catalogue size.",
        "mistake": "Counting without joining the catalogue lets user 2 through: small, medium and the retired old-xl also make 3.",
        "follow_up": "List, for each user, which catalogue models they haven't tried yet.",
    },
    {
        "id": "M12", "slug": "price-on-a-given-date", "title": "Price on a given date",
        "pattern": "latest row on or before a date, with a default", "based_on": "LC 1164 Product Price at a Given Date",
        "scenario": "Every model starts at 10 cents per 1k tokens. Each price change is logged with the date it took effect.",
        "task": "Return model and price_cents for every model in the log, as of 2026-08-16 (changes on that day count). Models with no change by then cost 10. Order by model.",
        "setup": """
CREATE TABLE price_changes (model TEXT, new_price_cents INT, changed_on DATE);
INSERT INTO price_changes VALUES
  ('alpha', 5, '2026-07-01'), ('alpha', 4, '2026-08-10'), ('alpha', 3, '2026-08-20'),
  ('beta', 8, '2026-08-17'),
  ('gamma', 6, '2026-08-16');
""",
        "solution": """
SELECT m.model,
       COALESCE((
         SELECT p.new_price_cents
         FROM price_changes p
         WHERE p.model = m.model AND p.changed_on <= '2026-08-16'
         ORDER BY p.changed_on DESC
         LIMIT 1
       ), 10) AS price_cents
FROM (SELECT DISTINCT model FROM price_changes) m
ORDER BY m.model;
""",
        "hint": "For each model, take the most recent change on or before the date.",
        "mistake": "Filtering changed_on <= date in the outer WHERE drops beta completely, instead of showing it at the default 10.",
        "follow_up": "Return each model's price on every day of August 2026.",
    },
    {
        "id": "M13", "slug": "fast-first-reply", "title": "Fast reply on the first chat",
        "pattern": "first row per user (DISTINCT ON) + percentage", "based_on": "LC 1174 Immediate Food Delivery II",
        "scenario": "Support wants to know how often a user's FIRST support chat got a reply within 5 minutes. First impressions matter most.",
        "task": "Return one row, pct_fast_first: the percentage of users whose first chat (earliest opened_at) had first_reply_minutes ≤ 5, rounded to 2 decimals.",
        "setup": """
CREATE TABLE support_chats (chat_id INT PRIMARY KEY, user_id INT, opened_at TIMESTAMP, first_reply_minutes INT);
INSERT INTO support_chats VALUES
  (1, 1, '2026-11-01 09:00', 3), (2, 1, '2026-11-08 09:00', 20),
  (3, 2, '2026-11-02 10:00', 12), (4, 2, '2026-11-03 10:00', 2),
  (5, 3, '2026-11-02 11:00', 5),
  (6, 4, '2026-11-05 12:00', 30), (7, 4, '2026-11-09 12:00', 1);
""",
        "solution": """
WITH first_chat AS (
  SELECT DISTINCT ON (user_id) user_id, first_reply_minutes
  FROM support_chats
  ORDER BY user_id, opened_at
)
SELECT ROUND(100.0 * COUNT(*) FILTER (WHERE first_reply_minutes <= 5) / COUNT(*), 2) AS pct_fast_first
FROM first_chat;
""",
        "hint": "Keep one row per user: their earliest chat.",
        "mistake": "Using all chats gives 4 of 7 = 57.14%, not the first-chat rate. Writing < 5 wrongly drops user 3 (exactly 5 minutes).",
        "follow_up": "Return the same percentage for each signup month.",
    },
    {
        "id": "M14", "slug": "monthly-invoices-by-region", "title": "Monthly invoices by region",
        "pattern": "GROUP BY month + conditional sums", "based_on": "LC 1193 Monthly Transactions I",
        "scenario": "Finance wants a monthly summary of API invoices per region: how many, how many paid, and the amounts.",
        "task": "Return month ('YYYY-MM'), region, invoices, paid_invoices, total_usd and paid_usd. Order by month, then region.",
        "setup": """
CREATE TABLE invoices (invoice_id INT PRIMARY KEY, region TEXT, status TEXT, amount_usd INT, billed_on DATE);
INSERT INTO invoices VALUES
  (1, 'eu', 'paid', 120, '2026-09-03'), (2, 'eu', 'failed', 80, '2026-09-15'),
  (3, 'us', 'paid', 300, '2026-09-20'), (4, 'us', 'paid', 50, '2026-10-01'),
  (5, 'eu', 'failed', 60, '2026-10-02'), (6, 'eu', 'failed', 40, '2026-10-30');
""",
        "solution": """
SELECT TO_CHAR(billed_on, 'YYYY-MM') AS month,
       region,
       COUNT(*) AS invoices,
       COUNT(*) FILTER (WHERE status = 'paid') AS paid_invoices,
       SUM(amount_usd) AS total_usd,
       COALESCE(SUM(amount_usd) FILTER (WHERE status = 'paid'), 0) AS paid_usd
FROM invoices
GROUP BY month, region
ORDER BY month, region;
""",
        "hint": "Group by month and region; count and sum the paid rows with FILTER.",
        "mistake": "SUM(...) FILTER returns NULL, not 0, when a group has no paid rows (eu in October). Wrap it in COALESCE.",
        "follow_up": "Add the paid rate (%) and only keep groups where it's below 50%.",
    },
    {
        "id": "M15", "slug": "last-chunk-that-fits", "title": "Last chunk that fits the context window",
        "pattern": "running SUM, last row under a limit", "based_on": "LC 1204 Last Person to Fit in the Bus",
        "scenario": "A RAG system adds retrieved chunks to the prompt in rank order until the next chunk would push it over 4,000 tokens. Then it stops, even if a later chunk is small.",
        "task": "Return the chunk_name of the last chunk that gets added.",
        "setup": """
CREATE TABLE retrieved_chunks (chunk_id INT PRIMARY KEY, chunk_name TEXT, rank INT, tokens INT);
INSERT INTO retrieved_chunks VALUES
  (10, 'pricing.md#2', 3, 900), (11, 'faq.md#1', 1, 1500), (12, 'sla.md#4', 5, 100),
  (13, 'terms.md#9', 4, 600), (14, 'pricing.md#1', 2, 1200);
""",
        "solution": """
SELECT chunk_name
FROM (
  SELECT chunk_name, rank,
         SUM(tokens) OVER (ORDER BY rank) AS running_tokens
  FROM retrieved_chunks
) t
WHERE running_tokens <= 4000
ORDER BY rank DESC
LIMIT 1;
""",
        "hint": "Add a running total in rank order, then take the last row still within the limit.",
        "mistake": "Ordering the running total by chunk_id instead of rank. Or picking the 'largest chunk under the limit', which is a different question.",
        "follow_up": "Return all the chunks that fit, with the running total.",
    },
    {
        "id": "M16", "slug": "seven-day-gpu-spend", "title": "Seven-day GPU spend",
        "pattern": "daily totals, then a 7-row moving window", "based_on": "LC 1321 Restaurant Growth",
        "scenario": "Several teams log GPU spend each day; every day has at least one row. Finance wants a weekly moving view.",
        "task": "For each day that has 6 days of data before it, return day, total_7d (spend over that day and the 6 before) and avg_7d (total_7d / 7, rounded to 2). Order by day.",
        "setup": """
CREATE TABLE gpu_spend (day DATE, team TEXT, usd INT);
INSERT INTO gpu_spend VALUES
  ('2026-09-01', 'vision', 100), ('2026-09-02', 'vision', 110), ('2026-09-03', 'nlp', 120),
  ('2026-09-04', 'vision', 130), ('2026-09-05', 'nlp', 110), ('2026-09-06', 'vision', 140),
  ('2026-09-07', 'nlp', 150), ('2026-09-08', 'vision', 80), ('2026-09-08', 'nlp', 100),
  ('2026-09-09', 'vision', 188);
""",
        "solution": """
WITH daily AS (
  SELECT day, SUM(usd) AS usd FROM gpu_spend GROUP BY day
), w AS (
  SELECT day,
         SUM(usd) OVER (ORDER BY day ROWS BETWEEN 6 PRECEDING AND CURRENT ROW) AS total_7d,
         ROW_NUMBER() OVER (ORDER BY day) AS n
  FROM daily
)
SELECT day, total_7d, ROUND(total_7d / 7.0, 2) AS avg_7d
FROM w
WHERE n >= 7
ORDER BY day;
""",
        "hint": "Collapse to one row per day first, then use a window of 7 rows.",
        "mistake": "Windowing the raw rows counts 8 Sep twice (two teams), so the '7 rows' cover only 6 days.",
        "follow_up": "Use RANGE with an INTERVAL so the window still means 7 calendar days if a day is missing.",
    },
    {
        "id": "M17", "slug": "top-rater-and-top-model", "title": "Top rater and top-rated model",
        "pattern": "two top-1 answers joined with UNION ALL", "based_on": "LC 1341 Movie Rating",
        "scenario": "Users rate models from 1 to 5. The product team wants two names in one result.",
        "task": "Return one column, results, with two rows: first, the user who rated the most distinct models (ties: alphabetically first); second, the model with the highest average rating in February 2026 (ties: alphabetically first).",
        "setup": """
CREATE TABLE model_ratings (user_name TEXT, model_name TEXT, rating INT, rated_on DATE);
INSERT INTO model_ratings VALUES
  ('maya', 'orca', 5, '2026-02-02'), ('maya', 'heron', 3, '2026-02-10'), ('maya', 'wren', 4, '2026-03-01'),
  ('arun', 'orca', 4, '2026-02-11'), ('arun', 'heron', 5, '2026-02-12'), ('arun', 'wren', 2, '2026-01-20'),
  ('zoe', 'heron', 5, '2026-02-20'), ('zoe', 'wren', 5, '2026-01-05');
""",
        "solution": """
(SELECT user_name AS results
 FROM model_ratings
 GROUP BY user_name
 ORDER BY COUNT(DISTINCT model_name) DESC, user_name
 LIMIT 1)
UNION ALL
(SELECT model_name
 FROM model_ratings
 WHERE rated_on >= '2026-02-01' AND rated_on < '2026-03-01'
 GROUP BY model_name
 ORDER BY AVG(rating) DESC, model_name
 LIMIT 1);
""",
        "hint": "Write the two top-1 queries separately, each in brackets, then stack them.",
        "mistake": "UNION (without ALL) returns one row if the top user and top model share a name. Without brackets, ORDER BY/LIMIT applies to the whole union.",
        "follow_up": "Return the top 3 of each, with a column saying which list each row is from.",
    },
    {
        "id": "M18", "slug": "prompt-length-buckets", "title": "Prompt length buckets",
        "pattern": "fixed buckets including empty ones (VALUES + LEFT JOIN)", "based_on": "LC 1907 Count Salary Categories",
        "scenario": "The inference team sizes its batches by prompt length. They want every bucket in the report, even when it's empty.",
        "task": "Return bucket and requests for the buckets 'Short' (< 1,000 tokens), 'Medium' (1,000–8,000) and 'Long' (> 8,000), in that order. Show 0 for an empty bucket.",
        "setup": """
CREATE TABLE requests (request_id INT PRIMARY KEY, prompt_tokens INT);
INSERT INTO requests VALUES (1, 350), (2, 999), (3, 1000), (4, 5200), (5, 8000), (6, 640);
""",
        "solution": """
SELECT b.bucket, COUNT(r.request_id) AS requests
FROM (VALUES (1, 'Short'), (2, 'Medium'), (3, 'Long')) AS b(pos, bucket)
LEFT JOIN requests r ON b.bucket = CASE
    WHEN r.prompt_tokens < 1000 THEN 'Short'
    WHEN r.prompt_tokens <= 8000 THEN 'Medium'
    ELSE 'Long' END
GROUP BY b.pos, b.bucket
ORDER BY b.pos;
""",
        "hint": "Start from a list of all three buckets, then attach requests to them.",
        "mistake": "GROUP BY a CASE expression on requests alone never shows 'Long', because no row falls into it. COUNT(*) instead of COUNT(r.request_id) shows 1 for it.",
        "follow_up": "Add each bucket's share of all requests (%).",
    },
    {
        "id": "M19", "slug": "otp-verification-rate", "title": "OTP verification rate",
        "pattern": "LEFT JOIN + AVG of a condition, 0 when none", "based_on": "LC 1934 Confirmation Rate",
        "scenario": "When users sign in to the console, they get a one-time code. Each attempt ends 'verified' or 'expired'.",
        "task": "Return user_id and verify_rate (verified ÷ attempts, rounded to 2) for every user. Users with no attempts get 0. Order by user_id.",
        "setup": """
CREATE TABLE console_users (user_id INT PRIMARY KEY, email TEXT);
CREATE TABLE otp_attempts (user_id INT, sent_at TIMESTAMP, result TEXT);
INSERT INTO console_users VALUES (1, 'a@example.com'), (2, 'b@example.com'), (3, 'c@example.com'), (4, 'd@example.com');
INSERT INTO otp_attempts VALUES
  (1, '2026-10-01 09:00', 'verified'), (1, '2026-10-02 09:00', 'expired'), (1, '2026-10-03 09:00', 'verified'),
  (2, '2026-10-01 10:00', 'expired'), (2, '2026-10-01 10:05', 'expired'),
  (3, '2026-10-04 08:00', 'verified');
""",
        "solution": """
SELECT u.user_id,
       ROUND(COALESCE(AVG(CASE WHEN o.result = 'verified' THEN 1.0 ELSE 0 END), 0), 2) AS verify_rate
FROM console_users u
LEFT JOIN otp_attempts o ON o.user_id = u.user_id
GROUP BY u.user_id
ORDER BY u.user_id;
""",
        "hint": "The average of 1s and 0s is a rate.",
        "mistake": "An INNER JOIN drops user 4, who never got a code. Dividing two integer counts gives 0 for user 1 (2 / 3 = 0 in integer maths).",
        "follow_up": "Only count attempts from the last 30 days.",
    },
    {
        "id": "M20", "slug": "third-credit-top-up", "title": "Each user's third credit top-up",
        "pattern": "ROW_NUMBER = n", "based_on": "DataLemur User's Third Transaction (Uber)",
        "scenario": "Users buy API credits in top-ups. A third top-up is a strong sign they'll stay.",
        "task": "Return user_id, amount_usd and topped_up_at of each user's third top-up (by time). Skip users with fewer than three. Order by user_id.",
        "setup": """
CREATE TABLE top_ups (user_id INT, amount_usd INT, topped_up_at TIMESTAMP);
INSERT INTO top_ups VALUES
  (1, 20, '2026-05-03 10:00'), (1, 50, '2026-05-01 09:00'), (1, 100, '2026-06-01 08:00'), (1, 10, '2026-05-09 12:00'),
  (2, 25, '2026-05-02 11:00'), (2, 25, '2026-05-04 11:00'),
  (3, 5, '2026-07-01 07:00'), (3, 15, '2026-07-02 07:00'), (3, 40, '2026-07-03 07:00');
""",
        "solution": """
SELECT user_id, amount_usd, topped_up_at
FROM (
  SELECT *, ROW_NUMBER() OVER (PARTITION BY user_id ORDER BY topped_up_at) AS n
  FROM top_ups
) t
WHERE n = 3
ORDER BY user_id;
""",
        "hint": "Number each user's top-ups in time order.",
        "mistake": "Rows aren't stored in time order. Without ORDER BY in the window, 'third' can follow storage order and give user 1's 100 USD (1 Jun) instead of 10 USD (9 May).",
        "follow_up": "Return the time between each user's first and third top-up.",
    },
    {
        "id": "M21", "slug": "chat-vs-code-time-by-plan", "title": "Chat vs code time by plan",
        "pattern": "conditional sums as a share of a filtered total", "based_on": "DataLemur Sending vs. Opening Snaps (Snapchat)",
        "scenario": "Users of an AI assistant spend time in 'chat', 'code' or 'search' mode. Product wants the chat vs code split for each plan, ignoring search.",
        "task": "Return plan, chat_pct and code_pct (shares of chat + code minutes, rounded to 2). Order by plan.",
        "setup": """
CREATE TABLE user_plans (user_id INT PRIMARY KEY, plan TEXT);
CREATE TABLE mode_minutes (user_id INT, mode TEXT, minutes INT);
INSERT INTO user_plans VALUES (1, 'free'), (2, 'free'), (3, 'pro'), (4, 'team');
INSERT INTO mode_minutes VALUES
  (1, 'chat', 30), (1, 'code', 10), (1, 'search', 50),
  (2, 'chat', 20), (2, 'code', 15),
  (3, 'chat', 10), (3, 'code', 60), (3, 'search', 5),
  (4, 'code', 40), (4, 'search', 40);
""",
        "solution": """
SELECT p.plan,
       ROUND(100.0 * COALESCE(SUM(m.minutes) FILTER (WHERE m.mode = 'chat'), 0) / SUM(m.minutes), 2) AS chat_pct,
       ROUND(100.0 * COALESCE(SUM(m.minutes) FILTER (WHERE m.mode = 'code'), 0) / SUM(m.minutes), 2) AS code_pct
FROM mode_minutes m
JOIN user_plans p ON p.user_id = m.user_id
WHERE m.mode IN ('chat', 'code')
GROUP BY p.plan
ORDER BY p.plan;
""",
        "hint": "Filter out search first, so the total is chat + code only.",
        "mistake": "Dividing by all minutes (search included) makes the shares add up to less than 100. SUM ... FILTER gives NULL, not 0, when a plan has no chat (team).",
        "follow_up": "Add each plan's share of ALL chat minutes across plans.",
    },
    {
        "id": "M22", "slug": "rolling-token-usage", "title": "Rolling three-day token usage",
        "pattern": "per-user moving average (ROWS frame)", "based_on": "DataLemur Tweets' Rolling Averages (Twitter)",
        "scenario": "Billing shows each user a smoothed usage line: the average of the current day and up to two previous logged days.",
        "task": "Return user_id, day and rolling_avg (average tokens over this row and up to 2 previous rows for that user, rounded to 2). Order by user_id, then day.",
        "setup": """
CREATE TABLE daily_tokens (user_id INT, day DATE, tokens INT);
INSERT INTO daily_tokens VALUES
  (1, '2026-06-01', 1000), (1, '2026-06-02', 2000), (1, '2026-06-03', 3000), (1, '2026-06-04', 1000),
  (2, '2026-06-01', 500), (2, '2026-06-03', 700);
""",
        "solution": """
SELECT user_id, day,
       ROUND(AVG(tokens) OVER (PARTITION BY user_id ORDER BY day
                               ROWS BETWEEN 2 PRECEDING AND CURRENT ROW), 2) AS rolling_avg
FROM daily_tokens
ORDER BY user_id, day;
""",
        "hint": "A window per user, ordered by day, covering the current row and the two before.",
        "mistake": "Leaving out PARTITION BY user_id mixes user 2's days into user 1's average.",
        "follow_up": "Make the window 3 calendar days instead of 3 rows.",
    },
    {
        "id": "M23", "slug": "top-two-plugins-per-category", "title": "Top two plugins per category",
        "pattern": "sum, then rank within each group", "based_on": "DataLemur Highest-Grossing Items (Amazon)",
        "scenario": "An assistant's plugin store logs every sale. The store team wants the two best-earning plugins in each category for 2026.",
        "task": "Return category, plugin and revenue (total for 2026) for the top 2 plugins per category. Break ties by plugin name. Order by category, then revenue (highest first), then plugin.",
        "setup": """
CREATE TABLE plugin_sales (category TEXT, plugin TEXT, revenue INT, sold_on DATE);
INSERT INTO plugin_sales VALUES
  ('coding', 'linter-pro', 120, '2026-01-10'), ('coding', 'linter-pro', 80, '2026-03-02'),
  ('coding', 'test-gen', 150, '2026-02-01'), ('coding', 'doc-bot', 300, '2025-12-30'),
  ('coding', 'doc-bot', 60, '2026-04-04'),
  ('data', 'sql-helper', 90, '2026-05-05'), ('data', 'chart-ai', 90, '2026-05-06'), ('data', 'csv-clean', 40, '2026-05-07');
""",
        "solution": """
WITH totals AS (
  SELECT category, plugin, SUM(revenue) AS revenue
  FROM plugin_sales
  WHERE sold_on >= '2026-01-01' AND sold_on < '2027-01-01'
  GROUP BY category, plugin
), ranked AS (
  SELECT *, ROW_NUMBER() OVER (PARTITION BY category ORDER BY revenue DESC, plugin) AS n
  FROM totals
)
SELECT category, plugin, revenue
FROM ranked
WHERE n <= 2
ORDER BY category, revenue DESC, plugin;
""",
        "hint": "Total per plugin first; rank inside each category second.",
        "mistake": "Ranking single sales instead of totals puts test-gen (one 150 sale) above linter-pro (200 total). Forgetting the 2026 filter lets doc-bot's 2025 sale in.",
        "follow_up": "Use RANK instead and keep all plugins tied at second place.",
    },
    {
        "id": "M24", "slug": "invite-acceptance-rate", "title": "Workspace invite acceptance rate",
        "pattern": "LEFT JOIN + count each invite once", "based_on": "DataLemur Signup Activation Rate (TikTok)",
        "scenario": "Admins invite teammates by email. An invite can bounce and then be re-sent and accepted, so one invite may have several events.",
        "task": "Return one row, accept_rate: the share of invites that have an 'accepted' event, rounded to 2.",
        "setup": """
CREATE TABLE invites (invite_id INT PRIMARY KEY, email TEXT, sent_on DATE);
CREATE TABLE invite_events (invite_id INT, event TEXT, at TIMESTAMP);
INSERT INTO invites VALUES
  (1, 'a@example.com', '2026-09-01'), (2, 'b@example.com', '2026-09-01'),
  (3, 'c@example.com', '2026-09-02'), (4, 'd@example.com', '2026-09-03'), (5, 'e@example.com', '2026-09-03');
INSERT INTO invite_events VALUES
  (1, 'accepted', '2026-09-01 10:00'),
  (2, 'bounced', '2026-09-01 10:00'), (2, 'accepted', '2026-09-02 09:00'),
  (3, 'bounced', '2026-09-02 12:00'),
  (5, 'accepted', '2026-09-04 08:00'), (5, 'accepted', '2026-09-04 08:01');
""",
        "solution": """
SELECT ROUND(
  COUNT(DISTINCT e.invite_id)::numeric / (SELECT COUNT(*) FROM invites), 2) AS accept_rate
FROM invite_events e
WHERE e.event = 'accepted';
""",
        "hint": "Count invites, not events.",
        "mistake": "COUNT(*) of accepted events counts invite 5 twice (4 ÷ 5 = 0.80 instead of 0.60). Dividing by events instead of invites is also wrong.",
        "follow_up": "Return the rate per sent_on day.",
    },
    {
        "id": "M25", "slug": "prompt-template-usage", "title": "Prompt template usage to date",
        "pattern": "UNION ALL a history table with recent events, then sum", "based_on": "DataLemur Spotify Streaming History",
        "scenario": "A nightly job rolls usage into a history table. This week's raw events sit in a separate table until then.",
        "task": "Return user_id, template_id and uses (history + this week's events up to and including 2026-08-04). Order by uses (highest first), then user_id, then template_id.",
        "setup": """
CREATE TABLE usage_history (user_id INT, template_id INT, uses INT);
CREATE TABLE usage_this_week (user_id INT, template_id INT, used_at TIMESTAMP);
INSERT INTO usage_history VALUES (1, 10, 12), (1, 11, 3), (2, 10, 5);
INSERT INTO usage_this_week VALUES
  (1, 10, '2026-08-03 09:00'), (1, 10, '2026-08-04 23:59'), (2, 12, '2026-08-02 10:00'),
  (2, 10, '2026-08-05 08:00'), (3, 11, '2026-08-04 12:00');
""",
        "solution": """
SELECT user_id, template_id, SUM(uses) AS uses
FROM (
  SELECT user_id, template_id, uses FROM usage_history
  UNION ALL
  SELECT user_id, template_id, 1 FROM usage_this_week WHERE used_at < '2026-08-05'
) all_uses
GROUP BY user_id, template_id
ORDER BY uses DESC, user_id, template_id;
""",
        "hint": "Turn each event into a row with uses = 1, stack it under the history, then sum.",
        "mistake": "used_at <= '2026-08-04' drops the 23:59 event on 4 Aug, because the date means midnight.",
        "follow_up": "Return each user's single most-used template.",
    },
    {
        "id": "M26", "slug": "odd-and-even-readings", "title": "Odd and even readings",
        "pattern": "ROW_NUMBER per day, then conditional sums", "based_on": "DataLemur Odd and Even Measurements (Google)",
        "scenario": "A GPU's temperature sensor logs readings during the day. Engineers split each day's readings by position: 1st, 3rd, 5th… vs 2nd, 4th, 6th….",
        "task": "Return day, odd_sum and even_sum: the sums of each day's odd- and even-numbered readings (numbered by time within the day). Order by day.",
        "setup": """
CREATE TABLE gpu_temps (reading_id INT PRIMARY KEY, read_at TIMESTAMP, celsius INT);
INSERT INTO gpu_temps VALUES
  (1, '2026-07-01 09:00', 60), (2, '2026-07-01 13:00', 75), (3, '2026-07-01 10:00', 66), (4, '2026-07-01 18:00', 58),
  (5, '2026-07-02 08:00', 55), (6, '2026-07-02 08:30', 70), (7, '2026-07-02 09:00', 72);
""",
        "solution": """
WITH n AS (
  SELECT read_at::date AS day, celsius,
         ROW_NUMBER() OVER (PARTITION BY read_at::date ORDER BY read_at) AS pos
  FROM gpu_temps
)
SELECT day,
       SUM(celsius) FILTER (WHERE pos % 2 = 1) AS odd_sum,
       COALESCE(SUM(celsius) FILTER (WHERE pos % 2 = 0), 0) AS even_sum
FROM n
GROUP BY day
ORDER BY day;
""",
        "hint": "Number readings within each day by time; then split on pos % 2.",
        "mistake": "Using reading_id parity instead of time order. On 1 Jul, reading 3 (10:00) comes second in time, not third.",
        "follow_up": "Return the average of odd vs even readings instead.",
    },
    {
        "id": "M27", "slug": "launch-month-signups", "title": "Signups in the launch month",
        "pattern": "first row per group (ROW_NUMBER / DISTINCT ON)", "based_on": "DataLemur Card Launch Success (JPMorgan)",
        "scenario": "Each product's monthly signups are logged. Marketing judges launches by the signups in each product's first month.",
        "task": "Return product and launch_signups (signups in the product's earliest month). Order by launch_signups (highest first), then product.",
        "setup": """
CREATE TABLE monthly_signups (product TEXT, month_start DATE, signups INT);
INSERT INTO monthly_signups VALUES
  ('voice-api', '2026-03-01', 900), ('voice-api', '2026-02-01', 400), ('voice-api', '2026-04-01', 1200),
  ('vision-api', '2026-05-01', 650), ('vision-api', '2026-06-01', 700),
  ('rerank-api', '2026-01-01', 400);
""",
        "solution": """
SELECT product, launch_signups
FROM (
  SELECT DISTINCT ON (product) product, signups AS launch_signups
  FROM monthly_signups
  ORDER BY product, month_start
) t
ORDER BY launch_signups DESC, product;
""",
        "hint": "Keep each product's earliest month.",
        "mistake": "MIN(signups) per product is the worst month, not the first one (voice-api's first month is February).",
        "follow_up": "Also return the month each product launched.",
    },
    {
        "id": "M28", "slug": "three-day-commit-streak", "title": "Three-day commit streak",
        "pattern": "distinct days + gaps-and-islands", "based_on": "DataLemur User Shopping Sprees (Amazon)",
        "scenario": "An ML platform celebrates people who commit to the model repo on at least three days in a row. Some people commit many times a day.",
        "task": "Return the user_id of everyone with commits on three or more consecutive calendar days. Order by user_id.",
        "setup": """
CREATE TABLE commits (commit_id INT PRIMARY KEY, user_id INT, committed_at TIMESTAMP);
INSERT INTO commits VALUES
  (1, 1, '2026-04-01 09:00'), (2, 1, '2026-04-02 10:00'), (3, 1, '2026-04-03 23:30'),
  (4, 2, '2026-04-01 09:00'), (5, 2, '2026-04-01 15:00'), (6, 2, '2026-04-01 18:00'), (7, 2, '2026-04-02 11:00'),
  (8, 3, '2026-04-05 08:00'), (9, 3, '2026-04-06 08:00'), (10, 3, '2026-04-08 08:00'), (11, 3, '2026-04-09 08:00');
""",
        "solution": """
WITH days AS (
  SELECT DISTINCT user_id, committed_at::date AS d FROM commits
), grouped AS (
  SELECT user_id, d - (ROW_NUMBER() OVER (PARTITION BY user_id ORDER BY d))::int AS grp
  FROM days
)
SELECT DISTINCT user_id
FROM grouped
GROUP BY user_id, grp
HAVING COUNT(*) >= 3
ORDER BY user_id;
""",
        "hint": "One row per user per day first. Days in a streak minus their row number give the same value.",
        "mistake": "Counting commits instead of days makes user 2 look like a streak (3 commits on 1 Apr). A user with two separate streaks would appear twice without DISTINCT.",
        "follow_up": "Return each user's longest streak in days.",
    },
    {
        "id": "M29", "slug": "eval-runs-on-latest-day", "title": "Eval runs on each user's latest day",
        "pattern": "filter to each group's latest date, then count", "based_on": "DataLemur Histogram of Users and Purchases (Walmart)",
        "scenario": "Researchers launch eval runs. A dashboard shows how many runs each researcher launched on their most recent active day.",
        "task": "Return day, user_id and runs for each user's latest day with runs. Order by day, then user_id.",
        "setup": """
CREATE TABLE eval_runs (run_id INT PRIMARY KEY, user_id INT, launched_at TIMESTAMP);
INSERT INTO eval_runs VALUES
  (1, 1, '2026-10-01 09:00'), (2, 1, '2026-10-03 10:00'), (3, 1, '2026-10-03 16:00'),
  (4, 2, '2026-10-02 08:00'), (5, 2, '2026-10-02 08:30'), (6, 2, '2026-10-02 23:59'),
  (7, 3, '2026-10-03 00:00'), (8, 3, '2026-09-30 12:00');
""",
        "solution": """
WITH per_day AS (
  SELECT user_id, launched_at::date AS day, COUNT(*) AS runs,
         RANK() OVER (PARTITION BY user_id ORDER BY launched_at::date DESC) AS r
  FROM eval_runs
  GROUP BY user_id, launched_at::date
)
SELECT day, user_id, runs
FROM per_day
WHERE r = 1
ORDER BY day, user_id;
""",
        "hint": "Count per user per day, then keep the most recent day for each user.",
        "mistake": "Taking MAX(launched_at) gives the latest TIMESTAMP; comparing it with other timestamps keeps only one run, not the whole day.",
        "follow_up": "Return a histogram: how many users had 1, 2, 3… runs on their latest day.",
    },
    {
        "id": "M30", "slug": "repos-your-friends-follow", "title": "Repos your friends follow",
        "pattern": "join friends → their follows, minus your own (NOT EXISTS)", "based_on": "StrataScratch Recommendation System (Meta)",
        "scenario": "A model hub recommends repos: ones your friends follow that you don't follow yet. Friendships are stored in both directions.",
        "task": "Return user_id, repo and friends (how many of the user's friends follow it), for repos the user doesn't follow. Order by user_id, friends (highest first), then repo.",
        "setup": """
CREATE TABLE friends (user_id INT, friend_id INT);
CREATE TABLE follows (user_id INT, repo TEXT);
INSERT INTO friends VALUES (1, 2), (2, 1), (1, 3), (3, 1), (2, 3), (3, 2);
INSERT INTO follows VALUES
  (1, 'llama-recipes'),
  (2, 'llama-recipes'), (2, 'vllm'), (2, 'dspy'),
  (3, 'vllm'), (3, 'axolotl');
""",
        "solution": """
SELECT f.user_id, fl.repo, COUNT(*) AS friends
FROM friends f
JOIN follows fl ON fl.user_id = f.friend_id
WHERE NOT EXISTS (
  SELECT 1 FROM follows mine WHERE mine.user_id = f.user_id AND mine.repo = fl.repo
)
GROUP BY f.user_id, fl.repo
ORDER BY f.user_id, friends DESC, fl.repo;
""",
        "hint": "Go from a user to their friends to the friends' repos. Then remove repos the user already follows.",
        "mistake": "Forgetting the NOT EXISTS recommends llama-recipes to user 1, who already follows it.",
        "follow_up": "Only recommend repos followed by at least 2 friends.",
    },
]
