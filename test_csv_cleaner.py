from csv_cleaner import clean_date, clean_price, clean_rows

FIELDS = ["name", "email", "signup_date", "price"]


def test_dates():
    assert clean_date("12/03/2026") == ("2026-03-12", True)
    assert clean_date("14 Mar 2026") == ("2026-03-14", True)
    assert clean_date("not-a-date") == ("not-a-date", False)


def test_prices():
    assert clean_price("$1,200.50") == ("1200.50", True)
    assert clean_price("NGN 5000") == ("5000", True)
    assert clean_price("free") == ("free", False)


def test_rows_dedupe_and_flag():
    rows = [
        {"name": "  adaeze okafor ", "email": "ADAEZE@EXAMPLE.COM", "signup_date": "12/03/2026", "price": "$10"},
        {"name": "Adaeze Okafor", "email": "adaeze@example.com", "signup_date": "2026-03-12", "price": "10"},
        {"name": "Chidi Nwosu", "email": "", "signup_date": "2026-03-14", "price": "$75"},
    ]
    cleaned, stats = clean_rows(rows, FIELDS)
    assert stats["rows_in"] == 3 and stats["rows_out"] == 2
    assert stats["duplicates_removed"] == 1
    assert cleaned[1]["email_missing"] == "yes"
