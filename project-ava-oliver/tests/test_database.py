"""
Tests for the Agritrend SQLite schema and migration script.
"""

import os
import sqlite3
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from migrate import main


def test_migrate_creates_expected_tables():
    main()

    conn = sqlite3.connect("agritrend.db")
    try:
        table_names = {
            row[0]
            for row in conn.execute(
                "SELECT name FROM sqlite_master WHERE type='table'"
            ).fetchall()
        }
    finally:
        conn.close()

    assert {"records", "users", "dashboard_items"}.issubset(table_names)


def test_migrate_populates_records():
    main()

    conn = sqlite3.connect("agritrend.db")
    try:
        row_count = conn.execute("SELECT COUNT(*) FROM records").fetchone()[0]
    finally:
        conn.close()

    assert row_count > 0
