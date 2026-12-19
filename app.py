"""
app.py — Flask URL shortener with SQLite storage.

Run:
    pip install -r requirements.txt
    python app.py

Endpoints:
    POST /shorten   body: {"url": "https://example.com"}
    GET  /<code>    redirects to original URL
    GET  /stats     lists all shortened URLs
"""

import secrets
import string
import sqlite3
import os
from contextlib import contextmanager
from datetime import datetime, timezone

from flask import Flask, request, jsonify, redirect, abort

app = Flask(__name__)
DB_PATH = "urls.db"


@contextmanager
def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    try:
        yield conn
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def init_db():
    with get_db() as db:
        db.execute("""
            CREATE TABLE IF NOT EXISTS urls (
                id        INTEGER PRIMARY KEY AUTOINCREMENT,
                code      TEXT UNIQUE NOT NULL,
                original  TEXT NOT NULL,
                clicks    INTEGER DEFAULT 0,
                created   TEXT NOT NULL
            )
        """)


def generate_code(length: int = 6) -> str:
    chars = string.ascii_letters + string.digits
    return "".join(secrets.choice(chars) for _ in range(length))


@app.route("/shorten", methods=["POST"])
def shorten():
    data = request.get_json(force=True)
    original = data.get("url", "").strip()

    if not original.startswith(("http://", "https://")):
        return jsonify({"error": "Invalid URL. Must start with http:// or https://"}), 400

    # Check if URL already shortened
    with get_db() as db:
        existing = db.execute(
            "SELECT code FROM urls WHERE original = ?", (original,)
        ).fetchone()
        if existing:
            code = existing["code"]
        else:
            code = generate_code()
            while db.execute("SELECT 1 FROM urls WHERE code = ?", (code,)).fetchone():
                code = generate_code()
            db.execute(
                "INSERT INTO urls (code, original, created) VALUES (?, ?, ?)",
                (code, original, datetime.now(timezone.utc).isoformat()),
            )

    host = request.host_url
    return jsonify({"short_url": f"{host}{code}", "code": code}), 201


@app.route("/<code>")
def redirect_to(code: str):
    with get_db() as db:
        row = db.execute("SELECT original FROM urls WHERE code = ?", (code,)).fetchone()
        if not row:
            abort(404)
        db.execute("UPDATE urls SET clicks = clicks + 1 WHERE code = ?", (code,))
    return redirect(row["original"], code=302)


@app.route("/stats")
def stats():
    with get_db() as db:
        rows = db.execute(
            "SELECT code, original, clicks, created FROM urls ORDER BY clicks DESC"
        ).fetchall()
    return jsonify([dict(r) for r in rows])


if __name__ == "__main__":
    init_db()
    port = int(os.getenv("PORT", 5000))
    print(f"URL Shortener running on http://localhost:{port}")
    app.run(host="0.0.0.0", port=port, debug=False)
