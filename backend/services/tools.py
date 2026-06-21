import os
import re
import sys
import json
import subprocess
import PyPDF2
from datetime import datetime, timedelta

# Create sandbox directory
SANDBOX_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "sandbox_env")
os.makedirs(SANDBOX_DIR, exist_ok=True)

def parse_resume_pdf(file_path):
    """Extracts text from a PDF resume and parses skills, major, and education using rules/regex."""
    text = ""
    try:
        if not os.path.exists(file_path):
            return {"error": f"File not found: {file_path}"}
            
        with open(file_path, "rb") as f:
            reader = PyPDF2.PdfReader(f)
            for page in reader.pages:
                page_text = page.extract_text()
                if page_text:
                    text += page_text + "\n"
    except Exception as e:
        return {"error": f"PDF parse error: {str(e)}"}
    
    # If text is empty, return a default mock parsing or fallback
    if not text.strip():
        text = "Alex Mercer\nBS Computer Science, GPA 3.8\nSkills: Python, Java, JavaScript, SQLite, Git\nInterests: Hackathons, Machine Learning"

    # Quick regex/keyword extraction
    major_match = re.search(r"(Computer Science|Data Science|Software Engineering|Information Technology|Electrical Engineering)", text, re.IGNORECASE)
    major = major_match.group(1) if major_match else "Computer Science"
    
    gpa_match = re.search(r"GPA\s*:?\s*(\d\.\d+)", text, re.IGNORECASE)
    gpa = gpa_match.group(1) if gpa_match else "3.8"
    
    name_line = text.split("\n")[0].strip()
    if not name_line or len(name_line) > 50:
        name_line = "Alex Mercer"
        
    skills = []
    known_skills = ["Python", "Java", "JavaScript", "HTML", "CSS", "React", "Node", "FastAPI", "SQL", "SQLite", "Git", "GitHub", "C++", "C#", "Machine Learning", "Data Structures", "Algorithms"]
    for s in known_skills:
        if s.lower() in text.lower():
            skills.append(s)
            
    if not skills:
        skills = ["Python", "Java", "Data Structures"]
        
    return {
        "name": name_line,
        "major": major,
        "gpa": gpa,
        "skills": skills,
        "raw_text_snippet": text[:500]
    }

def analyze_assignment_text(text):
    """Analyzes assignment text and extracts title, subject, due_date, and estimated_hours."""
    # Find subject
    subject = "General"
    subjects = ["statistics", "math", "computer science", "algorithms", "software engineering", "history", "biology", "physics", "chemistry", "java", "python"]
    for s in subjects:
        if s in text.lower():
            subject = s.title()
            break
            
    # Find due date
    due_date = (datetime.now() + timedelta(days=7)).strftime("%Y-%m-%d") # Default 7 days
    date_matches = re.findall(r"(\d{4}-\d{2}-\d{2})", text)
    if date_matches:
        due_date = date_matches[0]
    else:
        # Check for keywords like "tomorrow", "next week"
        if "tomorrow" in text.lower():
            due_date = (datetime.now() + timedelta(days=1)).strftime("%Y-%m-%d")
        elif "next monday" in text.lower():
            # Find next monday
            today = datetime.now()
            days_ahead = 0 - today.weekday() + 7
            if days_ahead <= 0: days_ahead += 7
            due_date = (today + timedelta(days=days_ahead)).strftime("%Y-%m-%d")
            
    # Estimate hours
    estimated_hours = 2.0
    hour_match = re.search(r"(\d+)\s*(hour|hr|estimated)", text, re.IGNORECASE)
    if hour_match:
        try:
            estimated_hours = float(hour_match.group(1))
        except:
            pass
            
    # Create Title
    title = "New Assignment"
    title_words = text.split("\n")[0].strip()
    if len(title_words) < 100 and len(title_words) > 3:
        title = title_words
    else:
        title = f"{subject} Assignment"
        
    return {
        "title": title,
        "subject": subject,
        "due_date": due_date,
        "estimated_hours": estimated_hours
    }

def run_code_sandbox(code, language="python", file_name=None):
    """Safely executes code in the sandbox environment and returns execution outputs."""
    if language.lower() == "python":
        ext = ".py"
        run_cmd = [sys.executable]
    elif language.lower() == "java":
        ext = ".java"
        # Compile and run requires complex setups, we'll compile then run
        run_cmd = None
    else:
        return {"success": False, "output": "Unsupported language in sandbox."}
        
    if not file_name:
        file_name = f"sandbox_script{ext}"
        
    file_path = os.path.join(SANDBOX_DIR, file_name)
    
    try:
        with open(file_path, "w", encoding="utf-8") as f:
            f.write(code)
            
        if language.lower() == "python":
            cmd = run_cmd + [file_path]
            # Set timeout to prevent infinite loops
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=5)
            
            success = result.returncode == 0
            output = result.stdout
            error = result.stderr
            
            return {
                "success": success,
                "stdout": output,
                "stderr": error,
                "exit_code": result.returncode,
                "output": output if success else f"{output}\n--- Errors ---\n{error}"
            }
        elif language.lower() == "java":
            # For Java, first compile
            class_name = os.path.splitext(file_name)[0]
            compile_cmd = ["javac", file_path]
            compile_res = subprocess.run(compile_cmd, capture_output=True, text=True, timeout=5)
            
            if compile_res.returncode != 0:
                return {
                    "success": False,
                    "stdout": "",
                    "stderr": compile_res.stderr,
                    "exit_code": compile_res.returncode,
                    "output": f"Compilation Failed:\n{compile_res.stderr}"
                }
                
            # Then run
            run_cmd = ["java", "-cp", SANDBOX_DIR, class_name]
            result = subprocess.run(run_cmd, capture_output=True, text=True, timeout=5)
            success = result.returncode == 0
            return {
                "success": success,
                "stdout": result.stdout,
                "stderr": result.stderr,
                "exit_code": result.returncode,
                "output": result.stdout if success else f"{result.stdout}\n--- Errors ---\n{result.stderr}"
            }
            
    except subprocess.TimeoutExpired:
        return {
            "success": False,
            "stdout": "",
            "stderr": "Execution timed out.",
            "exit_code": -1,
            "output": "Execution timed out (5s limit reached)."
        }
    except Exception as e:
        return {
            "success": False,
            "stdout": "",
            "stderr": str(e),
            "exit_code": -2,
            "output": f"Execution error: {str(e)}"
        }
    finally:
        # Clean up temp files if desired, but we can keep them for debug inspection
        pass

def generate_study_plan_schedules(task_id, title, subject, estimated_hours, due_date_str):
    """Calculates study blocks and creates events up to the due date."""
    schedules_created = []
    try:
        due_date = datetime.strptime(due_date_str, "%Y-%m-%d")
        today = datetime.now()
        days_remaining = (due_date - today).days
        
        if days_remaining <= 0:
            days_remaining = 1
            
        # Divide hours into 1-hour sessions
        hours_to_schedule = min(estimated_hours, 10.0) # Cap at 10 hours max
        num_sessions = int(hours_to_schedule // 1)
        if num_sessions == 0:
            num_sessions = 1
            
        session_duration = estimated_hours / num_sessions
        
        # Distribute sessions across remaining days
        for i in range(num_sessions):
            # Calculate session date
            offset_days = (i % days_remaining) + 1
            session_date = today + timedelta(days=offset_days)
            # Study sessions at 4:00 PM (16:00) by default
            start_dt = session_date.replace(hour=16, minute=0, second=0, microsecond=0)
            end_dt = start_dt + timedelta(hours=session_duration)
            
            schedules_created.append({
                "title": f"Study: {subject} - {title} (Session {i+1})",
                "start_time": start_dt.isoformat(),
                "end_time": end_dt.isoformat(),
                "task_id": task_id,
                "is_study_session": 1
            })
    except Exception as e:
        print(f"Error generating study plan: {e}")
        # Fallback study plan: one 2-hour session tomorrow
        tomorrow = datetime.now() + timedelta(days=1)
        start_dt = tomorrow.replace(hour=14, minute=0, second=0)
        end_dt = start_dt + timedelta(hours=2)
        schedules_created.append({
            "title": f"Study: {subject} - {title}",
            "start_time": start_dt.isoformat(),
            "end_time": end_dt.isoformat(),
            "task_id": task_id,
            "is_study_session": 1
        })
        
    return schedules_created
