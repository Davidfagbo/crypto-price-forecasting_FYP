from src.ingestion.update import next_start_ms


def test_next_start_is_midnight_utc_of_following_day():
    assert next_start_ms("2027-01-01") == 1798848000000   # 2 Jan 2027 00:00 UTC


def test_next_start_handles_month_and_year_end():
    assert next_start_ms("2026-12-31") == next_start_ms("2027-01-01") - 24 * 60 * 60 * 1000


def test_no_data_yet_starts_from_the_beginning():
    assert next_start_ms(None) == 0