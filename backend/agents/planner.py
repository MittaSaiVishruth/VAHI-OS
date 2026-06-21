import json
from datetime import datetime, timedelta
from backend.config import get_gemini_model, SIMULATION_MODE
from backend.services.memory_db import log_telemetry, add_task
from backend.services.tools import analyze_assignment_text, generate_study_plan_schedules
from backend.agents.mcp_agents import CalendarAgent

class PlannerAgent:
    def __init__(self, session_id="session_default"):
        self.session_id = session_id
        self.calendar_agent = CalendarAgent(session_id)
        
    def generate_plan(self, query, user_profile=None):
        """Generates a study plan, saves tasks/schedules to database, and returns text roadmap."""
        start_time = datetime.now()
        
        # Determine parameters
        if SIMULATION_MODE:
            analysis = analyze_assignment_text(query)
            title = analysis["title"]
            subject = analysis["subject"]
            due_date = analysis["due_date"]
            est_hours = analysis["estimated_hours"]
            
            # Simple curriculum roadmap
            roadmap = f"""### Study Plan: {subject} - {title}
            
**Goal**: Complete midterm review by {due_date}.
**Estimated Study Time**: {est_hours} Hours.

#### Topic Decomposition:
1. **Fundamentals Review** (1.0 hr): Cover basic formulas, notation, and lecture slides.
2. **Practice Problems** (1.5 hrs): Solve textbook problem set and past exams.
3. **Weak Areas Mock Test** (0.5 hr): Run timed mock quiz on key concepts.
"""
        else:
            # Live Mode with Gemini
            model = get_gemini_model()
            profile_context = f"User profile: {json.dumps(user_profile)}" if user_profile else "User: Alex, 20, CS student."
            
            prompt = f"""
            You are a Student Planner Agent for VAHI OS.
            {profile_context}
            
            User request: "{query}"
            
            Decompose this request into a structured study schedule.
            Output your plan in markdown.
            At the end of your response, output a single JSON block inside ```json and ``` containing the task details:
            {{
                "title": "Study Roadmap Title",
                "subject": "Syllabus Subject (e.g. Computer Science, Statistics, Mathematics)",
                "due_date": "YYYY-MM-DD (estimated target completion date)",
                "estimated_hours": 3.5
            }}
            """
            try:
                res = model.generate_content(prompt)
                full_text = res.text
                
                # Split markdown roadmap and JSON configs
                if "```json" in full_text:
                    parts = full_text.split("```json")
                    roadmap = parts[0].strip()
                    json_str = parts[1].split("```")[0].strip()
                    analysis = json.loads(json_str)
                else:
                    roadmap = full_text
                    analysis = analyze_assignment_text(query)
                    
                title = analysis.get("title", "Study Session")
                subject = analysis.get("subject", "General Study")
                due_date = analysis.get("due_date", (datetime.now() + timedelta(days=7)).strftime("%Y-%m-%d"))
                est_hours = float(analysis.get("estimated_hours", 2.0))
                
            except Exception as e:
                print(f"[Planner] Gemini call failed: {e}. Falling back to simulation.")
                # Fallback to rules
                analysis = analyze_assignment_text(query)
                title = analysis["title"]
                subject = analysis["subject"]
                due_date = analysis["due_date"]
                est_hours = analysis["estimated_hours"]
                roadmap = f"Study Plan generated for {subject} with fallback parameters due to API error."
                
        # Persist tasks & calendar blocks to database
        task_id = add_task(
            title=title,
            subject=subject,
            due_date=due_date,
            priority="P1",
            estimated_hours=est_hours
        )
        
        # Generate individual study slots
        sessions = generate_study_plan_schedules(task_id, title, subject, est_hours, due_date)
        for s in sessions:
            self.calendar_agent.add_event(
                title=s["title"],
                start_time=s["start_time"],
                end_time=s["end_time"],
                task_id=task_id
            )
            
        latency = int((datetime.now() - start_time).total_seconds() * 1000)
        log_telemetry(
            session_id=self.session_id,
            agent_name="PlannerAgent",
            action="GenerateStudyPlan",
            input_data={"query": query},
            output_data={"task_id": task_id, "sessions_scheduled": len(sessions)},
            latency_ms=latency,
            tokens_used=450 if SIMULATION_MODE else 1200 # Simulated or rough estimate
        )
        
        return {
            "roadmap": roadmap,
            "task_id": task_id,
            "sessions_count": len(sessions),
            "due_date": due_date
        }
