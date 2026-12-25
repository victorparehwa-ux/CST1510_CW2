"""
test_app.py - Automated tests for password hashing, authentication, analysis, and database helpers.

Run with:  pytest
"""

import sqlite3

import pandas as pd
import pytest

from app_model.analysis import DataAnalyzer
from app_model.records import add_record, search_records, update_record
from app_model.schema import create_user_table
from app_model.users import generate_hash, is_valid_hash, login_user, register_user


@pytest.fixture
def conn():
    """Provide a fresh in-memory SQLite database with users and records tables."""
    connection = sqlite3.connect(":memory:")
    create_user_table(connection)
    sample = pd.DataFrame([{"country": "Testland", "continent": "Europe", "cases": 100}])
    sample.to_sql("records", connection, if_exists="replace", index=False)
    yield connection
    connection.close()


def test_same_password_gives_different_hashes():
    """Salting means hashing the same password twice produces two different hashes."""
    first_hash = generate_hash("SecurePass123")
    second_hash = generate_hash("SecurePass123")
    assert first_hash != second_hash


def test_is_valid_hash_returns_true_for_right_password():
    """checkpw accepts the exact password that produced the stored hash."""
    hashed = generate_hash("SecurePass123")
    assert is_valid_hash("SecurePass123", hashed) is True


def test_is_valid_hash_returns_false_for_wrong_password():
    """checkpw rejects a password that does not match the stored hash."""
    hashed = generate_hash("SecurePass123")
    assert is_valid_hash("WrongPass456", hashed) is False


def test_register_user_rejects_short_password(conn):
    """Passwords shorter than 8 characters are rejected before inserting into the database."""
    ok, message = register_user(conn, "alice", "short")
    assert ok is False
    assert "8" in message


def test_register_user_rejects_duplicate_username(conn):
    """Registering an existing username fails because the column has a UNIQUE constraint."""
    first_ok, _ = register_user(conn, "alice", "SecurePass123")
    second_ok, message = register_user(conn, "alice", "AnotherPass123")
    assert first_ok is True
    assert second_ok is False
    assert "taken" in message.lower()


def test_login_user_same_message_for_wrong_username_and_password(conn):
    """Both failure cases return the same message to avoid revealing which usernames exist."""
    register_user(conn, "alice", "SecurePass123")
    ok_user, msg_wrong_user = login_user(conn, "nobody", "SecurePass123")
    ok_pass, msg_wrong_pass = login_user(conn, "alice", "WrongPass456")
    assert ok_user is False
    assert ok_pass is False
    assert msg_wrong_user == msg_wrong_pass


def test_update_record_returns_zero_for_missing_row_id(conn):
    """Updating a row_id that does not exist affects 0 rows."""
    changed = update_record(conn, 9999, "cases", 500)
    assert changed == 0


def test_search_records_raises_value_error_for_unknown_column(conn):
    """The column allowlist blocks unknown or injected column names with ValueError."""
    with pytest.raises(ValueError):
        search_records(conn, "country; DROP TABLE records; --", "Test")


def test_data_analyzer_ignores_zeros_and_handles_zero_cases():
    """DataAnalyzer excludes zeros from continent averages and avoids divide-by-zero in death_rate."""
    sample = pd.DataFrame([
        {"country": "A", "continent": "Europe", "cases": 100, "deaths": 10},
        {"country": "B", "continent": "Europe", "cases": 200, "deaths": 0},
        {"country": "C", "continent": "Europe", "cases": 0, "deaths": 0},
    ])
    analyzer = DataAnalyzer(sample)
    avg_deaths = analyzer.average_by_continent("deaths")
    result = analyzer.add_death_rate()

    assert avg_deaths["Europe"] == pytest.approx(10.0)
    assert result.loc[0, "death_rate"] == pytest.approx(0.1)
    assert pd.isna(result.loc[2, "death_rate"])
    assert "death_rate" not in sample.columns


def test_register_user_rejects_empty_or_whitespace_username(conn):
    """Whitespace-only usernames are stripped and rejected during registration."""
    ok, message = register_user(conn, "   ", "SecurePass123")
    assert ok is False
    assert "empty" in message.lower()


def test_add_record_raises_value_error_for_unknown_column(conn):
    """Inserting a dict with a column not in the records table raises ValueError."""
    with pytest.raises(ValueError):
        add_record(conn, {"country": "Nowhere", "unknown_col": 123})