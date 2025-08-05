import sqlite3
import random
from datetime import datetime, timedelta

DB_NAME = "mindmate.db"

### ---------- INIT DB ---------- ###
def init_db():
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()

    # Create reflections table
    c.execute('''
        CREATE TABLE IF NOT EXISTS reflections (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user TEXT NOT NULL,
            question TEXT NOT NULL,
            answer TEXT NOT NULL,
            timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
        )
    ''')

    # Create mood tracking table
    c.execute('''
        CREATE TABLE IF NOT EXISTS mood_log (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user TEXT NOT NULL,
            mood_label TEXT NOT NULL,
            mood_score REAL NOT NULL,
            entry TEXT NOT NULL,
            timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
        )
    ''')

    conn.commit()
    conn.close()


### ---------- REFLECTION STORAGE ---------- ###
def store_reflection(user, question, answer):
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    c.execute(
        'INSERT INTO reflections (user, question, answer) VALUES (?, ?, ?)',
        (user, question, answer)
    )
    conn.commit()
    conn.close()

def get_previous_questions(user):
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    c.execute('SELECT question, answer FROM reflections WHERE user = ?', (user,))
    rows = c.fetchall()
    conn.close()
    return rows

def get_recent_reflections(user, days=7):
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    time_cutoff = datetime.now() - timedelta(days=days)
    c.execute('''
        SELECT question, answer FROM reflections 
        WHERE user = ? AND timestamp >= ?
        ORDER BY timestamp DESC
    ''', (user, time_cutoff))
    reflections = c.fetchall()
    conn.close()
    return reflections


### ---------- MOOD TRACKING ---------- ###
def log_mood(user, label, score, entry):
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    c.execute(
        'INSERT INTO mood_log (user, mood_label, mood_score, entry) VALUES (?, ?, ?, ?)',
        (user, label, score, entry)
    )
    conn.commit()
    conn.close()

def get_mood_trend(user):
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    c.execute('''
        SELECT mood_label, mood_score, timestamp FROM mood_log
        WHERE user = ?
        ORDER BY timestamp ASC
    ''', (user,))
    trend = c.fetchall()
    conn.close()
    return trend


### ---------- REFLECTION PROMPT LOGIC ---------- ###
def get_reflection_prompt(user, asked_questions=set()):
    past_answers = [ans for _, ans in get_previous_questions(user)]
    
    base_prompts = [
        "What's one thing you're grateful for today?",
        "What made you smile today?",
        "What challenge did you overcome this week?",
        "What’s something you learned recently?",
        "How did you take care of yourself today?",
        "What do you want to improve tomorrow?",
        "Who or what made you feel supported today?",
        "Describe a moment of peace from your day."
    ]

    # Smart prompt suggestions
    smart_followups = []
    for ans in past_answers:
        ans_lower = ans.lower()
        if "family" in ans_lower:
            smart_followups.append("How did your family support you this week?")
        if "stress" in ans_lower:
            smart_followups.append("What helped you manage stress today?")
        if "goal" in ans_lower:
            smart_followups.append("How did you work toward your goal today?")

    # Avoid repeats
    available = [q for q in base_prompts if q not in asked_questions]
    all_prompts = smart_followups + available

    return random.choice(all_prompts or base_prompts), None
