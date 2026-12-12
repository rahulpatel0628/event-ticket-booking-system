from app.db.session import engine


def test_tests_run_against_a_dedicated_database():
    assert engine.url.database == "event_booking_test"