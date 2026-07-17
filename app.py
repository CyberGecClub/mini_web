"""
Mini Browser - Flask backend
=============================
Serves the browser UI and exposes a small JSON API backed by SQLite
for persistent browsing history and bookmarks.

Run:
    pip install -r requirements.txt
    python app.py
Then open http://127.0.0.1:5000
"""

from flask import Flask, render_template, request, jsonify
import sqlite3
import os
from datetime import datetime, timezone

app = Flask(__name__)
DB_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "browser.db")


def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    conn = get_db()
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS history (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            url TEXT NOT NULL,
            title TEXT,
            visited_at TEXT NOT NULL
        )
        """
    )
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS bookmarks (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            url TEXT NOT NULL UNIQUE,
            title TEXT,
            created_at TEXT NOT NULL
        )
        """
    )
    conn.commit()
    conn.close()


# ---------------------------------------------------------------- pages ----

@app.route("/")
def index():
    return render_template("index.html")


# ------------------------------------------------------------- history -----

@app.route("/api/history", methods=["GET"])
def get_history():
    conn = get_db()
    rows = conn.execute(
        "SELECT id, url, title, visited_at FROM history ORDER BY id DESC LIMIT 100"
    ).fetchall()
    conn.close()
    return jsonify([dict(r) for r in rows])


@app.route("/api/history", methods=["POST"])
def add_history():
    data = request.get_json(force=True) or {}
    url = (data.get("url") or "").strip()
    title = (data.get("title") or url).strip()
    if not url:
        return jsonify({"error": "url is required"}), 400

    conn = get_db()
    conn.execute(
        "INSERT INTO history (url, title, visited_at) VALUES (?, ?, ?)",
        (url, title, datetime.now(timezone.utc).isoformat(timespec="seconds")),
    )
    conn.commit()
    new_id = conn.execute("SELECT last_insert_rowid() AS id").fetchone()["id"]
    conn.close()
    return jsonify({"id": new_id}), 201


@app.route("/api/history", methods=["DELETE"])
def clear_history():
    conn = get_db()
    conn.execute("DELETE FROM history")
    conn.commit()
    conn.close()
    return jsonify({"status": "cleared"})


# ------------------------------------------------------------ bookmarks ----

@app.route("/api/bookmarks", methods=["GET"])
def get_bookmarks():
    conn = get_db()
    rows = conn.execute(
        "SELECT id, url, title, created_at FROM bookmarks ORDER BY id DESC"
    ).fetchall()
    conn.close()
    return jsonify([dict(r) for r in rows])


@app.route("/api/bookmarks", methods=["POST"])
def add_bookmark():
    data = request.get_json(force=True) or {}
    url = (data.get("url") or "").strip()
    title = (data.get("title") or url).strip()
    if not url:
        return jsonify({"error": "url is required"}), 400

    conn = get_db()
    try:
        conn.execute(
            "INSERT INTO bookmarks (url, title, created_at) VALUES (?, ?, ?)",
            (url, title, datetime.now(timezone.utc).isoformat(timespec="seconds")),
        )
        conn.commit()
    except sqlite3.IntegrityError:
        conn.close()
        return jsonify({"error": "already bookmarked"}), 409

    new_id = conn.execute("SELECT last_insert_rowid() AS id").fetchone()["id"]
    conn.close()
    return jsonify({"id": new_id}), 201


@app.route("/api/bookmarks/by-url", methods=["DELETE"])
def delete_bookmark_by_url():
    data = request.get_json(force=True) or {}
    url = (data.get("url") or "").strip()
    conn = get_db()
    conn.execute("DELETE FROM bookmarks WHERE url = ?", (url,))
    conn.commit()
    conn.close()
    return jsonify({"status": "deleted"})


@app.route("/api/bookmarks/<int:bookmark_id>", methods=["DELETE"])
def delete_bookmark(bookmark_id):
    conn = get_db()
    conn.execute("DELETE FROM bookmarks WHERE id = ?", (bookmark_id,))
    conn.commit()
    conn.close()
    return jsonify({"status": "deleted"})


if __name__ == "__main__":
    init_db()
    app.run(debug=True, port=5000)
