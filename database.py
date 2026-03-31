"""
database.py - SQLite setup, connection logic, and seed data injection.
"""

import sqlite3
import uuid
from pathlib import Path

DB_PATH = Path("telemetry.db")


def get_connection() -> sqlite3.Connection:
    """Return a SQLite connection with Row factory for dict-like access."""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def init_db():
    """Create tables if they don't exist and seed one test device."""
    with get_connection() as conn:
        conn.executescript("""
            CREATE TABLE IF NOT EXISTS devices (
                id      TEXT PRIMARY KEY,
                name    TEXT NOT NULL,
                api_key TEXT NOT NULL UNIQUE
            );

            CREATE TABLE IF NOT EXISTS telemetry (
                id        INTEGER PRIMARY KEY AUTOINCREMENT,
                device_id TEXT NOT NULL REFERENCES devices(id),
                timestamp TEXT NOT NULL,
                payload   TEXT NOT NULL  -- stored as JSON string
            );
        """)

        # Seed a known test device so cURL examples work out of the box.
        SEED_ID  = "device-ocean-node-001"
        SEED_KEY = "test-api-key-marine-2026"
        SEED_NAME = "Oceanic Sensor Node Alpha"

        existing = conn.execute(
            "SELECT id FROM devices WHERE id = ?", (SEED_ID,)
        ).fetchone()

        if not existing:
            conn.execute(
                "INSERT INTO devices (id, name, api_key) VALUES (?, ?, ?)",
                (SEED_ID, SEED_NAME, SEED_KEY),
            )
            print(f"[DB] Seeded test device → id={SEED_ID}  api_key={SEED_KEY}")
        else:
            print("[DB] Test device already exists, skipping seed.")


def get_device_by_api_key(api_key: str) -> sqlite3.Row | None:
    """Look up a device by its API key. Returns None if not found."""
    with get_connection() as conn:
        return conn.execute(
            "SELECT * FROM devices WHERE api_key = ?", (api_key,)
        ).fetchone()


def insert_telemetry(device_id: str, timestamp: str, payload_json: str) -> int:
    """Insert a telemetry record and return the new row id."""
    with get_connection() as conn:
        cursor = conn.execute(
            "INSERT INTO telemetry (device_id, timestamp, payload) VALUES (?, ?, ?)",
            (device_id, timestamp, payload_json),
        )
        return cursor.lastrowid
