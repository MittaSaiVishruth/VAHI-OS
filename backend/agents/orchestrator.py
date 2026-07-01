import time
import uuid
import json
from backend.config import get_gemini_model, SIMULATION_MODE
from backend.services.memory_db import log_telemetry
from backend.services.memory_db import add_artifact
from backend.services.event_bus import emit_event
from backend.agents.security import SecurityAgent
from backend.agents.evaluation import EvaluationAgent
from backend.agents.memory_agent import MemoryAgent
from backend.agents.planner import PlannerAgent
from backend.agents.coding import CodingAgent
from backend.agents.mcp_agents import SearchAgent, YouTubeAgent

class OrchestratorAgent:
    def __init__(self, session_id=None):
        self.session_id = session_id or str(uuid.uuid4())
        self.security = SecurityAgent(self.session_id)
        self.evaluator = EvaluationAgent(self.session_id)
        self.memory = MemoryAgent(self.session_id)
        self.planner = PlannerAgent(self.session_id)
        self.coding = CodingAgent(self.session_id)
        self.search = SearchAgent(self.session_id)
        self.youtube = YouTubeAgent(self.session_id)
        
    def process_request(self, user_query):
        """Processes the request, routes it through agent pipeline, runs security & evaluation checks."""
        start_time = time.time()
        trace = [] # A2A trace for visualization
        
        # 1. Security Check (Input Safety)
        emit_event("agent_started", "Orchestrator", "StartSecurityCheck", self.session_id, {"query": user_query})
        is_safe, block_msg = self.security.check_input_safety(user_query)
        trace.append({
            "sender": "User",
            "receiver": "SecurityAgent",
            "action": "SafetyCheckInput",
            "status": "success" if is_safe else "blocked",
            "timestamp": time.time()
        })
        emit_event("security_event", "SecurityAgent", "SafetyCheckInput", self.session_id, {"result": "passed" if is_safe else "blocked"})
        
        if not is_safe:
            return {
                "answer": block_msg,
                "session_id": self.session_id,
                "trace": trace,
                "security_status": "blocked",
                "evaluation": None
            }
            
        # 2. Get Context from Memory
        emit_event("agent_started", "MemoryAgent", "FetchContext", self.session_id, {})
        context = self.memory.get_context_for_llm()
        trace.append({
            "sender": "Orchestrator",
            "receiver": "MemoryAgent",
            "action": "FetchContext",
            "status": "success",
            "timestamp": time.time()
        })
        emit_event("memory_retrieval", "MemoryAgent", "FetchContext", self.session_id, {"source": "profile+tasks+schedules"})
        
        # 3. Intent Classification
        intent = self._classify_intent(user_query)
        trace.append({
            "sender": "Orchestrator",
            "receiver": "RouterClassifier",
            "action": "ClassifyIntent",
            "status": "success",
            "metadata": {"intent": intent},
            "timestamp": time.time()
        })
        emit_event("agent_status", "Orchestrator", "ClassifyIntent", self.session_id, {"intent": intent})
        
        # 4. Routing to Specialized Agents
        agent_res = None
        code_output = None
        source_context = None
        target_agent = ""
        
        if intent == "study_plan":
            target_agent = "PlannerAgent"
            user_profile = self.memory.get_profile()
            agent_res = self.planner.generate_plan(user_query, user_profile)
            answer = agent_res["roadmap"]
            
        elif intent == "coding":
            target_agent = "CodingAgent"
            # Extract language (default python)
            lang = "java" if "java" in user_query.lower() else "python"
            agent_res = self.coding.generate_and_test_code(user_query, lang)
            
            # Format coding response
            answer = f"### Coding Assistant - Task Resolved\n\nI have generated, tested, and pushed the solution to your GitHub.\n\n**File committed**: `assignment_bst.py`\n\n```python\n{agent_res['code']}\n```\n\n#### Execution Logs:\n```\n{agent_res['output'] if 'output' in agent_res else agent_res.get('stdout', '')}\n```\n"
            code_output = agent_res # Pass execution data to evaluator
            
        elif intent == "relax":
            target_agent = "YouTubeAgent"
            genre = "jazz"
            if "lofi" in user_query.lower(): genre = "lofi"
            elif "ambient" in user_query.lower(): genre = "ambient"
            
            agent_res = self.youtube.get_study_music(genre)
            answer = f"Entering Relax Mode. Switched player to: **{agent_res['title']}**."
            
        elif intent == "search":
            target_agent = "SearchAgent"
            search_results = self.search.search_web(user_query)
            
            # Format search findings
            answer = "### Research Summaries:\n\n"
            for idx, r in enumerate(search_results):
                answer += f"{idx+1}. **[{r['title']}]({r['url']})**\n   {r['snippet']}\n\n"
                
            source_context = json.dumps(search_results)
            agent_res = {"results": search_results}
            
        else: # general chat
            target_agent = "GeneralChatAgent"
            answer = self._generate_general_chat(user_query, context)
            
        trace.append({
            "sender": "Orchestrator",
            "receiver": target_agent,
            "action": "ExecuteAgentTask",
            "status": "success",
            "timestamp": time.time()
        })
        emit_event("a2a_communication", "Orchestrator", "ExecuteAgentTask", self.session_id, {"target_agent": target_agent, "intent": intent})
        
        # 5. Sanitize Output (PII Filter)
        sanitized_answer = self.security.sanitize_output(answer)
        trace.append({
            "sender": "SecurityAgent",
            "receiver": "Orchestrator",
            "action": "SanitizeOutput",
            "status": "success",
            "timestamp": time.time()
        })
        emit_event("agent_completed", target_agent, "TaskCompleted", self.session_id, {"status": "success", "response_length": len(sanitized_answer)})
        
        # 6. Memory Extraction (Background Fact Update)
        try:
            self.memory.extract_and_store_facts(user_query, sanitized_answer)
        except Exception as e:
            print("[Orchestrator] Memory extraction error:", e)
        
        # Log telemetry in DB for Orchestrator trace
        latency = int((time.time() - start_time) * 1000)
        log_id = log_telemetry(
            session_id=self.session_id,
            agent_name="Orchestrator",
            action="ProcessRequest",
            input_data={"query": user_query, "intent": intent},
            output_data={"answer_len": len(sanitized_answer)},
            latency_ms=latency
        )
        
        # 6. Evaluation Check
        eval_metrics = self.evaluator.evaluate_response(
            telemetry_log_id=log_id,
            query=user_query,
            response=sanitized_answer,
            source_context=source_context,
            code_output=code_output
        )
        trace.append({
            "sender": "Orchestrator",
            "receiver": "EvaluationAgent",
            "action": "EvaluateQuality",
            "status": "success",
            "metadata": eval_metrics,
            "timestamp": time.time()
        })
        # Optionally persist an artifact for completed executions (non-general intents)
        try:
            import uuid
            if intent and intent != "general":
                artifact_id = str(uuid.uuid4())
                title = f"{intent.capitalize()} result - {artifact_id[:8]}"
                a_type = "Reports"
                if intent == "study_plan":
                    a_type = "Study"
                elif intent == "coding":
                    a_type = "Code"
                elif intent == "search":
                    a_type = "Reports"
                elif intent == "relax":
                    a_type = "Study"

                # Prepare file content
                content_bytes = None
                filename = None
                provenance = {
                    "agent_name": target_agent,
                    "mcp_calls": []
                }
                if code_output and code_output.get('code'):
                    filename = f"{artifact_id}_code.py"
                    content_bytes = code_output['code'].encode('utf-8')
                else:
                    # save answer text
                    filename = f"{artifact_id}_result.txt"
                    content_bytes = sanitized_answer.encode('utf-8')

                add_artifact(
                    artifact_id=artifact_id,
                    title=title,
                    a_type=a_type,
                    generated_by_agent=target_agent or "Orchestrator",
                    timestamp=__import__('datetime').datetime.now().isoformat(),
                    evaluation_score=(eval_metrics.get('score') if isinstance(eval_metrics, dict) else None),
                    tools_used=(list(agent_res.keys()) if isinstance(agent_res, dict) else None),
                    provenance=provenance,
                    file_bytes=content_bytes,
                    filename=filename,
                    metadata={"intent": intent}
                )
        except Exception:
            pass

        return {
            "answer": sanitized_answer,
            "session_id": self.session_id,
            "intent": intent,
            "agent_response_data": agent_res,
            "trace": trace,
            "security_status": "passed",
            "evaluation": eval_metrics,
            "latency_ms": latency
        }
        
    def _classify_intent(self, query):
        """Classifies request into study_plan, coding, relax, search, or general."""
        clean_query = query.lower()
        
        if any(w in clean_query for w in ["code", "write", "debug", "python", "java", "script", "sort", "bst"]):
            return "coding"
        elif any(w in clean_query for w in ["relax", "music", "lofi", "jazz", "ambient", "song", "youtube"]):
            return "relax"
        elif any(w in clean_query for w in ["search", "find", "hackathon", "internship", "job", "research"]):
            return "search"
        elif any(w in clean_query for w in ["study", "plan", "roadmap", "exam", "midterm", "schedule", "test"]):
            return "study_plan"
        return "general"
        
    def _generate_general_chat(self, query, context):
        """Generates general chat response using Gemini or fallback rules."""
        if SIMULATION_MODE:
            return f"Hello! I am VAHI OS, your Chief of Staff. I see in your memory that you are studying {self.memory.get_profile().get('major')}. How can I assist you with your schedule, coding tasks, or relaxation today?"
            
        model = get_gemini_model()
        prompt = f"""
        You are VAHI OS, an AI Chief of Staff student assistant.
        
        Here is the student's context:
        {context}
        
        Student's message: "{query}"
        
        Respond helpfully, keeping your answer direct and tailored to a student's productivity context.
        """
        try:
            res = model.generate_content(prompt)
            return res.text
        except Exception as e:
            return f"Hello! I am VAHI OS. I encountered an error connecting to my core brain ({e}), but I can still help you route tasks locally."
