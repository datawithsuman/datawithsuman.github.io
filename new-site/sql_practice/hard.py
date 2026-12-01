"""SQL practice: the 10 Hard questions, rewritten with our own scenarios and data. Same fields as easy.py."""

HARD = [
    {
        "id": "H1", "slug": "top-three-rates-per-project", "title": "Top three pay rates per project",
        "pattern": "DENSE_RANK ≤ 3 per group, with ties", "based_on": "LC 185 Department Top Three Salaries",
        "scenario": "Annotators are paid by the hour on labelling projects. The ops lead wants the best-paid annotators in each project: everyone whose rate is among the project's top three DISTINCT rates.",
        "task": "Return project, annotator and hourly_usd for everyone in their project's top three distinct rates. Order by project, hourly_usd (highest first), then annotator.",
        "setup": """
CREATE TABLE projects (project_id INT PRIMARY KEY, name TEXT);
CREATE TABLE annotators (annotator_id INT PRIMARY KEY, name TEXT, project_id INT, hourly_usd INT);
INSERT INTO projects VALUES (1, 'medical-ocr'), (2, 'chat-safety');
INSERT INTO annotators VALUES
  (1, 'Asha', 1, 40), (2, 'Ben', 1, 35), (3, 'Chen', 1, 40), (4, 'Dara', 1, 30), (5, 'Eli', 1, 28),
  (6, 'Femi', 2, 22), (7, 'Gita', 2, 25);
""",
        "solution": """
SELECT p.name AS project, a.name AS annotator, a.hourly_usd
FROM (
  SELECT *, DENSE_RANK() OVER (PARTITION BY project_id ORDER BY hourly_usd DESC) AS r
  FROM annotators
) a
JOIN projects p ON p.project_id = a.project_id
WHERE a.r <= 3
ORDER BY project, a.hourly_usd DESC, annotator;
""",
        "hint": "Rank rates inside each project so ties share a rank and no rank is skipped.",
        "mistake": "ROW_NUMBER keeps only 3 people (dropping Dara at 30). RANK skips from 1 to 3 after the tie at 40, so it also drops Dara.",
        "follow_up": "Return, per project, the gap between the 1st and 3rd distinct rates.",
    },
    {
        "id": "H2", "slug": "cancellation-rate-without-banned", "title": "Cancellation rate without banned accounts",
        "pattern": "two joins to the same table + filtered daily rate", "based_on": "LC 262 Trips and Users (Uber)",
        "scenario": "A GPU marketplace matches renters with hosts. A booking can complete or be cancelled by either side. Banned accounts (renter or host) are excluded from all stats.",
        "task": "For 2026-10-01 to 2026-10-03, return day and cancel_rate (cancelled ÷ all bookings where neither renter nor host is banned, rounded to 2). Skip days with no such bookings. Order by day.",
        "setup": """
CREATE TABLE accounts (account_id INT PRIMARY KEY, banned BOOLEAN, role TEXT);
CREATE TABLE bookings (booking_id INT PRIMARY KEY, renter_id INT, host_id INT, status TEXT, day DATE);
INSERT INTO accounts VALUES
  (1, false, 'renter'), (2, true, 'renter'), (3, false, 'renter'),
  (10, false, 'host'), (11, false, 'host'), (12, true, 'host');
INSERT INTO bookings VALUES
  (1, 1, 10, 'completed', '2026-10-01'), (2, 2, 10, 'cancelled_by_renter', '2026-10-01'),
  (3, 3, 12, 'completed', '2026-10-01'), (4, 3, 11, 'cancelled_by_host', '2026-10-01'),
  (5, 1, 11, 'cancelled_by_renter', '2026-10-02'), (6, 3, 10, 'completed', '2026-10-02'),
  (7, 1, 10, 'completed', '2026-10-02'),
  (8, 2, 11, 'completed', '2026-10-03'),
  (9, 1, 10, 'cancelled_by_host', '2026-10-04');
""",
        "solution": """
SELECT b.day,
       ROUND(AVG(CASE WHEN b.status LIKE 'cancelled%' THEN 1.0 ELSE 0 END), 2) AS cancel_rate
FROM bookings b
JOIN accounts r ON r.account_id = b.renter_id AND NOT r.banned
JOIN accounts h ON h.account_id = b.host_id AND NOT h.banned
WHERE b.day BETWEEN '2026-10-01' AND '2026-10-03'
GROUP BY b.day
ORDER BY b.day;
""",
        "hint": "Join accounts twice: once as the renter, once as the host.",
        "mistake": "Checking only the renter's ban keeps booking 3 (banned host) and makes 1 Oct 1/3 = 0.33 instead of 0.50.",
        "follow_up": "Return the rate separately for renter and host cancellations.",
    },
    {
        "id": "H3", "slug": "traffic-spike-runs", "title": "Sustained traffic spikes",
        "pattern": "gaps and islands (id − ROW_NUMBER)", "based_on": "LC 601 Human Traffic of Stadium",
        "scenario": "Ops logs requests per second (qps) once a minute; ids increase by one each minute. A spike only counts if qps ≥ 1,000 for at least three rows with consecutive ids.",
        "task": "Return id, minute and qps for every row that is part of such a spike. Order by id.",
        "setup": """
CREATE TABLE traffic (id INT PRIMARY KEY, minute TIMESTAMP, qps INT);
INSERT INTO traffic VALUES
  (1, '2026-11-11 10:00', 400), (2, '2026-11-11 10:01', 1200), (3, '2026-11-11 10:02', 1500),
  (5, '2026-11-11 10:04', 1100), (6, '2026-11-11 10:05', 1300), (7, '2026-11-11 10:06', 1800),
  (8, '2026-11-11 10:07', 2100), (9, '2026-11-11 10:08', 600), (10, '2026-11-11 10:09', 1000),
  (11, '2026-11-11 10:10', 1001);
""",
        "solution": """
WITH hot AS (
  SELECT *, id - ROW_NUMBER() OVER (ORDER BY id) AS grp
  FROM traffic
  WHERE qps >= 1000
)
SELECT id, minute, qps
FROM hot
WHERE grp IN (SELECT grp FROM hot GROUP BY grp HAVING COUNT(*) >= 3)
ORDER BY id;
""",
        "hint": "Within a run of consecutive ids, id minus row number is constant.",
        "mistake": "Checking only the next two rows with LEAD misses the END of a run (ids 7 and 8). Ignoring the missing id 4 merges 2–3 with 5–8.",
        "follow_up": "Return one row per spike: start id, end id and peak qps.",
    },
    {
        "id": "H4", "slug": "monthly-retained-users", "title": "Retained monthly active users",
        "pattern": "EXISTS on the previous month", "based_on": "DataLemur Active User Retention (Facebook)",
        "scenario": "An assistant app logs user actions. Retained MAU for a month = users active that month who were also active the month before.",
        "task": "Return month (7) and retained_users: users active in July 2026 who were also active in June 2026.",
        "setup": """
CREATE TABLE user_actions (user_id INT, event_id INT PRIMARY KEY, event_type TEXT, event_at TIMESTAMP);
INSERT INTO user_actions VALUES
  (1, 1, 'chat', '2026-06-10 10:00'), (1, 2, 'chat', '2026-07-02 10:00'), (1, 3, 'upload', '2026-07-03 10:00'),
  (2, 4, 'chat', '2026-06-30 23:59'), (2, 5, 'chat', '2026-07-01 00:00'),
  (3, 6, 'chat', '2026-07-15 12:00'),
  (4, 7, 'chat', '2026-05-20 12:00'), (4, 8, 'chat', '2026-07-20 12:00'),
  (5, 9, 'chat', '2026-06-05 08:00');
""",
        "solution": """
SELECT 7 AS month, COUNT(DISTINCT cur.user_id) AS retained_users
FROM user_actions cur
WHERE cur.event_at >= '2026-07-01' AND cur.event_at < '2026-08-01'
  AND EXISTS (
    SELECT 1 FROM user_actions prev
    WHERE prev.user_id = cur.user_id
      AND prev.event_at >= '2026-06-01' AND prev.event_at < '2026-07-01'
  );
""",
        "hint": "For July users, check whether any June action exists.",
        "mistake": "COUNT(*) instead of COUNT(DISTINCT user_id) counts user 1 twice (two July actions).",
        "follow_up": "Return retained users for every month of 2026.",
    },
    {
        "id": "H5", "slug": "year-on-year-api-spend", "title": "Year-on-year API spend growth",
        "pattern": "yearly totals + LAG per product", "based_on": "DataLemur Y-on-Y Growth Rate (Wayfair)",
        "scenario": "Finance wants each API product's yearly spend and how it grew from the previous year.",
        "task": "Return year, product, spend, prev_spend and yoy_pct (100 × (spend − prev) ÷ prev, rounded to 2; NULL for a product's first year). Order by product, then year.",
        "setup": """
CREATE TABLE api_spend (txn_id INT PRIMARY KEY, product TEXT, usd INT, txn_date DATE);
INSERT INTO api_spend VALUES
  (1, 'embeddings', 1000, '2024-03-01'), (2, 'embeddings', 500, '2024-09-01'),
  (3, 'embeddings', 1800, '2025-02-01'), (4, 'embeddings', 1200, '2026-06-01'),
  (5, 'vision', 300, '2025-05-05'), (6, 'vision', 900, '2026-01-10'), (7, 'vision', 300, '2026-12-31');
""",
        "solution": """
WITH yearly AS (
  SELECT EXTRACT(YEAR FROM txn_date)::int AS year, product, SUM(usd) AS spend
  FROM api_spend
  GROUP BY 1, 2
)
SELECT year, product, spend,
       LAG(spend) OVER (PARTITION BY product ORDER BY year) AS prev_spend,
       ROUND(100.0 * (spend - LAG(spend) OVER (PARTITION BY product ORDER BY year))
             / LAG(spend) OVER (PARTITION BY product ORDER BY year), 2) AS yoy_pct
FROM yearly
ORDER BY product, year;
""",
        "hint": "Total per product per year first; then LAG inside each product.",
        "mistake": "LAG on raw transactions compares single payments, not years. Without PARTITION BY, vision's first year is compared with embeddings' last year.",
        "follow_up": "Return only products whose spend grew every year.",
    },
    {
        "id": "H6", "slug": "median-prompts-per-day", "title": "Median prompts per day",
        "pattern": "median from a frequency table", "based_on": "DataLemur Median Google Search Frequency (Google)",
        "scenario": "To save space, analytics stores a frequency table: how many users sent N prompts per day on average. You need the median user.",
        "task": "Return one row, median: the median prompts_per_day across all users, rounded to 1 decimal.",
        "setup": """
CREATE TABLE prompt_freq (prompts_per_day INT PRIMARY KEY, num_users INT);
INSERT INTO prompt_freq VALUES (1, 3), (2, 2), (4, 1), (10, 2);
""",
        "solution": """
SELECT ROUND(PERCENTILE_CONT(0.5) WITHIN GROUP (ORDER BY prompts_per_day)::numeric, 1) AS median
FROM prompt_freq, generate_series(1, num_users);
""",
        "hint": "Expand each row into num_users rows, then take an ordinary median.",
        "mistake": "Taking the median of the prompts_per_day column (1, 2, 4, 10 → 3) ignores how many users each value has. The real median is 2.",
        "follow_up": "Find the median without expanding rows, using running sums of num_users.",
    },
    {
        "id": "H7", "slug": "subscription-status-update", "title": "Update subscription statuses",
        "pattern": "FULL OUTER JOIN + CASE state machine", "based_on": "DataLemur Advertiser Status (Facebook)",
        "scenario": "Each subscriber has a status: NEW, EXISTING, CHURN or RESURRECT. Today's payments decide tomorrow's status. Rules: paid today and was CHURN → RESURRECT; paid today otherwise → EXISTING; not paid today → CHURN; paid but not a subscriber yet → NEW.",
        "task": "Return user_id and new_status for everyone in either table. Order by user_id.",
        "setup": """
CREATE TABLE subscribers (user_id TEXT PRIMARY KEY, status TEXT);
CREATE TABLE payments_today (user_id TEXT PRIMARY KEY, paid_usd NUMERIC);
INSERT INTO subscribers VALUES ('u1', 'NEW'), ('u2', 'EXISTING'), ('u3', 'CHURN'), ('u4', 'RESURRECT'), ('u5', 'EXISTING');
INSERT INTO payments_today VALUES ('u1', 20), ('u3', 20), ('u4', 20), ('u6', 20);
""",
        "solution": """
SELECT COALESCE(s.user_id, p.user_id) AS user_id,
       CASE
         WHEN p.user_id IS NULL THEN 'CHURN'
         WHEN s.user_id IS NULL THEN 'NEW'
         WHEN s.status = 'CHURN' THEN 'RESURRECT'
         ELSE 'EXISTING'
       END AS new_status
FROM subscribers s
FULL OUTER JOIN payments_today p ON p.user_id = s.user_id
ORDER BY user_id;
""",
        "hint": "You need users from BOTH tables, matched where possible.",
        "mistake": "A LEFT JOIN from subscribers loses u6, the brand-new payer. Checking 'not paid' after 'was CHURN' can wrongly resurrect people.",
        "follow_up": "Count how many users move into each new status.",
    },
    {
        "id": "H8", "slug": "duplicate-api-retries", "title": "Duplicate API calls within 10 minutes",
        "pattern": "LAG over a partition + time difference", "based_on": "DataLemur Repeated Payments (Stripe)",
        "scenario": "Clients sometimes retry the same request: same API key, same endpoint, same payload. A retry within 10 minutes of the previous identical call is billed by mistake.",
        "task": "Return one row, duplicate_calls: how many calls came within 10 minutes (inclusive) of the previous identical call.",
        "setup": """
CREATE TABLE api_calls (call_id INT PRIMARY KEY, api_key TEXT, endpoint TEXT, payload_hash TEXT, called_at TIMESTAMP);
INSERT INTO api_calls VALUES
  (1, 'k1', '/embed', 'aa', '2026-09-09 12:00:00'), (2, 'k1', '/embed', 'aa', '2026-09-09 12:08:00'),
  (3, 'k1', '/embed', 'aa', '2026-09-09 12:18:00'), (4, 'k1', '/embed', 'bb', '2026-09-09 12:01:00'),
  (5, 'k2', '/embed', 'aa', '2026-09-09 12:02:00'), (6, 'k1', '/chat', 'aa', '2026-09-09 12:03:00'),
  (7, 'k1', '/embed', 'aa', '2026-09-09 12:28:01');
""",
        "solution": """
SELECT COUNT(*) AS duplicate_calls
FROM (
  SELECT called_at - LAG(called_at) OVER (
           PARTITION BY api_key, endpoint, payload_hash ORDER BY called_at) AS gap
  FROM api_calls
) t
WHERE gap <= INTERVAL '10 minutes';
""",
        "hint": "Within each identical group, compare each call with the previous one.",
        "mistake": "Comparing with the FIRST call of the group misses call 3 (18 min after call 1, but 10 min after call 2).",
        "follow_up": "Return the duplicate call_ids, so they can be refunded.",
    },
    {
        "id": "H9", "slug": "gpu-node-uptime", "title": "Total GPU node uptime",
        "pattern": "pair start/stop events with LEAD, sum intervals", "based_on": "DataLemur Server Utilization Time (Amazon)",
        "scenario": "Each GPU node logs 'start' and 'stop' events. Every start is followed by a stop for the same node. Finance bills by total running time.",
        "task": "Return one row, total_hours: the total running time of all nodes in hours, rounded down to a whole number.",
        "setup": """
CREATE TABLE node_events (node_id INT, status TEXT, at TIMESTAMP);
INSERT INTO node_events VALUES
  (1, 'start', '2026-08-01 08:00'), (1, 'stop', '2026-08-01 20:30'),
  (2, 'start', '2026-08-01 09:00'), (1, 'start', '2026-08-02 00:00'),
  (2, 'stop', '2026-08-02 09:00'), (1, 'stop', '2026-08-02 06:15');
""",
        "solution": """
SELECT FLOOR(EXTRACT(EPOCH FROM SUM(stop_at - at)) / 3600)::int AS total_hours
FROM (
  SELECT status, at, LEAD(at) OVER (PARTITION BY node_id ORDER BY at) AS stop_at
  FROM node_events
) t
WHERE status = 'start';
""",
        "hint": "For each start, the node's next event is its stop.",
        "mistake": "LEAD without PARTITION BY node_id pairs node 2's start with node 1's events. Rounding each interval before summing loses minutes.",
        "follow_up": "Return uptime per node per day, splitting runs that cross midnight.",
    },
    {
        "id": "H10", "slug": "managers-of-managers", "title": "Managers of managers",
        "pattern": "self-join twice (two levels of a hierarchy)", "based_on": "DataLemur Senior Managers (Google)",
        "scenario": "In an AI lab's org chart, a senior manager is someone who manages at least one person who is a manager themselves.",
        "task": "Return manager_name and direct_managers (how many of their direct reports manage someone). Order by direct_managers (highest first), then manager_name.",
        "setup": """
CREATE TABLE staff (emp_id INT PRIMARY KEY, name TEXT, manager_id INT);
INSERT INTO staff VALUES
  (1, 'Priya', NULL),
  (2, 'Omar', 1), (3, 'Lena', 1), (4, 'Tomas', 1),
  (5, 'Ana', 2), (6, 'Bo', 2), (7, 'Cy', 3), (8, 'Dev', 5),
  (9, 'Eve', 4);
""",
        "solution": """
SELECT boss.name AS manager_name, COUNT(DISTINCT mgr.emp_id) AS direct_managers
FROM staff boss
JOIN staff mgr ON mgr.manager_id = boss.emp_id
WHERE EXISTS (SELECT 1 FROM staff ic WHERE ic.manager_id = mgr.emp_id)
GROUP BY boss.emp_id, boss.name
ORDER BY direct_managers DESC, manager_name;
""",
        "hint": "Walk two levels down: boss → manager → someone the manager manages.",
        "mistake": "Joining three levels and counting rows counts Omar twice (he has two reports), so Priya gets 4 instead of 3.",
        "follow_up": "Return everyone with at least three levels below them, using a recursive CTE.",
    },
]
