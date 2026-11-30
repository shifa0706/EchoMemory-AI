from datetime import date, datetime, timedelta
import re
from flask import Flask, render_template, request, redirect, url_for, flash, jsonify
from database import init_db, add_memory, get_all_memories, get_memory, update_memory, delete_memory
from ai_engine import search_memories, make_weekly_summary, detect_date_filter

app = Flask(__name__)
app.secret_key = "change-this-secret-key"
init_db()

@app.route("/")
def index():
    memories = get_all_memories(limit=5)
    all_memories = get_all_memories()
    today = date.today().isoformat()
    today_count = sum(1 for m in all_memories if m["memory_date"] == today)
    return render_template("index.html", memories=memories,
                           total_count=len(all_memories), today_count=today_count)

@app.route("/add", methods=["GET", "POST"])
def add():
    if request.method == "POST":
        title = request.form.get("title", "").strip()
        content = request.form.get("content", "").strip()
        memory_date = request.form.get("memory_date", "").strip() or date.today().isoformat()
        if not title or not content:
            flash("Please enter both a title and memory details.", "error")
            return redirect(url_for("add"))
        try:
            datetime.strptime(memory_date, "%Y-%m-%d")
        except ValueError:
            flash("Please select a valid date.", "error")
            return redirect(url_for("add"))
        add_memory(title, content, memory_date)
        flash("Your memory has been saved!", "success")
        return redirect(url_for("timeline"))
    return render_template("add.html", today=date.today().isoformat())

@app.route("/timeline")
def timeline():
    memories = get_all_memories()
    return render_template("timeline.html", memories=memories)

@app.route("/search", methods=["GET", "POST"])
def search():
    query = request.values.get("q", "").strip()
    results = search_memories(query) if query else []
    return render_template("search.html", query=query, results=results)

@app.route("/summary")
def summary():
    memories = get_all_memories()
    start = date.today() - timedelta(days=6)
    week_memories = [m for m in memories if start.isoformat() <= m["memory_date"] <= date.today().isoformat()]
    report = make_weekly_summary(week_memories)
    return render_template("summary.html", report=report, memories=week_memories,
                           start_date=start.strftime("%d %b %Y"),
                           end_date=date.today().strftime("%d %b %Y"))

@app.route("/edit/<int:memory_id>", methods=["GET", "POST"])
def edit(memory_id):
    memory = get_memory(memory_id)
    if not memory:
        flash("Memory not found.", "error")
        return redirect(url_for("timeline"))
    if request.method == "POST":
        title = request.form.get("title", "").strip()
        content = request.form.get("content", "").strip()
        memory_date = request.form.get("memory_date", "").strip()
        if not title or not content or not memory_date:
            flash("All fields are required.", "error")
            return redirect(url_for("edit", memory_id=memory_id))
        try:
            datetime.strptime(memory_date, "%Y-%m-%d")
        except ValueError:
            flash("Please select a valid date.", "error")
            return redirect(url_for("edit", memory_id=memory_id))
        update_memory(memory_id, title, content, memory_date)
        flash("Memory updated successfully.", "success")
        return redirect(url_for("timeline"))
    return render_template("edit.html", memory=memory)

@app.route("/delete/<int:memory_id>", methods=["POST"])
def delete(memory_id):
    delete_memory(memory_id)
    flash("Memory deleted.", "success")
    return redirect(url_for("timeline"))

@app.route("/api/search")
def api_search():
    query = request.args.get("q", "").strip()
    return jsonify(search_memories(query) if query else [])

if __name__ == "__main__":
    app.run(debug=True)
