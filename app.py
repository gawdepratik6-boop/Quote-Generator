import json
import os
import sqlite3
import urllib.error
import urllib.request
from flask import Flask, flash, redirect, render_template, url_for

app = Flask(__name__)
app.secret_key = os.environ.get("FLASK_SECRET_KEY", "syit-quote-generator-secret")

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE_DIR, "quotes.db")


def get_db_connection():
    """Create and return a connection to the SQLite database."""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    """Initialize the quotes table if it does not exist."""
    conn = get_db_connection()
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS quotes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            quote TEXT NOT NULL,
            author TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
        """
    )
    conn.commit()
    conn.close()


def fetch_quote_from_api():
    """Fetch a random quote from an external API and return (quote, author)."""
    apis = [
        ("https://dummyjson.com/quotes/random", "dummyjson"),
        ("https://zenquotes.io/api/random", "zenquotes"),
    ]

    for url, provider in apis:
        try:
            req = urllib.request.Request(
                url,
                headers={"User-Agent": "SYIT-Quote-Generator/1.0"},
            )
            with urllib.request.urlopen(req, timeout=5) as response:
                data = json.loads(response.read().decode("utf-8"))

            if provider == "dummyjson" and "quote" in data and "author" in data:
                return data["quote"].strip(), data["author"].strip()

            if provider == "zenquotes" and isinstance(data, list) and data:
                item = data[0]
                if "q" in item and "a" in item:
                    return item["q"].strip(), item["a"].strip()
        except (urllib.error.URLError, TimeoutError, json.JSONDecodeError, KeyError):
            continue

    return None, None


@app.route("/")
def index():
    """Display the latest quote and full quote history."""
    conn = get_db_connection()
    history = conn.execute(
        "SELECT id, quote, author, created_at FROM quotes ORDER BY id DESC"
    ).fetchall()
    conn.close()

    latest_quote = history[0] if history else None
    return render_template("index.html", latest_quote=latest_quote, history=history)


@app.route("/fetch", methods=["POST"])
def fetch_quote():
    """Fetch a new random quote from the API and save it to the database."""
    quote_text, author = fetch_quote_from_api()

    if quote_text and author:
        conn = get_db_connection()
        conn.execute(
            "INSERT INTO quotes (quote, author) VALUES (?, ?)",
            (quote_text, author),
        )
        conn.commit()
        conn.close()
        flash("New quote fetched and saved to history!", "success")
    else:
        flash(
            "Could not fetch a quote right now. Please check your internet connection.",
            "error",
        )

    return redirect(url_for("index"))


@app.route("/clear", methods=["POST"])
def clear_history():
    """Delete all saved quotes from the database."""
    conn = get_db_connection()
    conn.execute("DELETE FROM quotes")
    conn.commit()
    conn.close()
    flash("Quote history cleared.", "success")
    return redirect(url_for("index"))


init_db()

if __name__ == "__main__":
    app.run(debug=True)
