"""Hidden hand-written test cases for the transaction questions (data only)."""

T = lambda why, data: {"why": why, "data": data}

TESTS = {
    "M31": [
        T("a single month", "INSERT INTO transactions VALUES (1, 1, 'debit', 40.00, '2026-07-07 07:00'), (2, 2, 'credit', 10.00, '2026-07-08 07:00');"),
        T("spend falls to almost nothing", "INSERT INTO transactions VALUES (1, 1, 'debit', 400.00, '2026-11-30 23:59:59'), (2, 1, 'debit', 1.00, '2026-12-01 00:00:00'), (3, 1, 'debit', 5.00, '2027-01-01 00:00:00');"),
    ],
    "M32": [
        T("a single category", "INSERT INTO card_spend VALUES (1, 1, 'cloud', 'debit', 10.00, '2026-01-01 09:00');"),
        T("refunds in several categories, and a tie", "INSERT INTO card_spend VALUES (1, 1, 'travel', 'debit', 50.00, '2026-01-01 09:00'), (2, 1, 'dining', 'debit', 80.00, '2026-01-02 09:00'), (3, 1, 'dining', 'refund', 30.00, '2026-01-03 09:00'), (4, 2, 'books', 'debit', 100.00, '2026-01-04 09:00'), (5, 2, 'books', 'refund', 50.00, '2026-01-05 09:00');"),
    ],
    "M33": [
        T("nobody went quiet", "INSERT INTO account_txns VALUES (1, 1, 5.00, '2026-01-01 09:00'), (2, 1, 5.00, '2026-01-29 23:59');"),
        T("a gap measured in calendar days, across a year end", "INSERT INTO account_txns VALUES (1, 7, 5.00, '2025-12-01 23:59'), (2, 7, 5.00, '2025-12-31 00:01'), (3, 8, 5.00, '2025-11-20 09:00'), (4, 8, 5.00, '2026-02-01 09:00');"),
    ],
    "M34": [
        T("nobody has two purchases", "INSERT INTO card_txns VALUES (1, 1, 10.00, '2026-01-01 09:00'), (2, 2, 20.00, '2026-01-01 09:00');"),
        T("rows stored newest first", "INSERT INTO card_txns VALUES (1, 5, 30.00, '2026-03-03 09:00'), (2, 5, 20.00, '2026-03-02 09:00'), (3, 5, 10.00, '2026-03-01 09:00');"),
    ],
    "H11": [
        T("nobody goes below zero", "INSERT INTO accounts VALUES (1, 10.00); INSERT INTO account_txns VALUES (1, 1, 'debit', 10.00, '2026-01-01 09:00');"),
        T("overdrawn by the very first debit, and same-time rows", "INSERT INTO accounts VALUES (1, 0.00), (2, 50.00); INSERT INTO account_txns VALUES (1, 1, 'debit', 0.01, '2026-01-01 09:00'), (2, 2, 'debit', 60.00, '2026-01-01 09:00'), (3, 2, 'credit', 20.00, '2026-01-01 09:00');"),
    ],
    "H12": [
        T("not enough history anywhere", "INSERT INTO card_txns VALUES (1, 1, 10.00, '2026-01-01 09:00'), (2, 1, 10.00, '2026-01-02 09:00'), (3, 1, 900.00, '2026-01-03 09:00');"),
        T("two flags in one account", "INSERT INTO card_txns VALUES (1, 4, 10.00, '2026-02-01 09:00'), (2, 4, 10.00, '2026-02-02 09:00'), (3, 4, 10.00, '2026-02-03 09:00'), (4, 4, 31.00, '2026-02-04 09:00'), (5, 4, 200.00, '2026-02-05 09:00');"),
    ],
    "H13": [
        T("nobody reaches 1,000", "INSERT INTO card_txns VALUES (1, 1, 999.99, '2026-01-01 09:00');"),
        T("reached on the very first purchase", "INSERT INTO card_txns VALUES (1, 2, 1500.00, '2026-03-03 09:00'), (2, 3, 600.00, '2026-03-01 09:00'), (3, 3, 400.00, '2026-03-31 09:00');"),
    ],
    "H14": [
        T("every day present", "INSERT INTO daily_card_spend VALUES (1, '2026-06-01', 1.00), (1, '2026-06-02', 2.00), (1, '2026-06-03', 3.00), (1, '2026-06-04', 4.00), (1, '2026-06-05', 5.00), (1, '2026-06-06', 6.00), (1, '2026-06-07', 7.00), (1, '2026-06-08', 8.00);"),
        T("days exactly 6 and 7 apart", "INSERT INTO daily_card_spend VALUES (3, '2026-06-01', 10.00), (3, '2026-06-07', 20.00), (3, '2026-06-08', 30.00);"),
    ],
}
