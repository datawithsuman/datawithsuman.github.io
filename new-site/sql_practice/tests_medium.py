"""Hidden test cases for the Medium questions (data only; expected answers come from the checked solution)."""

T = lambda why, data: {"why": why, "data": data}

TESTS = {
    "M1": [
        T("only one distinct H100 price", "INSERT INTO gpu_offers VALUES (1, 'a', 'H100', 4.00), (2, 'b', 'H100', 4.00), (3, 'c', 'A100', 9.99);"),
        T("no H100 offers at all", "INSERT INTO gpu_offers VALUES (1, 'a', 'A100', 2.00);"),
        T("ties below the top price", "INSERT INTO gpu_offers VALUES (1, 'a', 'H100', 1.00), (2, 'b', 'H100', 2.00), (3, 'c', 'H100', 3.00), (4, 'd', 'H100', 3.00);"),
    ],
    "M2": [
        T("every score tied", "INSERT INTO leaderboard VALUES ('a', 'x', 50), ('b', 'x', 50), ('c', 'x', 50);"),
        T("ties at the top", "INSERT INTO leaderboard VALUES ('a', 'y', 10), ('b', 'y', 20), ('c', 'y', 30), ('d', 'y', 30), ('e', 'z', 1), ('f', 'z', 2), ('g', 'z', 3);"),
    ],
    "M3": [
        T("every team tied", "INSERT INTO hackathon_scores VALUES ('b', 70), ('a', 70), ('c', 70);"),
        T("a single team", "INSERT INTO hackathon_scores VALUES ('solo', 42.5);"),
    ],
    "M4": [
        T("no tool repeats three times", "INSERT INTO agent_steps VALUES (1, 'a'), (2, 'a'), (3, 'b'), (4, 'a'), (5, 'a');"),
        T("step ids skip numbers", "INSERT INTO agent_steps VALUES (2, 'search'), (5, 'search'), (9, 'search'), (10, 'browser');"),
        T("the streak is at the very end", "INSERT INTO agent_steps VALUES (1, 'x'), (2, 'y'), (3, 'y'), (4, 'y');"),
    ],
    "M5": [
        T("every model tied", "INSERT INTO teams VALUES (1, 'ops'); INSERT INTO models VALUES (1, 'b', 1, 0.5), (2, 'a', 1, 0.5);"),
        T("a team with no models", "INSERT INTO teams VALUES (2, 'search'), (1, 'audio'), (3, 'empty'); INSERT INTO models VALUES (9, 'z', 2, 0.7), (8, 'y', 2, 0.9), (7, 'x', 1, 0.6);"),
    ],
    "M6": [
        T("everyone comes back", "INSERT INTO app_logins VALUES (1, '2026-01-31'), (1, '2026-02-01'), (2, '2026-02-28'), (2, '2026-03-01');"),
        T("one user who never returns", "INSERT INTO app_logins VALUES (7, '2026-05-05');"),
    ],
    "M7": [
        T("nobody has three mentees", "INSERT INTO engineers VALUES (1, 'A', NULL), (2, 'B', 1), (3, 'C', 1);"),
        T("exactly three mentees", "INSERT INTO engineers VALUES (1, 'Zed', NULL), (2, 'Amy', NULL), (3, 'x', 1), (4, 'y', 1), (5, 'z', 1), (6, 'w', 2);"),
    ],
    "M8": [
        T("everyone tied", "INSERT INTO collaborations VALUES (3, 4, '2026-01-01'), (1, 2, '2026-01-02');"),
        T("one user on both sides", "INSERT INTO collaborations VALUES (5, 6, '2026-01-01'), (6, 7, '2026-01-02'), (7, 5, '2026-01-03'), (5, 8, '2026-01-04');"),
    ],
    "M9": [
        T("only the base checkpoint", "INSERT INTO checkpoints VALUES (1, NULL);"),
        T("a chain stored out of order", "INSERT INTO checkpoints VALUES (3, 2), (1, NULL), (2, 1);"),
    ],
    "M10": [
        T("an even number of slots", "INSERT INTO talk_slots VALUES (1, 'a'), (2, 'b'), (3, 'c'), (4, 'd');"),
        T("a single slot", "INSERT INTO talk_slots VALUES (1, 'only');"),
    ],
    "M11": [
        T("a one-model catalogue", "INSERT INTO catalogue VALUES ('m1'); INSERT INTO usage_log VALUES (2, 'm1'), (1, 'm2'), (3, 'm1'), (3, 'm1');"),
        T("nobody tried everything", "INSERT INTO catalogue VALUES ('a'), ('b'); INSERT INTO usage_log VALUES (1, 'a'), (2, 'b'), (3, 'c'), (3, 'd');"),
    ],
    "M12": [
        T("every change is after the date", "INSERT INTO price_changes VALUES ('x', 3, '2026-09-01'), ('y', 4, '2026-08-17');"),
        T("several changes before the date", "INSERT INTO price_changes VALUES ('z', 9, '2026-01-01'), ('z', 7, '2026-05-01'), ('z', 2, '2026-08-16'), ('z', 1, '2026-12-01');"),
    ],
    "M13": [
        T("every first reply is fast", "INSERT INTO support_chats VALUES (1, 1, '2026-01-01 09:00', 1), (2, 2, '2026-01-01 09:00', 5);"),
        T("the first chat by time isn't the lowest chat_id", "INSERT INTO support_chats VALUES (1, 1, '2026-02-05 09:00', 2), (2, 1, '2026-02-01 09:00', 40), (3, 2, '2026-02-02 09:00', 4);"),
    ],
    "M14": [
        T("all invoices failed", "INSERT INTO invoices VALUES (1, 'apac', 'failed', 10, '2026-03-03'), (2, 'apac', 'failed', 15, '2026-03-04');"),
        T("across a year end", "INSERT INTO invoices VALUES (1, 'us', 'paid', 10, '2026-12-31'), (2, 'eu', 'paid', 20, '2027-01-01'), (3, 'us', 'failed', 5, '2027-01-02'), (4, 'us', 'paid', 7, '2027-01-03');"),
    ],
    "M15": [
        T("the first chunk fills the window exactly", "INSERT INTO retrieved_chunks VALUES (1, 'big.md#1', 1, 4000), (2, 'tiny.md#1', 2, 1);"),
        T("every chunk fits", "INSERT INTO retrieved_chunks VALUES (1, 'a.md', 2, 100), (2, 'b.md', 1, 200), (3, 'c.md', 3, 300);"),
    ],
    "M16": [
        T("exactly seven days", "INSERT INTO gpu_spend VALUES ('2026-01-01', 'a', 1), ('2026-01-02', 'a', 2), ('2026-01-03', 'a', 3), ('2026-01-04', 'a', 4), ('2026-01-05', 'a', 5), ('2026-01-06', 'a', 6), ('2026-01-07', 'a', 7);"),
        T("several teams on the same days", "INSERT INTO gpu_spend VALUES ('2026-02-01', 'a', 10), ('2026-02-01', 'b', 10), ('2026-02-02', 'a', 10), ('2026-02-03', 'a', 10), ('2026-02-04', 'a', 10), ('2026-02-05', 'a', 10), ('2026-02-06', 'a', 10), ('2026-02-07', 'a', 10), ('2026-02-07', 'b', 15), ('2026-02-08', 'a', 3);"),
    ],
    "M17": [
        T("ties broken alphabetically", "INSERT INTO model_ratings VALUES ('bob', 'zeta', 4, '2026-02-01'), ('amy', 'alpha', 4, '2026-02-02');"),
        T("the top user and top model share a name", "INSERT INTO model_ratings VALUES ('nova', 'nova', 5, '2026-02-03'), ('nova', 'lumen', 2, '2026-02-04'), ('kai', 'nova', 5, '2026-02-05');"),
    ],
    "M18": [
        T("no requests at all", ""),
        T("values right on the boundaries", "INSERT INTO requests VALUES (1, 999), (2, 1000), (3, 8000), (4, 8001);"),
    ],
    "M19": [
        T("nobody got a code", "INSERT INTO console_users VALUES (2, 'b@example.com'), (1, 'a@example.com');"),
        T("one user always verifies", "INSERT INTO console_users VALUES (1, 'a@example.com'), (2, 'b@example.com'); INSERT INTO otp_attempts VALUES (1, '2026-01-01 09:00', 'verified'), (1, '2026-01-02 09:00', 'verified'), (9, '2026-01-02 09:00', 'expired');"),
    ],
    "M20": [
        T("nobody has three top-ups", "INSERT INTO top_ups VALUES (1, 5, '2026-01-01 09:00'), (1, 5, '2026-01-02 09:00');"),
        T("top-ups stored newest first", "INSERT INTO top_ups VALUES (4, 30, '2026-03-03 09:00'), (4, 20, '2026-03-02 09:00'), (4, 10, '2026-03-01 09:00');"),
    ],
    "M21": [
        T("a plan with only search time", "INSERT INTO user_plans VALUES (1, 'free'), (2, 'pro'); INSERT INTO mode_minutes VALUES (1, 'search', 10), (2, 'chat', 5), (2, 'code', 15);"),
        T("several users on one plan", "INSERT INTO user_plans VALUES (1, 'team'), (2, 'team'), (3, 'team'); INSERT INTO mode_minutes VALUES (1, 'chat', 1), (2, 'chat', 1), (3, 'code', 1);"),
    ],
    "M22": [
        T("a single day", "INSERT INTO daily_tokens VALUES (5, '2026-01-01', 333);"),
        T("rows stored out of order", "INSERT INTO daily_tokens VALUES (1, '2026-03-04', 40), (1, '2026-03-01', 10), (1, '2026-03-03', 30), (1, '2026-03-02', 20);"),
    ],
    "M23": [
        T("a category with one plugin", "INSERT INTO plugin_sales VALUES ('voice', 'tts-max', 10, '2026-06-01'), ('voice', 'tts-max', 5, '2026-06-02');"),
        T("ties and a 2025 sale", "INSERT INTO plugin_sales VALUES ('ops', 'b-bot', 50, '2026-01-01'), ('ops', 'a-bot', 50, '2026-01-02'), ('ops', 'c-bot', 49, '2026-01-03'), ('ops', 'c-bot', 500, '2025-06-01');"),
    ],
    "M24": [
        T("no events yet", "INSERT INTO invites VALUES (1, 'a@example.com', '2026-01-01'), (2, 'b@example.com', '2026-01-01');"),
        T("every invite accepted, some twice", "INSERT INTO invites VALUES (1, 'a@example.com', '2026-01-01'), (2, 'b@example.com', '2026-01-01'); INSERT INTO invite_events VALUES (1, 'accepted', '2026-01-02 09:00'), (1, 'accepted', '2026-01-02 09:05'), (2, 'bounced', '2026-01-02 09:00'), (2, 'accepted', '2026-01-03 09:00');"),
    ],
    "M25": [
        T("history only", "INSERT INTO usage_history VALUES (2, 7, 4), (1, 7, 4), (1, 8, 9);"),
        T("this week only, some after the cut-off", "INSERT INTO usage_this_week VALUES (1, 1, '2026-08-01 00:00'), (1, 1, '2026-08-05 00:00'), (2, 1, '2026-08-04 23:59:59');"),
    ],
    "M26": [
        T("one reading in a day", "INSERT INTO gpu_temps VALUES (1, '2026-01-01 12:00', 61);"),
        T("readings either side of midnight", "INSERT INTO gpu_temps VALUES (1, '2026-01-01 23:59', 70), (2, '2026-01-02 00:00', 50), (3, '2026-01-01 22:00', 65), (4, '2026-01-02 00:01', 51);"),
    ],
    "M27": [
        T("one product", "INSERT INTO monthly_signups VALUES ('ocr-api', '2026-05-01', 77);"),
        T("two launches with equal signups", "INSERT INTO monthly_signups VALUES ('zeta', '2026-01-01', 100), ('alpha', '2026-03-01', 100), ('alpha', '2026-02-01', 100);"),
    ],
    "M28": [
        T("nobody has a streak", "INSERT INTO commits VALUES (1, 1, '2026-01-01 09:00'), (2, 1, '2026-01-03 09:00'), (3, 1, '2026-01-05 09:00');"),
        T("a streak across a month end, and two streaks", "INSERT INTO commits VALUES (1, 5, '2026-03-31 09:00'), (2, 5, '2026-04-01 09:00'), (3, 5, '2026-04-02 09:00'), (4, 6, '2026-01-01 09:00'), (5, 6, '2026-01-02 09:00'), (6, 6, '2026-01-03 09:00'), (7, 6, '2026-02-01 09:00'), (8, 6, '2026-02-02 09:00'), (9, 6, '2026-02-03 09:00');"),
    ],
    "M29": [
        T("a single run", "INSERT INTO eval_runs VALUES (1, 4, '2026-03-03 03:03');"),
        T("everyone's latest day is the same", "INSERT INTO eval_runs VALUES (1, 2, '2026-05-01 09:00'), (2, 1, '2026-05-01 10:00'), (3, 1, '2026-05-01 11:00'), (4, 1, '2026-04-30 11:00');"),
    ],
    "M30": [
        T("the user already follows everything", "INSERT INTO friends VALUES (1, 2), (2, 1); INSERT INTO follows VALUES (1, 'a'), (1, 'b'), (2, 'a');"),
        T("a friend who follows nothing", "INSERT INTO friends VALUES (1, 2), (2, 1), (1, 3), (3, 1); INSERT INTO follows VALUES (3, 'x'), (3, 'y');"),
    ],
}
