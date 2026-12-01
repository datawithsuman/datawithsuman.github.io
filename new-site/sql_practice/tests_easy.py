"""Hidden test cases for the Easy questions. Each test is a fresh set of rows for the SAME tables
(the CREATE TABLE lines come from the question's setup). Expected outputs are computed by
make_questions.mjs from the checked reference solution, so only the data lives here."""

TESTS = {
    "E1": [
        {"why": "no model has a card", "data": """
INSERT INTO models VALUES (1, 'pike-3b', 3), (2, 'lark-8b', 8);"""},
        {"why": "rows inserted out of order, every model has a card", "data": """
INSERT INTO models VALUES (7, 'swift-2b', 2), (3, 'crane-34b', 34), (5, 'egret-9b', 9);
INSERT INTO model_cards VALUES (1, 3, 'Apache-2.0', 2026), (2, 7, 'MIT', 2025), (3, 5, 'Llama-3', 2024);"""},
    ],
    "E2": [
        {"why": "only a root run, nothing to compare", "data": """
INSERT INTO runs VALUES (1, 'solo', 0.700, NULL);"""},
        {"why": "a deep chain of forks", "data": """
INSERT INTO runs VALUES
  (1, 'r1', 0.500, NULL), (2, 'r2', 0.600, 1), (3, 'r3', 0.700, 2),
  (4, 'r4', 0.650, 2), (5, 'r5', 0.999, 4);"""},
        {"why": "the parent has a higher run_id than the child", "data": """
INSERT INTO runs VALUES (10, 'late-parent', 0.700, NULL), (3, 'child', 0.720, 10), (4, 'worse-child', 0.690, 10);"""},
    ],
    "E3": [
        {"why": "no duplicates at all", "data": """
INSERT INTO eval_prompts VALUES (1, 'a'), (2, 'b'), (3, 'c');"""},
        {"why": "ties in copies are broken by text; a trailing space makes a different prompt", "data": """
INSERT INTO eval_prompts VALUES
  (1, 'Define overfitting'), (2, 'Explain RAG'), (3, 'Define overfitting'),
  (4, 'Explain RAG'), (5, 'List 3 metrics'), (6, 'List 3 metrics'), (7, 'List 3 metrics'),
  (8, 'Explain RAG ');"""},
    ],
    "E4": [
        {"why": "every user has made a call", "data": """
INSERT INTO api_users VALUES (1, 'a@example.com', '2026-01-01'), (2, 'b@example.com', '2026-01-02');
INSERT INTO api_calls VALUES (1, 2, '2026-01-03 10:00', 10), (2, 1, '2026-01-04 10:00', 20);"""},
        {"why": "the only call belongs to a user who isn't in api_users", "data": """
INSERT INTO api_users VALUES (3, 'c@example.com', '2026-02-01'), (1, 'a@example.com', '2026-02-02'), (2, 'b@example.com', '2026-02-03');
INSERT INTO api_calls VALUES (1, 99, '2026-02-04 10:00', 50);"""},
    ],
    "E5": [
        {"why": "rising every day", "data": """
INSERT INTO daily_latency VALUES ('2026-03-01', 100), ('2026-03-02', 110), ('2026-03-03', 120), ('2026-03-04', 130);"""},
        {"why": "gaps between every day, and one flat day", "data": """
INSERT INTO daily_latency VALUES ('2026-03-01', 100), ('2026-03-03', 200), ('2026-03-05', 300), ('2026-03-06', 300);"""},
        {"why": "across a month end and a year end", "data": """
INSERT INTO daily_latency VALUES ('2025-12-31', 380), ('2026-01-01', 390), ('2026-02-28', 400), ('2026-03-01', 450);"""},
    ],
    "E6": [
        {"why": "no sessions in November", "data": """
INSERT INTO chat_sessions VALUES (1, 1, '2026-10-31 23:59:59'), (2, 2, '2026-12-01 00:00:00');"""},
        {"why": "sessions right at the month edges", "data": """
INSERT INTO chat_sessions VALUES
  (1, 7, '2026-11-01 00:00:00'), (2, 7, '2026-11-12 10:00'), (3, 7, '2026-11-13 10:00'),
  (4, 7, '2026-11-14 10:00'), (5, 7, '2026-11-30 23:59:59'),
  (6, 8, '2026-11-30 23:59:59'), (7, 9, '2026-11-15 08:00');"""},
    ],
    "E7": [
        {"why": "nobody has all three", "data": """
INSERT INTO candidate_skills VALUES (1, 'Python'), (1, 'SQL'), (2, 'PyTorch'), (2, 'SQL'), (3, 'Python'), (3, 'PyTorch');"""},
        {"why": "repeated rows everywhere", "data": """
INSERT INTO candidate_skills VALUES
  (9, 'SQL'), (9, 'SQL'), (9, 'Python'), (9, 'Python'),
  (4, 'Python'), (4, 'PyTorch'), (4, 'SQL'), (4, 'SQL'), (4, 'Rust'),
  (2, 'PyTorch'), (2, 'PyTorch'), (2, 'Python');"""},
    ],
    "E8": [
        {"why": "no training runs yet", "data": """
INSERT INTO datasets VALUES (1, 'a'), (2, 'b');"""},
        {"why": "every run used synthetic data (NULL)", "data": """
INSERT INTO datasets VALUES (1, 'a'), (2, 'b'), (3, 'c');
INSERT INTO training_runs VALUES (1, NULL), (2, NULL);"""},
        {"why": "every dataset was used", "data": """
INSERT INTO datasets VALUES (1, 'a'), (2, 'b');
INSERT INTO training_runs VALUES (1, 2), (2, 1), (3, NULL);"""},
    ],
    "E9": [
        {"why": "events right at the year edges", "data": """
INSERT INTO suggestion_events VALUES
  (1, 'code-fix', 'shown', '2026-01-01 00:00:00'), (2, 'code-fix', 'accepted', '2026-01-01 00:00:05'),
  (3, 'code-fix', 'shown', '2026-06-01 09:00'), (4, 'code-fix', 'shown', '2026-12-31 23:59:59'),
  (5, 'code-fix', 'accepted', '2027-01-01 00:00:00'), (6, 'tagger', 'shown', '2027-01-02 10:00');"""},
        {"why": "one feature has every suggestion accepted", "data": """
INSERT INTO suggestion_events VALUES
  (1, 'search', 'shown', '2026-04-01 10:00'), (2, 'search', 'accepted', '2026-04-01 10:00'),
  (3, 'search', 'shown', '2026-04-02 10:00'), (4, 'search', 'accepted', '2026-04-02 10:01'),
  (5, 'alt-text', 'shown', '2026-05-01 10:00'), (6, 'alt-text', 'shown', '2026-05-02 10:00'),
  (7, 'alt-text', 'shown', '2026-05-03 10:00'), (8, 'alt-text', 'accepted', '2026-05-03 10:00');"""},
    ],
    "E10": [
        {"why": "first and last moment of the year", "data": """
INSERT INTO deployments VALUES (1, 'gateway', '2026-01-01 00:00:00'), (2, 'gateway', '2026-12-31 23:59:00'),
  (3, 'gateway', '2027-01-01 00:01:00');"""},
        {"why": "several deploys on one day, and a service with a single deploy", "data": """
INSERT INTO deployments VALUES
  (1, 'tokenizer', '2026-08-08 09:00'), (2, 'tokenizer', '2026-08-08 12:00'), (3, 'tokenizer', '2026-08-08 18:00'),
  (4, 'scheduler', '2026-03-03 10:00'), (5, 'scheduler', '2026-03-10 09:00'),
  (6, 'cache', '2026-05-05 05:05');"""},
    ],
}
