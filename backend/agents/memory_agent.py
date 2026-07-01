from backend.services.memory_db import (
    get_user_profile, 
    update_user_profile, 
    get_tasks, 
    add_task, 
    get_schedules, 
    log_telemetry
)
from backend.config import get_gemini_model, SIMULATION_MODE
import json

class MemoryAgent:
    def __init__(self, session_id="session_default"):
        self.session_id = session_id
        
    def get_profile(self):
        """Retrieves user profile memory."""
        log_telemetry(self.session_id, "MemoryAgent", "ReadProfile")
        return get_user_profile()
        
    def update_profile(self, key, value):
        """Updates user profile memory details."""
        update_user_profile(key, value)
        log_telemetry(self.session_id, "MemoryAgent", "WriteProfile", input_data={key: value})
        return {"success": True}
        
    def get_context_for_llm(self):
        """Pulls courses, schedules, and skills from memory to feed to agent prompts."""
        profile = self.get_profile()
        tasks = get_tasks(completed=False)
        schedules = get_schedules()
        
        # Format a clean string summarizing student context
        context = f"""### Current Student Profile memory:
- Name: {profile.get('name', 'Alex')}
- Major: {profile.get('major', 'Computer Science')}
- Learning Style: {profile.get('learning_style', 'Unknown')}
- Known Skills: {', '.join(profile.get('skills', []))}
- Active Courses: {', '.join(profile.get('courses', []))}

### Active Tasks:
"""
        for t in tasks[:5]:
            context += f"- [{t['priority']}] {t['title']} (Subject: {t['subject']}, Due: {t['due_date']})\n"
            
        context += "\n### Upcoming Study Sessions:\n"
        for s in schedules[:5]:
            context += f"- {s['title']} (From {s['start_time']} to {s['end_time']})\n"
            
            
        return context

    def extract_and_store_facts(self, user_query, agent_response):
        """Analyzes recent conversation to extract new profile facts."""
        if SIMULATION_MODE:
            # Fallback simple extractor for simulation mode
            if "my name is" in user_query.lower():
                name = user_query.lower().split("my name is")[-1].strip().title()
                self.update_profile("name", name)
            if "i know" in user_query.lower() or "i learned" in user_query.lower():
                # naive skill update
                skills = self.get_profile().get("skills", [])
                if "react" in user_query.lower() and "React" not in skills:
                    skills.append("React")
                    self.update_profile("skills", skills)
            return

        try:
            model = get_gemini_model()
            prompt = f"""
            You are a Memory Agent for VAHI OS. Your job is to extract new, persistent facts about the user from their recent chat message.
            User Message: "{user_query}"
            Agent Response: "{agent_response}"
            
            Extract the user's name, major, skills (comma separated), and courses (comma separated) ONLY if explicitly stated or heavily implied by the user in this message. 
            Format as JSON. If no new facts, return empty JSON {{}}.
            Valid keys: "name", "major", "skills", "courses".
            """
            res = model.generate_content(prompt)
            text = res.text.replace("```json", "").replace("```", "").strip()
            if not text.startswith("{"): return
            
            data = json.loads(text)
            profile = self.get_profile()
            
            if data.get("name"):
                self.update_profile("name", data["name"])
            if data.get("major"):
                self.update_profile("major", data["major"])
                
            if data.get("skills"):
                current_skills = profile.get("skills", [])
                if isinstance(current_skills, str): current_skills = json.loads(current_skills)
                new_skills = [s.strip() for s in data["skills"].split(",") if s.strip()]
                combined = list(set(current_skills + new_skills))
                self.update_profile("skills", combined)
                
            if data.get("courses"):
                current_courses = profile.get("courses", [])
                if isinstance(current_courses, str): current_courses = json.loads(current_courses)
                new_courses = [c.strip() for c in data["courses"].split(",") if c.strip()]
                combined = list(set(current_courses + new_courses))
                self.update_profile("courses", combined)
                
        except Exception as e:
            print("[MemoryAgent] Fact extraction failed:", e)
