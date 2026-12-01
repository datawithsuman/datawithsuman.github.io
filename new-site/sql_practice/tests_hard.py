"""Hidden test cases for the Hard questions (data only; expected answers come from the checked solution)."""

T = lambda why, data: {"why": why, "data": data}

TESTS = {
    "H1": [
        T("a project with only two people", "INSERT INTO projects VALUES (1, 'tiny'); INSERT INTO annotators VALUES (1, 'Zoe', 1, 10), (2, 'Al', 1, 12);"),
        T("everyone on the same rate", "INSERT INTO projects VALUES (1, 'flat'); INSERT INTO annotators VALUES (1, 'C', 1, 20), (2, 'A', 1, 20), (3, 'B', 1, 20), (4, 'D', 1, 20);"),
    ],
    "H2": [
        T("every booking involves a banned account", "INSERT INTO accounts VALUES (1, true, 'renter'), (10, false, 'host'); INSERT INTO bookings VALUES (1, 1, 10, 'completed', '2026-10-01');"),
        T("a fully cancelled day, and a day outside the range", "INSERT INTO accounts VALUES (1, false, 'renter'), (10, false, 'host'); INSERT INTO bookings VALUES (1, 1, 10, 'cancelled_by_host', '2026-10-02'), (2, 1, 10, 'cancelled_by_renter', '2026-10-02'), (3, 1, 10, 'completed', '2026-09-30'), (4, 1, 10, 'completed', '2026-10-03');"),
    ],
    "H3": [
        T("no spike", "INSERT INTO traffic VALUES (1, '2026-01-01 00:00', 999), (2, '2026-01-01 00:01', 1000), (3, '2026-01-01 00:02', 5);"),
        T("a spike right at the start, qps exactly 1000", "INSERT INTO traffic VALUES (1, '2026-01-01 00:00', 1000), (2, '2026-01-01 00:01', 1000), (3, '2026-01-01 00:02', 1000), (4, '2026-01-01 00:03', 10);"),
    ],
    "H4": [
        T("nobody retained", "INSERT INTO user_actions VALUES (1, 1, 'chat', '2026-06-01 10:00'), (2, 2, 'chat', '2026-07-01 10:00');"),
        T("actions right at the month edges", "INSERT INTO user_actions VALUES (1, 1, 'chat', '2026-06-01 00:00'), (1, 2, 'chat', '2026-07-31 23:59'), (2, 3, 'chat', '2026-06-15 10:00'), (2, 4, 'chat', '2026-08-01 00:00');"),
    ],
    "H5": [
        T("one product, one year", "INSERT INTO api_spend VALUES (1, 'ocr', 50, '2026-01-01');"),
        T("spend falls", "INSERT INTO api_spend VALUES (1, 'tts', 400, '2025-03-03'), (2, 'tts', 100, '2026-03-03'), (3, 'tts', 100, '2026-04-04');"),
    ],
    "H6": [
        T("a single value", "INSERT INTO prompt_freq VALUES (7, 5);"),
        T("an even number of users", "INSERT INTO prompt_freq VALUES (1, 1), (3, 1), (8, 1), (20, 1);"),
    ],
    "H7": [
        T("nobody paid today", "INSERT INTO subscribers VALUES ('b', 'NEW'), ('a', 'RESURRECT');"),
        T("only brand-new payers", "INSERT INTO payments_today VALUES ('x', 5), ('w', 9);"),
    ],
    "H8": [
        T("no retries", "INSERT INTO api_calls VALUES (1, 'k', '/a', 'h1', '2026-01-01 00:00'), (2, 'k', '/a', 'h2', '2026-01-01 00:01');"),
        T("exactly 10 minutes, and 10 minutes plus a second", "INSERT INTO api_calls VALUES (1, 'k', '/a', 'h', '2026-01-01 00:00:00'), (2, 'k', '/a', 'h', '2026-01-01 00:10:00'), (3, 'k', '/a', 'h', '2026-01-01 00:20:01');"),
    ],
    "H9": [
        T("one run of 1.5 hours", "INSERT INTO node_events VALUES (1, 'start', '2026-01-01 10:00'), (1, 'stop', '2026-01-01 11:30');"),
        T("many short runs that add up", "INSERT INTO node_events VALUES (1, 'start', '2026-01-01 10:00'), (1, 'stop', '2026-01-01 10:40'), (2, 'start', '2026-01-01 10:10'), (2, 'stop', '2026-01-01 10:50'), (1, 'start', '2026-01-01 11:00'), (1, 'stop', '2026-01-01 11:41');"),
    ],
    "H10": [
        T("a flat team", "INSERT INTO staff VALUES (1, 'Lead', NULL), (2, 'A', 1), (3, 'B', 1);"),
        T("a deep chain", "INSERT INTO staff VALUES (1, 'A', NULL), (2, 'B', 1), (3, 'C', 2), (4, 'D', 3), (5, 'E', 4);"),
    ],
}
