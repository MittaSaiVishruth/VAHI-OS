import sqlite3
import json
import os
from datetime import datetime
from backend.config import DATABASE_PATH
from backend.services.event_bus import emit_event

def get_db_connection():
    conn = sqlite3.connect(DATABASE_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    """Initializes the database schema if tables do not exist."""
    conn = get_db_connection()
    cursor = conn.cursor()
    
    # 1. User Profile Table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS user_profile (
        key TEXT PRIMARY KEY,
        value TEXT
    )
    """)
    
    # 2. Tasks Table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS tasks (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        title TEXT NOT NULL,
        subject TEXT,
        due_date TEXT,
        completed INTEGER DEFAULT 0,
        priority TEXT DEFAULT 'P2',
        estimated_hours REAL DEFAULT 1.0
    )
    """)
    
    # 3. Schedule Sessions Table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS schedules (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        task_id INTEGER,
        title TEXT NOT NULL,
        start_time TEXT NOT NULL,
        end_time TEXT NOT NULL,
        is_study_session INTEGER DEFAULT 1,
        FOREIGN KEY(task_id) REFERENCES tasks(id) ON DELETE SET NULL
    )
    """)
    
    # 4. Telemetry Logs Table (Agent Observatory)
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS telemetry_logs (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        timestamp TEXT NOT NULL,
        session_id TEXT NOT NULL,
        agent_name TEXT NOT NULL,
        action TEXT NOT NULL,
        input_data TEXT,
        output_data TEXT,
        tokens_used INTEGER DEFAULT 0,
        latency_ms INTEGER DEFAULT 0,
        error_message TEXT
    )
    """)
    
    # 5. Evaluation Logs Table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS evaluation_logs (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        telemetry_log_id INTEGER,
        accuracy REAL,
        hallucination_rate REAL,
        tool_success_rate REAL,
        notes TEXT,
        FOREIGN KEY(telemetry_log_id) REFERENCES telemetry_logs(id) ON DELETE CASCADE
    )
    """)
    
    # Seed default user profile if empty
    cursor.execute("SELECT COUNT(*) FROM user_profile")
    if cursor.fetchone()[0] == 0:
        default_profile = {
            "name": "Alex",
            "age": 20,
            "major": "Computer Science",
            "skills": json.dumps(["Python", "Java", "Data Structures"]),
            "courses": json.dumps(["Algorithms & Data Structures", "Introduction to Statistics", "Software Engineering"]),
            "interests": json.dumps(["Hackathons", "Machine Learning", "App Development"]),
            "learning_style": "Visual, coding-heavy"
        }
        for k, v in default_profile.items():
            cursor.execute("INSERT OR REPLACE INTO user_profile (key, value) VALUES (?, ?)", (k, str(v)))
            
    conn.commit()
    conn.close()
    print("[Database] Schema initialized successfully.")

    # 6. Artifacts Table
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS artifacts (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        artifact_id TEXT UNIQUE,
        title TEXT,
        type TEXT,
        generated_by_agent TEXT,
        timestamp TEXT,
        evaluation_score REAL,
        tools_used TEXT,
        provenance TEXT,
        file_path TEXT,
        metadata TEXT
    )
    """)
    conn.commit()
    conn.close()

    # 7. Chat Messages Table
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS chat_messages (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        session_id TEXT DEFAULT 'default',
        sender TEXT NOT NULL,
        text TEXT NOT NULL,
        intent TEXT,
        eval_metrics TEXT,
        timestamp TEXT NOT NULL
    )
    """)
    # Graceful migration for existing db
    try:
        cursor.execute("ALTER TABLE chat_messages ADD COLUMN session_id TEXT DEFAULT 'default'")
    except sqlite3.OperationalError:
        pass
    conn.commit()
    conn.close()

# Helper Functions for User Profile
def get_user_profile():
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT key, value FROM user_profile")
    rows = cursor.fetchall()
    conn.close()
    
    profile = {}
    for row in rows:
        val = row['value']
        # Try loading json arrays
        if val.startswith('[') or val.startswith('{'):
            try:
                profile[row['key']] = json.loads(val)
                continue
            except:
                pass
        profile[row['key']] = val
    return profile

def update_user_profile(key, value):
    conn = get_db_connection()
    cursor = conn.cursor()
    if isinstance(value, (list, dict)):
        value = json.dumps(value)
    cursor.execute("INSERT OR REPLACE INTO user_profile (key, value) VALUES (?, ?)", (key, str(value)))
    conn.commit()
    conn.close()

# Helper Functions for Tasks
def add_task(title, subject=None, due_date=None, priority='P2', estimated_hours=1.0):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO tasks (title, subject, due_date, priority, estimated_hours) VALUES (?, ?, ?, ?, ?)",
        (title, subject, due_date, priority, estimated_hours)
    )
    task_id = cursor.lastrowid
    conn.commit()
    conn.close()
    return task_id

def get_tasks(completed=None):
    conn = get_db_connection()
    cursor = conn.cursor()
    if completed is not None:
        cursor.execute("SELECT * FROM tasks WHERE completed = ?", (1 if completed else 0,))
    else:
        cursor.execute("SELECT * FROM tasks")
    rows = [dict(row) for row in cursor.fetchall()]
    conn.close()
    return rows

def update_task_completion(task_id, completed=True):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("UPDATE tasks SET completed = ? WHERE id = ?", (1 if completed else 0, task_id))
    conn.commit()
    conn.close()

# Helper Functions for Schedule
def add_schedule(title, start_time, end_time, task_id=None, is_study_session=1):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO schedules (task_id, title, start_time, end_time, is_study_session) VALUES (?, ?, ?, ?, ?)",
        (task_id, title, start_time, end_time, is_study_session)
    )
    sched_id = cursor.lastrowid
    conn.commit()
    conn.close()
    return sched_id

def get_schedules():
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM schedules ORDER BY start_time ASC")
    rows = [dict(row) for row in cursor.fetchall()]
    conn.close()
    return rows

# Helper Functions for Telemetry & Observability
def log_telemetry(session_id, agent_name, action, input_data=None, output_data=None, tokens_used=0, latency_ms=0, error_message=None):
    session_id = session_id or "system_default"
    conn = get_db_connection()
    cursor = conn.cursor()
    timestamp = datetime.now().isoformat()
    cursor.execute(
        """
        INSERT INTO telemetry_logs (timestamp, session_id, agent_name, action, input_data, output_data, tokens_used, latency_ms, error_message)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
        (
            timestamp, 
            session_id, 
            agent_name, 
            action, 
            json.dumps(input_data) if input_data else None,
            json.dumps(output_data) if output_data else None,
            tokens_used,
            latency_ms,
            error_message
        )
    )
    log_id = cursor.lastrowid
    conn.commit()
    conn.close()
    
    # Emit a structured event for live frontend updates
    try:
        emit_event(
            event_type="telemetry",
            agent=agent_name,
            action=action,
            session_id=session_id,
            details={
                "telemetry_id": log_id,
                "input_data": input_data,
                "output_data": output_data,
                "tokens_used": tokens_used,
                "latency_ms": latency_ms,
                "error_message": error_message,
            }
        )
    except Exception:
        pass
    return log_id

def get_telemetry(limit=100):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM telemetry_logs ORDER BY id DESC LIMIT ?", (limit,))
    rows = []
    for r in cursor.fetchall():
        row_dict = dict(r)
        # Parse json fields
        try:
            if row_dict['input_data']:
                row_dict['input_data'] = json.loads(row_dict['input_data'])
        except:
            pass
        try:
            if row_dict['output_data']:
                row_dict['output_data'] = json.loads(row_dict['output_data'])
        except:
            pass
        rows.append(row_dict)
    conn.close()
    return rows

def log_evaluation(telemetry_log_id, accuracy, hallucination_rate, tool_success_rate, notes=None):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute(
        """
        INSERT INTO evaluation_logs (telemetry_log_id, accuracy, hallucination_rate, tool_success_rate, notes)
        VALUES (?, ?, ?, ?, ?)
        """,
        (telemetry_log_id, accuracy, hallucination_rate, tool_success_rate, notes)
    )
    eval_id = cursor.lastrowid
    conn.commit()
    conn.close()
    return eval_id

def get_evaluation_logs(limit=50):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute(
        """
        SELECT el.*, tl.agent_name, tl.action, tl.timestamp 
        FROM evaluation_logs el 
        JOIN telemetry_logs tl ON el.telemetry_log_id = tl.id 
        ORDER BY el.id DESC LIMIT ?
        """,
        (limit,)
    )
    rows = [dict(row) for row in cursor.fetchall()]
    conn.close()
    return rows


def get_evaluation_dashboard_stats(limit=50):
    """Returns evaluation metrics with aggregated statistics for dashboard display."""
    conn = get_db_connection()
    cursor = conn.cursor()
    
    # Get recent evaluation records
    cursor.execute(
        """
        SELECT el.*, tl.agent_name, tl.action, tl.timestamp 
        FROM evaluation_logs el 
        JOIN telemetry_logs tl ON el.telemetry_log_id = tl.id 
        ORDER BY el.id DESC LIMIT ?
        """,
        (limit,)
    )
    rows = [dict(row) for row in cursor.fetchall()]
    
    # Calculate aggregated statistics
    if rows:
        avg_accuracy = sum(r.get('accuracy', 0) for r in rows) / len(rows)
        avg_hallucination = sum(r.get('hallucination_rate', 0) for r in rows) / len(rows)
        avg_tool_success = sum(r.get('tool_success_rate', 1.0) for r in rows) / len(rows)
    else:
        avg_accuracy = avg_hallucination = 0.0
        avg_tool_success = 1.0
    
    conn.close()
    
    return {
        "records": rows,
        "stats": {
            "avg_accuracy": round(avg_accuracy, 3),
            "avg_hallucination_rate": round(avg_hallucination, 3),
            "avg_tool_success_rate": round(avg_tool_success, 3),
            "total_evaluations": len(rows),
            "overall_score": round(avg_accuracy * (1 - avg_hallucination) * avg_tool_success, 3)
        }
    }


# Artifacts helpers
def add_artifact(artifact_id, title, a_type, generated_by_agent, timestamp, evaluation_score=None, tools_used=None, provenance=None, file_bytes=None, filename=None, metadata=None):
    """
    Add artifact to database and optionally save file to secure storage.
    Uses file_safety module to ensure path safety and storage isolation.
    """
    from backend.services.file_safety import safe_write_file, sanitize_filename
    
    file_path = None
    file_stored = False
    
    if file_bytes and filename:
        try:
            # Map artifact type to storage directory safely and normalize case
            type_map = {
                "Study": "study",
                "Assignments": "assignments",
                "Code": "code",
                "Reports": "reports",
                "Career": "career",
            }
            storage_type = type_map.get(a_type) or type_map.get(a_type.title()) or a_type.lower()
            if storage_type not in ["study", "assignments", "code", "reports", "career"]:
                storage_type = "reports"

            # Save file securely
            safe_path, _ = safe_write_file(storage_type, filename, file_bytes)
            file_path = safe_path
            file_stored = True
        except Exception as e:
            print(f"[Artifacts] Failed to store file: {e}")
            file_stored = False

    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO artifacts (artifact_id, title, type, generated_by_agent, timestamp, evaluation_score, tools_used, provenance, file_path, metadata) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
        (
            artifact_id,
            title,
            a_type,
            generated_by_agent,
            timestamp,
            evaluation_score,
            json.dumps(tools_used) if tools_used else None,
            json.dumps(provenance) if provenance else None,
            file_path,
            json.dumps(metadata) if metadata else None,
        ),
    )
    aid = cursor.lastrowid
    conn.commit()
    conn.close()

    # Emit event for frontend
    try:
        emit_event(
            event_type="artifact_created",
            agent=generated_by_agent,
            action="CreateArtifact",
            session_id=artifact_id,
            details={
                "artifact_id": artifact_id,
                "title": title,
                "type": a_type,
                "file_stored": file_stored
            }
        )
    except Exception:
        pass

    return aid


def get_artifact_file_content(artifact_id: str) -> bytes:
    """
    Retrieve file content for an artifact from secure storage.
    
    Args:
        artifact_id: The artifact ID
        
    Returns:
        File content as bytes, or None if no file
        
    Raises:
        FileNotFoundError: If file doesn't exist
    """
    artifact = get_artifact(artifact_id)
    if not artifact or not artifact.get('file_path'):
        raise FileNotFoundError(f"No file stored for artifact {artifact_id}")
    
    file_path = artifact['file_path']
    if not os.path.exists(file_path):
        raise FileNotFoundError(f"Artifact file not found: {file_path}")
    
    with open(file_path, 'rb') as f:
        return f.read()


def list_artifacts(limit=100, a_type=None):
    conn = get_db_connection()
    cursor = conn.cursor()
    if a_type and a_type.lower() != 'all':
        # Normalize artifact type for case-insensitive filtering
        cursor.execute("SELECT * FROM artifacts WHERE LOWER(type) = LOWER(?) ORDER BY id DESC LIMIT ?", (a_type, limit))
    else:
        cursor.execute("SELECT * FROM artifacts ORDER BY id DESC LIMIT ?", (limit,))
    rows = [dict(r) for r in cursor.fetchall()]
    conn.close()
    # parse json fields
    for r in rows:
        try:
            if r.get('tools_used'):
                r['tools_used'] = json.loads(r['tools_used'])
        except:
            pass
        try:
            if r.get('provenance'):
                r['provenance'] = json.loads(r['provenance'])
        except:
            pass
        try:
            if r.get('metadata'):
                r['metadata'] = json.loads(r['metadata'])
        except:
            pass
    return rows


def get_artifact(artifact_id):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM artifacts WHERE artifact_id = ?", (artifact_id,))
    row = cursor.fetchone()
    conn.close()
    if not row:
        return None
    r = dict(row)
    try:
        if r.get('tools_used'):
            r['tools_used'] = json.loads(r['tools_used'])
    except:
        pass
    try:
        if r.get('provenance'):
            r['provenance'] = json.loads(r['provenance'])
    except:
        pass
    try:
        if r.get('metadata'):
            r['metadata'] = json.loads(r['metadata'])
    except:
        pass
    return r


def delete_artifact(artifact_id):
    """
    Delete artifact from database and remove file from secure storage.
    
    Args:
        artifact_id: The artifact ID to delete
        
    Returns:
        True if deleted, False if not found
    """
    art = get_artifact(artifact_id)
    if not art:
        return False
    
    # Remove file from secure storage if it exists
    try:
        if art.get('file_path') and os.path.exists(art['file_path']):
            os.remove(art['file_path'])
    except Exception as e:
        print(f"[Artifacts] Error deleting file: {e}")
    
    # Remove from database
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM artifacts WHERE artifact_id = ?", (artifact_id,))
    conn.commit()
    conn.close()
    return True

# Chat History Helpers
def add_chat_message(sender, text, intent=None, eval_metrics=None, session_id="default"):
    conn = get_db_connection()
    cursor = conn.cursor()
    timestamp = datetime.now().isoformat()
    cursor.execute(
        "INSERT INTO chat_messages (session_id, sender, text, intent, eval_metrics, timestamp) VALUES (?, ?, ?, ?, ?, ?)",
        (session_id, sender, text, intent, json.dumps(eval_metrics) if eval_metrics else None, timestamp)
    )
    msg_id = cursor.lastrowid
    conn.commit()
    conn.close()
    return msg_id

def get_chat_history(session_id="default", limit=50):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM (SELECT * FROM chat_messages WHERE session_id = ? ORDER BY id DESC LIMIT ?) ORDER BY id ASC", (session_id, limit))
    rows = [dict(r) for r in cursor.fetchall()]
    conn.close()
    for r in rows:
        try:
            if r.get('eval_metrics'):
                r['eval_metrics'] = json.loads(r['eval_metrics'])
        except:
            pass
        try:
            dt = datetime.fromisoformat(r['timestamp'])
            # Match the UI timestamp format (e.g., 2:30:15 PM)
            r['timestamp'] = dt.strftime('%I:%M:%S %p').lstrip('0')
        except:
            pass
    return rows

def get_chat_sessions():
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT DISTINCT session_id FROM chat_messages ORDER BY id DESC")
    rows = [dict(r) for r in cursor.fetchall()]
    conn.close()
    return rows

def delete_chat_session(session_id):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM chat_messages WHERE session_id = ?", (session_id,))
    conn.commit()
    conn.close()
    return True

# Digital Twin Helpers
def get_study_streak():
    """Count consecutive recent days with at least one chat message."""
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT DISTINCT DATE(timestamp) as day FROM chat_messages ORDER BY day DESC LIMIT 30")
    rows = [r['day'] for r in cursor.fetchall()]
    conn.close()
    if not rows:
        return 0
    streak = 0
    from datetime import date, timedelta
    today = date.today()
    for i, day_str in enumerate(rows):
        try:
            d = date.fromisoformat(day_str)
        except (ValueError, TypeError):
            break
        expected = today - timedelta(days=i)
        if d == expected:
            streak += 1
        else:
            break
    return streak

def get_last_unfinished_session():
    """Return the most recent session_id and its last message to suggest continuation."""
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT session_id, text, timestamp FROM chat_messages
        WHERE sender = 'user'
        ORDER BY id DESC LIMIT 1
    """)
    row = cursor.fetchone()
    conn.close()
    if row:
        return {
            "session_id": row["session_id"],
            "last_message": row["text"],
            "timestamp": row["timestamp"]
        }
    return None

def get_upcoming_deadlines(limit=5):
    """Return tasks with upcoming due dates."""
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT * FROM tasks
        WHERE completed = 0 AND due_date IS NOT NULL AND due_date >= DATE('now')
        ORDER BY due_date ASC LIMIT ?
    """, (limit,))
    rows = [dict(r) for r in cursor.fetchall()]
    conn.close()
    return rows

def get_weak_topics():
    """Return weak topics for the user. (Mocked for demonstration)."""
    profile = get_user_profile()
    if profile and profile.get("major") == "Computer Science":
        return ["Dynamic Programming", "Calculus II", "Operating Systems Concurrency"]
    return ["Time Management", "Advanced Mathematics"]


# Initialize DB when imported or run
if __name__ == "__main__":
    init_db()
else:
    # Ensure db path dir exists
    db_dir = os.path.dirname(DATABASE_PATH)
    if db_dir and not os.path.exists(db_dir):
        os.makedirs(db_dir, exist_ok=True)
    init_db()
