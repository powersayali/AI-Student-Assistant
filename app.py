
from flask import Flask, render_template, request, jsonify, redirect
from dotenv import load_dotenv
from google import genai
import sqlite3
import os
import time

# ---------------- CONFIGURATION ----------------

load_dotenv()

app = Flask(__name__)

DATABASE = "notes.db"
MODEL_NAME = "gemini-3.5-flash-lite"

api_key = os.getenv("GEMINI_API_KEY")

client = genai.Client(api_key=api_key) if api_key else None


# ---------------- DATABASE INITIALIZATION ----------------

def init_db():

    conn = sqlite3.connect(DATABASE)
    cursor = conn.cursor()

    # Study notes table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS notes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            subject TEXT NOT NULL,
            topic TEXT NOT NULL,
            content TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    # Study planner tasks table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS study_tasks (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            subject TEXT NOT NULL,
            task TEXT NOT NULL,
            study_date DATE NOT NULL,
            completed INTEGER DEFAULT 0,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    conn.commit()
    conn.close()


# Initialize database
init_db()


# ---------------- HOME PAGE ----------------

@app.route("/")
def home():

    return render_template("index.html")


# ---------------- AI CHATBOT ----------------

@app.route("/chat", methods=["POST"])
def chat():

    data = request.get_json(silent=True) or {}

    message = data.get("message", "").strip()
    style = data.get("style", "simple")

    if not message:
        return jsonify({
            "reply": "Please type a question."
        }), 400

    if client is None:
        return jsonify({
            "reply": "Gemini API key is missing. Please check your .env file."
        }), 500

    instructions = {

        "simple": (
            "Explain the topic in beginner-friendly language. "
            "Use a clear heading, short paragraphs, bullet points, "
            "and a simple real-life example. Highlight important terms."
        ),

        "detailed": (
            "Give a well-structured explanation. Use Markdown headings, "
            "subheadings, numbered steps, bullet points, examples, "
            "advantages, disadvantages, and a short summary where relevant. "
            "Explain concepts thoroughly without unnecessary repetition."
        ),

        "exam": (
            "Prepare a high-quality exam-ready answer suitable for 10 marks. "
            "Use Definition, Introduction, Main Explanation, Important Points, "
            "Examples, Advantages and Disadvantages, and Conclusion where relevant. "
            "Use easy-to-memorize language and sufficient detail."
        )
    }

    style_instruction = instructions.get(
        style, instructions["simple"]
    )

    prompt = f"""
You are an AI Student Study Coach.

Help college students understand subjects,
prepare for examinations, and improve technical knowledge.

{style_instruction}

Formatting instructions:
- Use Markdown headings.
- Use bullet points.
- Use numbered lists for steps.
- Highlight important terms using bold text.
- Include code examples when required.
- Keep answers organized and easy to understand.

Student's question:
{message}
"""

    for attempt in range(3):

        try:

            response = client.models.generate_content(
                model=MODEL_NAME,
                contents=prompt
            )

            answer = response.text or "Sorry, I could not generate an answer."

            return jsonify({
                "reply": answer
            })

        except Exception as error:

            print("Gemini error:", repr(error))

            if attempt < 2:
                time.sleep(2)

    return jsonify({
        "reply": "Gemini is temporarily busy. Please try again later."
    }), 503


# ---------------- SAVE STUDY NOTE ----------------

@app.route("/save-note", methods=["POST"])
def save_note():

    data = request.get_json(silent=True) or {}

    subject = data.get("subject", "").strip()
    topic = data.get("topic", "").strip()
    content = data.get("content", "").strip()

    if not subject or not topic or not content:

        return jsonify({
            "message": "Please enter subject, topic, and content."
        }), 400

    conn = sqlite3.connect(DATABASE)
    cursor = conn.cursor()

    cursor.execute(
        """
        INSERT INTO notes (subject, topic, content)
        VALUES (?, ?, ?)
        """,
        (subject, topic, content)
    )

    conn.commit()
    conn.close()

    return jsonify({
        "message": "Your study note was saved successfully!"
    })


# ---------------- VIEW STUDY NOTES ----------------

@app.route("/notes")
def view_notes():

    conn = sqlite3.connect(DATABASE)
    cursor = conn.cursor()

    cursor.execute("""
        SELECT id, subject, topic, content, created_at
        FROM notes
        ORDER BY created_at DESC
    """)

    notes = cursor.fetchall()

    conn.close()

    return render_template(
        "notes.html",
        notes=notes
    )


# ---------------- PROGRESS TRACKER ----------------

@app.route("/progress")
def progress():

    conn = sqlite3.connect(DATABASE)
    cursor = conn.cursor()

    # Total notes
    cursor.execute("SELECT COUNT(*) FROM notes")
    total_notes = cursor.fetchone()[0]

    # Subject-wise progress
    cursor.execute("""
        SELECT subject, COUNT(*)
        FROM notes
        GROUP BY subject
        ORDER BY subject
    """)

    subject_progress = cursor.fetchall()

    # Recent notes
    cursor.execute("""
        SELECT subject, topic, created_at
        FROM notes
        ORDER BY created_at DESC
        LIMIT 5
    """)

    recent_notes = cursor.fetchall()

    conn.close()

    return render_template(
        "progress.html",
        total_notes=total_notes,
        subject_progress=subject_progress,
        recent_notes=recent_notes
    )

# ---------------- SMART STUDY PLANNER ----------------

@app.route("/planner")
def planner():

    conn = sqlite3.connect(DATABASE)
    cursor = conn.cursor()

    cursor.execute("""
        SELECT id, subject, task, study_date, completed
        FROM study_tasks
        ORDER BY study_date ASC, id DESC
    """)

    tasks = cursor.fetchall()
    conn.close()

    return render_template("planner.html", tasks=tasks)


# ---------------- ADD STUDY TASK ----------------

@app.route("/add-task", methods=["POST"])
def add_task():

    subject = request.form.get("subject", "").strip()
    task = request.form.get("task", "").strip()
    study_date = request.form.get("study_date", "").strip()

    if not subject or not task or not study_date:
        return "Please fill in all fields.", 400

    conn = sqlite3.connect(DATABASE)
    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO study_tasks (subject, task, study_date)
        VALUES (?, ?, ?)
    """, (subject, task, study_date))

    conn.commit()
    conn.close()

    return redirect("/planner")


# ---------------- COMPLETE STUDY TASK ----------------

@app.route("/complete-task/<int:task_id>", methods=["POST"])
def complete_task(task_id):

    conn = sqlite3.connect(DATABASE)
    cursor = conn.cursor()

    cursor.execute("""
        UPDATE study_tasks
        SET completed = 1
        WHERE id = ?
    """, (task_id,))

    conn.commit()
    conn.close()

    return redirect("/planner")


# ---------------- DELETE STUDY TASK ----------------

@app.route("/delete-task/<int:task_id>", methods=["POST"])
def delete_task(task_id):

    conn = sqlite3.connect(DATABASE)
    cursor = conn.cursor()

    cursor.execute("""
        DELETE FROM study_tasks
        WHERE id = ?
    """, (task_id,))

    conn.commit()
    conn.close()

    return redirect("/planner")



# ---------------- RUN APPLICATION ----------------

if __name__ == "__main__":

    app.run(debug=True)

