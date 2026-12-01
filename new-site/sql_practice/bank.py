"""SQL practice: transaction-data questions (month-on-month growth, running balances, unusual amounts, …).
Mixed into Medium and Hard on the site; nothing labels which SQL features they need. Same fields as medium.py."""

BANK_MEDIUM = [
    {
        "id": "M31", "slug": "month-on-month-card-spend", "title": "Month-on-month card spend",
        "pattern": "monthly totals + LAG", "based_on": "common fintech question (MoM growth)",
        "scenario": "A card product logs debits (purchases) and credits (refunds and top-ups) in one table. The finance team tracks how total purchase spend moves from month to month. Every month in the data has at least one debit.",
        "task": "For 2026, return month ('YYYY-MM'), spend (total debits), prev_spend (the previous month's spend) and mom_pct (100 × (spend − prev_spend) ÷ prev_spend, rounded to 2; NULL for the first month). Order by month.",
        "setup": """
CREATE TABLE transactions (txn_id INT PRIMARY KEY, account_id INT, txn_type TEXT, amount_usd NUMERIC(10,2), txn_at TIMESTAMP);
INSERT INTO transactions VALUES
  (1, 1, 'debit', 120.00, '2026-01-05 10:00'), (2, 2, 'debit', 80.00, '2026-01-20 12:00'),
  (3, 1, 'credit', 500.00, '2026-01-25 09:00'), (4, 1, 'debit', 250.00, '2026-02-03 18:00'),
  (5, 2, 'debit', 50.00, '2026-02-28 23:59'), (6, 2, 'debit', 150.00, '2026-03-01 00:00'),
  (7, 1, 'credit', 40.00, '2026-03-10 11:00'), (8, 1, 'debit', 75.00, '2026-03-15 15:00'),
  (9, 1, 'debit', 999.00, '2025-12-31 23:00');
""",
        "solution": """
WITH monthly AS (
  SELECT DATE_TRUNC('month', txn_at) AS m, SUM(amount_usd) AS spend
  FROM transactions
  WHERE txn_type = 'debit' AND txn_at >= '2026-01-01' AND txn_at < '2027-01-01'
  GROUP BY 1
)
SELECT TO_CHAR(m, 'YYYY-MM') AS month,
       spend,
       LAG(spend) OVER (ORDER BY m) AS prev_spend,
       ROUND(100.0 * (spend - LAG(spend) OVER (ORDER BY m)) / LAG(spend) OVER (ORDER BY m), 2) AS mom_pct
FROM monthly
ORDER BY m;
""",
        "hint": "Get one row per month first. Then compare each month with the row before it.",
        "mistake": "Summing every row counts the 500 USD credit as spend, so January looks like 700. Forgetting the 2026 filter makes December 2025 the 'previous month' for January.",
        "follow_up": "Return the same table per account, so each account is compared with its own previous month.",
    },
    {
        "id": "M32", "slug": "spend-share-by-category", "title": "Share of spend by category",
        "pattern": "net totals per group + share of the grand total", "based_on": "common fintech question (percent of total)",
        "scenario": "Card transactions have a merchant category. Purchases are 'debit'; a 'refund' gives money back and should reduce that category's spend.",
        "task": "Return category, net_usd (debits minus refunds) and pct_of_total (each category's share of all net spend, rounded to 2). Order by net_usd (highest first), then category.",
        "setup": """
CREATE TABLE card_spend (txn_id INT PRIMARY KEY, account_id INT, category TEXT, txn_type TEXT, amount_usd NUMERIC(10,2), txn_at TIMESTAMP);
INSERT INTO card_spend VALUES
  (1, 1, 'groceries', 'debit', 60.00, '2026-04-01 09:00'), (2, 2, 'groceries', 'debit', 40.00, '2026-04-02 10:00'),
  (3, 1, 'travel', 'debit', 300.00, '2026-04-03 11:00'), (4, 3, 'cloud', 'debit', 150.00, '2026-04-04 12:00'),
  (5, 2, 'dining', 'debit', 25.00, '2026-04-05 20:00'), (6, 3, 'dining', 'debit', 25.00, '2026-04-06 21:00'),
  (7, 1, 'travel', 'refund', 100.00, '2026-04-09 08:00');
""",
        "solution": """
SELECT category,
       SUM(CASE WHEN txn_type = 'refund' THEN -amount_usd ELSE amount_usd END) AS net_usd,
       ROUND(100 * SUM(CASE WHEN txn_type = 'refund' THEN -amount_usd ELSE amount_usd END)
             / SUM(SUM(CASE WHEN txn_type = 'refund' THEN -amount_usd ELSE amount_usd END)) OVER (), 2) AS pct_of_total
FROM card_spend
GROUP BY category
ORDER BY net_usd DESC, category;
""",
        "hint": "You need each group's total AND the total of all groups in the same row.",
        "mistake": "Adding refunds as spend makes travel 400 and the shares wrong (travel 57.14% instead of 40%).",
        "follow_up": "Return the share per account instead: each category as a % of that account's own spend.",
    },
    {
        "id": "M33", "slug": "accounts-that-went-quiet", "title": "Accounts that went quiet",
        "pattern": "gap to the previous row per account", "based_on": "common fintech question (days since last transaction)",
        "scenario": "Risk wants accounts that had a long silent spell: 30 days or more between two transactions in a row.",
        "task": "Return account_id and longest_gap_days (the most calendar days between two consecutive transactions of that account) for accounts where it is at least 30. Order by longest_gap_days (highest first), then account_id.",
        "setup": """
CREATE TABLE account_txns (txn_id INT PRIMARY KEY, account_id INT, amount_usd NUMERIC(10,2), txn_at TIMESTAMP);
INSERT INTO account_txns VALUES
  (1, 1, 20.00, '2026-01-01 09:00'), (2, 1, 35.00, '2026-01-10 09:00'), (3, 1, 12.00, '2026-03-01 18:00'), (4, 1, 8.00, '2026-03-05 10:00'),
  (5, 2, 50.00, '2026-01-05 10:00'), (6, 2, 15.00, '2026-01-20 10:00'), (7, 2, 60.00, '2026-02-10 10:00'),
  (8, 3, 99.00, '2026-02-01 23:00'), (9, 3, 45.00, '2026-03-03 07:00'),
  (10, 4, 70.00, '2026-02-14 12:00');
""",
        "solution": """
WITH gaps AS (
  SELECT account_id,
         txn_at::date - LAG(txn_at::date) OVER (PARTITION BY account_id ORDER BY txn_at) AS gap
  FROM account_txns
)
SELECT account_id, MAX(gap) AS longest_gap_days
FROM gaps
GROUP BY account_id
HAVING MAX(gap) >= 30
ORDER BY longest_gap_days DESC, account_id;
""",
        "hint": "For each transaction, find the date of the same account's previous one.",
        "mistake": "Last date minus first date is the whole span, not a gap: account 2 spans 36 days but never went 30 days without a transaction.",
        "follow_up": "Return accounts with no transaction in the last 30 days before 2026-03-31.",
    },
    {
        "id": "M34", "slug": "first-vs-latest-purchase", "title": "First vs latest purchase",
        "pattern": "first and last value per group (watch the window frame)", "based_on": "common fintech question (FIRST_VALUE / LAST_VALUE)",
        "scenario": "Growth compares each card holder's first purchase with their most recent one, to see whether people spend more over time.",
        "task": "For accounts with at least two purchases, return account_id, first_amount, latest_amount and change_pct (100 × (latest − first) ÷ first, rounded to 2). Order by account_id.",
        "setup": """
CREATE TABLE card_txns (txn_id INT PRIMARY KEY, account_id INT, amount_usd NUMERIC(10,2), txn_at TIMESTAMP);
INSERT INTO card_txns VALUES
  (1, 1, 50.00, '2026-01-01 10:00'), (2, 2, 200.00, '2026-01-03 09:00'), (3, 1, 80.00, '2026-02-01 10:00'),
  (4, 3, 15.00, '2026-02-02 11:00'), (5, 2, 260.00, '2026-02-20 09:00'), (6, 1, 40.00, '2026-03-01 10:00');
""",
        "solution": """
WITH s AS (
  SELECT account_id,
         FIRST_VALUE(amount_usd) OVER w AS first_amount,
         LAST_VALUE(amount_usd) OVER w AS latest_amount,
         COUNT(*) OVER (PARTITION BY account_id) AS n
  FROM card_txns
  WINDOW w AS (PARTITION BY account_id ORDER BY txn_at
               ROWS BETWEEN UNBOUNDED PRECEDING AND UNBOUNDED FOLLOWING)
)
SELECT DISTINCT account_id, first_amount, latest_amount,
       ROUND(100.0 * (latest_amount - first_amount) / first_amount, 2) AS change_pct
FROM s
WHERE n >= 2
ORDER BY account_id;
""",
        "hint": "Check account 1 by hand: its first purchase is 50 and its latest is 40. Does your query agree on every row?",
        "mistake": "LAST_VALUE with the default frame stops at the current row, so it returns each row's own amount, not the latest one.",
        "follow_up": "Return the largest purchase and when it happened, per account.",
    },
]

BANK_HARD = [
    {
        "id": "H11", "slug": "first-overdraft", "title": "First overdraft",
        "pattern": "running balance per account (and same-time rows)", "based_on": "common fintech question (running balance)",
        "scenario": "Each account starts with an opening balance. Credits add money and debits take it away. Two transactions can share a timestamp; then the lower txn_id is applied first.",
        "task": "For each account whose balance ever drops below zero, return account_id, txn_id and balance_after for the FIRST transaction that took it below zero. Order by account_id.",
        "setup": """
CREATE TABLE accounts (account_id INT PRIMARY KEY, opening_balance NUMERIC(10,2));
CREATE TABLE account_txns (txn_id INT PRIMARY KEY, account_id INT, txn_type TEXT, amount_usd NUMERIC(10,2), txn_at TIMESTAMP);
INSERT INTO accounts VALUES (1, 100.00), (2, 0.00), (3, 500.00);
INSERT INTO account_txns VALUES
  (1, 1, 'debit', 60.00, '2026-05-01 09:00'), (2, 1, 'debit', 50.00, '2026-05-02 09:00'),
  (3, 1, 'credit', 200.00, '2026-05-03 09:00'), (4, 1, 'debit', 300.00, '2026-05-04 09:00'),
  (5, 2, 'credit', 50.00, '2026-05-01 10:00'), (6, 2, 'debit', 50.00, '2026-05-02 10:00'),
  (7, 2, 'credit', 30.00, '2026-05-03 10:00'), (8, 2, 'debit', 40.00, '2026-05-03 10:00'),
  (9, 3, 'debit', 120.00, '2026-05-02 12:00');
""",
        "solution": """
WITH running AS (
  SELECT t.account_id, t.txn_id, t.txn_at,
         a.opening_balance + SUM(CASE WHEN t.txn_type = 'credit' THEN t.amount_usd ELSE -t.amount_usd END)
           OVER (PARTITION BY t.account_id ORDER BY t.txn_at, t.txn_id) AS balance_after
  FROM account_txns t
  JOIN accounts a ON a.account_id = t.account_id
)
SELECT DISTINCT ON (account_id) account_id, txn_id, balance_after
FROM running
WHERE balance_after < 0
ORDER BY account_id, txn_at, txn_id;
""",
        "hint": "Track the balance after every transaction, in the order the money moved. Then find where each account first dips below zero.",
        "mistake": "Ordering the running total by txn_at alone treats same-time rows as one step: transactions 7 and 8 both get 20, so account 2 never looks overdrawn.",
        "follow_up": "Return how long each account stayed below zero before a credit brought it back.",
    },
    {
        "id": "H12", "slug": "unusually-large-purchases", "title": "Unusually large purchases",
        "pattern": "average of the PREVIOUS rows only, per account", "based_on": "common fintech question (anomaly vs user average)",
        "scenario": "Fraud checks flag a purchase when it is more than three times the account's average of its earlier purchases. With fewer than three earlier purchases there isn't enough history, so nothing is flagged.",
        "task": "Return txn_id, account_id, amount_usd and prev_avg (the average of that account's earlier purchases, rounded to 2) for every flagged purchase. Order by txn_id.",
        "setup": """
CREATE TABLE card_txns (txn_id INT PRIMARY KEY, account_id INT, amount_usd NUMERIC(10,2), txn_at TIMESTAMP);
INSERT INTO card_txns VALUES
  (1, 1, 20.00, '2026-06-01 09:00'), (2, 2, 10.00, '2026-06-01 10:00'), (3, 1, 30.00, '2026-06-02 09:00'),
  (4, 2, 500.00, '2026-06-02 10:00'), (5, 1, 25.00, '2026-06-03 09:00'), (6, 3, 5.00, '2026-06-03 11:00'),
  (7, 1, 100.00, '2026-06-04 09:00'), (8, 2, 15.00, '2026-06-04 10:00'), (9, 3, 5.00, '2026-06-04 11:00'),
  (10, 1, 90.00, '2026-06-05 09:00'), (11, 2, 600.00, '2026-06-05 10:00'), (12, 3, 5.00, '2026-06-05 11:00'),
  (13, 3, 15.00, '2026-06-06 11:00');
""",
        "solution": """
WITH s AS (
  SELECT txn_id, account_id, amount_usd,
         AVG(amount_usd) OVER w AS prev_avg,
         COUNT(*) OVER w AS prev_n
  FROM card_txns
  WINDOW w AS (PARTITION BY account_id ORDER BY txn_at
               ROWS BETWEEN UNBOUNDED PRECEDING AND 1 PRECEDING)
)
SELECT txn_id, account_id, amount_usd, ROUND(prev_avg, 2) AS prev_avg
FROM s
WHERE prev_n >= 3 AND amount_usd > 3 * prev_avg
ORDER BY txn_id;
""",
        "hint": "The average must stop at the row BEFORE the current purchase.",
        "mistake": "Including the current purchase in the average hides the spike: for transaction 7, the average becomes 43.75, and 100 is no longer more than 3× it.",
        "follow_up": "Compare with the account's median instead of its average, so one past spike doesn't hide the next.",
    },
    {
        "id": "H13", "slug": "first-thousand-spent", "title": "When did they spend their first 1,000?",
        "pattern": "running total per account, first row past a threshold", "based_on": "common fintech question (cumulative milestone)",
        "scenario": "A rewards programme gives a badge when an account's total purchases reach 1,000 USD. Marketing wants to know how quickly people get there.",
        "task": "For accounts whose total purchases reach at least 1,000, return account_id, reached_on (the date of the purchase that got them there) and days_to_reach (calendar days from their first purchase). Order by days_to_reach, then account_id.",
        "setup": """
CREATE TABLE card_txns (txn_id INT PRIMARY KEY, account_id INT, amount_usd NUMERIC(10,2), txn_at TIMESTAMP);
INSERT INTO card_txns VALUES
  (1, 1, 300.00, '2026-01-01 10:00'), (2, 1, 500.00, '2026-01-10 10:00'), (3, 1, 250.00, '2026-01-15 10:00'), (4, 1, 900.00, '2026-02-01 10:00'),
  (5, 2, 999.99, '2026-02-01 08:00'), (6, 2, 0.01, '2026-02-02 08:00'),
  (7, 3, 100.00, '2026-02-03 09:00'), (8, 3, 200.00, '2026-02-04 09:00');
""",
        "solution": """
WITH c AS (
  SELECT account_id, txn_at,
         SUM(amount_usd) OVER (PARTITION BY account_id ORDER BY txn_at, txn_id) AS spent,
         MIN(txn_at) OVER (PARTITION BY account_id) AS first_at
  FROM card_txns
), reached AS (
  SELECT DISTINCT ON (account_id) account_id, txn_at::date AS reached_on,
         txn_at::date - first_at::date AS days_to_reach
  FROM c
  WHERE spent >= 1000
  ORDER BY account_id, txn_at
)
SELECT account_id, reached_on, days_to_reach
FROM reached
ORDER BY days_to_reach, account_id;
""",
        "hint": "Track how much each account has spent so far after every purchase.",
        "mistake": "Using > 1000 misses account 2, which reaches exactly 1,000.00. Taking the date of the account's biggest purchase is a different question.",
        "follow_up": "Return each account's date for every 1,000 reached (1,000, 2,000, …).",
    },
    {
        "id": "H14", "slug": "seven-day-spend-with-gaps", "title": "Seven-day spend when days are missing",
        "pattern": "moving sum over calendar days, not rows (RANGE with an interval)", "based_on": "common fintech question (rolling window by date)",
        "scenario": "A daily table has one row per account per day WITH spend; days with no spend have no row. The app shows each account's spend over the last 7 calendar days (the day itself and the 6 before).",
        "task": "Return account_id, day, spend and rolling_7d for every row. Order by account_id, then day.",
        "setup": """
CREATE TABLE daily_card_spend (account_id INT, day DATE, spend NUMERIC(10,2));
INSERT INTO daily_card_spend VALUES
  (1, '2026-06-01', 10.00), (1, '2026-06-02', 20.00), (1, '2026-06-05', 30.00), (1, '2026-06-09', 40.00), (1, '2026-06-10', 50.00),
  (2, '2026-06-01', 5.00), (2, '2026-06-08', 7.00);
""",
        "solution": """
SELECT account_id, day, spend,
       SUM(spend) OVER (PARTITION BY account_id ORDER BY day
                        RANGE BETWEEN INTERVAL '6 days' PRECEDING AND CURRENT ROW) AS rolling_7d
FROM daily_card_spend
ORDER BY account_id, day;
""",
        "hint": "Missing days still count as days. For account 1 on 10 Jun, only 5, 9 and 10 Jun fall in its last 7 days.",
        "mistake": "ROWS BETWEEN 6 PRECEDING counts the last 7 ROWS, so for 10 Jun it adds 1 and 2 Jun too (150 instead of 120).",
        "follow_up": "Return the 7-day AVERAGE per day, counting days with no spend as 0.",
    },
]
