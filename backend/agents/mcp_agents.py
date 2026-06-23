import json
import urllib.parse
from backend.services.memory_db import log_telemetry, add_schedule, add_task
from backend.services.event_bus import emit_event

class GmailAgent:
    def __init__(self, session_id="session_default"):
        self.session_id = session_id
        
    def check_emails_for_assignments(self):
        """Simulates checking student emails for new assignment notifications."""
        # Log MCP call
        log_telemetry(
            session_id=self.session_id,
            agent_name="GmailAgent",
            action="CheckEmails",
            input_data={"folder": "INBOX", "query": "assignment OR homework OR exam"},
            output_data={"emails_scanned": 12, "new_assignments_found": 1}
        )
        emit_event("mcp_call", "GmailAgent", "CheckEmails", self.session_id, {
            "service": "gmail",
            "action": "list_emails",
            "emails_scanned": 12
        })
        
        # Simulated email content
        mock_email = {
            "from": "prof.smith@university.edu",
            "subject": "STATS 201 - Midterm Assignment Published",
            "date": "2026-06-21",
            "body": "Hi Class, the statistics assignment on Probability Distributions is now available. It is due next Monday 2026-06-28. Estimated completion time is 3 hours. Good luck!"
        }
        return [mock_email]

class CalendarAgent:
    def __init__(self, session_id="session_default"):
        self.session_id = session_id
        
    def add_event(self, title, start_time, end_time, task_id=None):
        """Adds a study session or assignment deadline to the calendar database."""
        sched_id = add_schedule(title, start_time, end_time, task_id, is_study_session=1)
        
        log_telemetry(
            session_id=self.session_id,
            agent_name="CalendarAgent",
            action="AddEvent",
            input_data={"title": title, "start": start_time, "end": end_time, "task_id": task_id},
            output_data={"schedule_id": sched_id, "success": True}
        )
        emit_event("mcp_call", "CalendarAgent", "AddEvent", self.session_id, {
            "service": "calendar",
            "action": "add_event",
            "schedule_id": sched_id
        })
        return {"success": True, "schedule_id": sched_id}

class GitHubAgent:
    def __init__(self, session_id="session_default"):
        self.session_id = session_id
        
    def commit_code_to_repo(self, repo_name, file_name, code, commit_message="Update code"):
        """Simulates committing generated code to user's GitHub repository."""
        # Log GitHub commit
        log_telemetry(
            session_id=self.session_id,
            agent_name="GitHubAgent",
            action="CommitCode",
            input_data={"repo": repo_name, "file": file_name, "commit_msg": commit_message},
            output_data={"commit_sha": "a7b3c9df108e42f6ab321d5a7e6b8c", "status": "success"}
        )
        emit_event("mcp_call", "GitHubAgent", "CommitCode", self.session_id, {
            "service": "github",
            "action": "commit_code",
            "repo": repo_name,
            "file": file_name
        })
        return {
            "success": True,
            "commit_sha": "a7b3c9df108e42f6ab321d5a7e6b8c",
            "repo_url": f"https://github.com/student-dev/{repo_name}",
            "message": f"Successfully pushed {file_name} to GitHub repo {repo_name}."
        }

class SearchAgent:
    def __init__(self, session_id="session_default"):
        self.session_id = session_id
        
    def search_web(self, query):
        """Simulates web search or crawls for research references, hackathons, or syllabus details."""
        clean_query = query.lower()
        results = []
        
        # Knowledge catalog based on query keywords
        if "stats" in clean_query or "probability" in clean_query:
            results = [
                {
                    "title": "Introduction to Probability Distributions",
                    "url": "https://wikipedia.org/wiki/Probability_distribution",
                    "snippet": "A probability distribution is the mathematical function that gives the probabilities of occurrence of different possible outcomes for an experiment."
                },
                {
                    "title": "Central Limit Theorem - Yale Course Notes",
                    "url": "https://yale.edu/courses/stats/clt",
                    "snippet": "The central limit theorem establishes that, in many situations, for independent and identically distributed random variables, the sampling distribution of the mean is approximately normal."
                }
            ]
        elif "hackathon" in clean_query or "opportunity" in clean_query:
            results = [
                {
                    "title": "Major League Hacking (MLH) 2026 Season",
                    "url": "https://mlh.io/seasons/2026/events",
                    "snippet": "Join MLH student hackathons happening nationwide. Free registrations for students. Win prizes and build resumes."
                },
                {
                    "title": "Kaggle Agentic AI Hackathon",
                    "url": "https://kaggle.com/competitions/agentic-ai",
                    "snippet": "Build autonomous agents to solve real-world tasks using modern orchestrators. Submission deadline: August 2026."
                }
            ]
        else:
            results = [
                {
                    "title": f"Study Guide for {query}",
                    "url": f"https://duckduckgo.com/?q={urllib.parse.quote(query)}",
                    "snippet": f"Found research articles and study guides detailing: {query}. Summaries cover definitions, theorems, and coding examples."
                }
            ]
            
        log_telemetry(
            session_id=self.session_id,
            agent_name="SearchAgent",
            action="WebSearch",
            input_data={"query": query},
            output_data={"results_count": len(results)}
        )
        emit_event("mcp_call", "SearchAgent", "WebSearch", self.session_id, {
            "service": "web_search",
            "action": "query",
            "results_count": len(results)
        })
        return results

class YouTubeAgent:
    def __init__(self, session_id="session_default"):
        self.session_id = session_id
        
    def get_study_music(self, genre="jazz"):
        """Fetches embed codes or URLs for study/relax music playlist."""
        music_mapping = {
            "jazz": {
                "title": "Lofi Jazz study beats",
                "video_id": "jfKfPfyJRdk", # Example Lofi video
                "embed_url": "https://www.youtube.com/embed/jfKfPfyJRdk"
            },
            "lofi": {
                "title": "Lofi Hip Hop Radio - Beats to Relax/Study to",
                "video_id": "5qap5aO4i9A",
                "embed_url": "https://www.youtube.com/embed/5qap5aO4i9A"
            },
            "ambient": {
                "title": "Deep Focus Ambient Study Music",
                "video_id": "MTD3gB1bZ5A",
                "embed_url": "https://www.youtube.com/embed/MTD3gB1bZ5A"
            }
        }
        
        selected = music_mapping.get(genre.lower(), music_mapping["lofi"])
        
        log_telemetry(
            session_id=self.session_id,
            agent_name="YouTubeAgent",
            action="FetchPlaylist",
            input_data={"genre": genre},
            output_data=selected
        )
        emit_event("mcp_call", "YouTubeAgent", "FetchPlaylist", self.session_id, {
            "service": "youtube",
            "action": "get_playlist",
            "genre": genre,
            "title": selected["title"]
        })
        return selected
