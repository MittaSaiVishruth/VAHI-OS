from backend.services.memory_db import (
    get_user_profile, 
    update_user_profile, 
    get_tasks, 
    add_task, 
    get_schedules, 
    log_telemetry
)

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
