
import sqlite3
from datetime import datetime

DB_NAME = "legal_auditor.db"


def initialize_database():

    conn = sqlite3.connect(DB_NAME)

    conn.execute("""
        CREATE TABLE IF NOT EXISTS audits (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            filename TEXT,
            audit_date TEXT,
            risk_score INTEGER,
            risk_level TEXT,
            total_risks INTEGER
        )
    """)

    conn.commit()
    conn.close()


def save_audit(filename, result):

    conn = sqlite3.connect(DB_NAME)

    conn.execute("""
        INSERT INTO audits
        (filename, audit_date, risk_score, risk_level, total_risks)
        VALUES (?, ?, ?, ?, ?)
    """, (
        filename,
        datetime.now().strftime("%Y-%m-%d %H:%M"),
        result["score"],
        result["overall"],
        len(result["risks"])
    ))

    conn.commit()
    conn.close()


def get_audit_history():

    conn = sqlite3.connect(DB_NAME)

    rows = conn.execute("""
        SELECT * FROM audits ORDER BY id DESC
    """).fetchall()

    conn.close()

    return rows
