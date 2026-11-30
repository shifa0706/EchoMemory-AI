# EchoMemory AI

A beginner-friendly personal memory assistant built with Python, Flask, SQLite and TF-IDF text matching.

## Features
- Save, edit and delete daily memories
- Search memories using natural-language-like queries
- Filter common date phrases: today, yesterday, this week, last week
- View a chronological memory timeline
- Generate a weekly highlights summary

## Setup
1. Install Python 3.10 or newer.
2. Open this folder in VS Code.
3. Create and activate a virtual environment:
   - Windows: `py -m venv venv` then `venv\Scripts\activate`
   - macOS/Linux: `python3 -m venv venv` then `source venv/bin/activate`
4. Install dependencies: `pip install -r requirements.txt`
5. Run: `python app.py`
6. Open `http://127.0.0.1:5000` in your browser.

The SQLite database is created automatically the first time the app runs.
