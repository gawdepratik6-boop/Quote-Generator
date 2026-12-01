# Random Quote Generator (Flask)

A simple Flask web application that fetches random quotes from an external API (`dummyjson.com` with `zenquotes.io` fallback) and saves every fetched quote into a local SQLite database (`quotes.db`) as history.

## How to Run

1. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
2. Start the Flask app:
   ```bash
   python app.py
   ```
3. Open `http://127.0.0.1:5000` in your browser.
