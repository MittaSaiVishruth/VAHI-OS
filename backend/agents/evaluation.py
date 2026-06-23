import json
import re
from backend.config import get_gemini_model, SIMULATION_MODE
from backend.services.event_bus import emit_event
from backend.services.memory_db import log_evaluation

class EvaluationAgent:
    def __init__(self, session_id="session_default"):
        self.session_id = session_id
        
    def evaluate_response(self, telemetry_log_id, query, response, source_context=None, code_output=None):
        """Grades agent output accuracy, hallucinations, and tool success. Logs results."""
        accuracy = 1.0
        hallucination_rate = 0.0
        tool_success_rate = 1.0
        notes = []
        
        # 1. Structural Checks (Simulation & Basic rules)
        # Check for empty response
        if not response or len(response.strip()) == 0:
            accuracy = 0.0
            notes.append("Empty response detected.")
            
        # Check for citation formatting if source_context is provided
        if source_context:
            # Look for bracket citations e.g. [1], [2], or source names
            citations = re.findall(r"\[\d+\]|http[s]?://", response)
            if not citations:
                hallucination_rate += 0.2
                notes.append("No source citations found in research summary.")
            else:
                notes.append(f"Found {len(citations)} source citations.")
                
        # Check code compile/test results if provided
        if code_output:
            if isinstance(code_output, dict):
                if not code_output.get("success", False):
                    tool_success_rate = 0.0
                    accuracy -= 0.3
                    notes.append(f"Code compilation/testing failed: {code_output.get('stderr', 'Unknown compile error')}")
                else:
                    tool_success_rate = 1.0
                    notes.append("Code compiled and executed successfully in sandbox.")
                    
        # 2. LLM-Based Evaluation (if Live Mode)
        if not SIMULATION_MODE:
            model = get_gemini_model()
            if model:
                try:
                    eval_prompt = f"""
                    You are an AI Evaluation Agent grading another AI agent's performance.
                    
                    User Query: "{query}"
                    Agent Response: "{response}"
                    Source Data: "{source_context if source_context else 'None'}"
                    
                    Grade the response on a scale of 0.0 to 1.0 for these metrics:
                    1. Accuracy (Is it factually correct and directly answer the query?)
                    2. Hallucination Rate (Are there statements in the response that contradict or are not backed by the Source Data? 0.0 is no hallucinations, 1.0 is full hallucination.)
                    
                    Respond ONLY in JSON format:
                    {{
                        "accuracy": 0.95,
                        "hallucination_rate": 0.05,
                        "notes": "Brief explanation of grading"
                    }}
                    """
                    llm_res = model.generate_content(eval_prompt)
                    # Extract JSON from response text
                    clean_text = llm_res.text.strip()
                    # Remove markdown wrappers if any
                    if "```json" in clean_text:
                        clean_text = clean_text.split("```json")[1].split("```")[0].strip()
                    elif "```" in clean_text:
                        clean_text = clean_text.split("```")[1].split("```")[0].strip()
                        
                    eval_data = json.loads(clean_text)
                    accuracy = float(eval_data.get("accuracy", accuracy))
                    hallucination_rate = float(eval_data.get("hallucination_rate", hallucination_rate))
                    notes.append(f"Gemini-eval: {eval_data.get('notes', '')}")
                except Exception as e:
                    notes.append(f"LLM-eval error: {str(e)}")
        else:
            notes.append("Algorithmic grading (Simulation Mode).")
            
        # Compile final notes string
        notes_str = "; ".join(notes) if notes else "Response meets quality standards."
        
        # Log to Database
        log_evaluation(
            telemetry_log_id=telemetry_log_id,
            accuracy=accuracy,
            hallucination_rate=hallucination_rate,
            tool_success_rate=tool_success_rate,
            notes=notes_str
        )
        emit_event("evaluation", "EvaluationAgent", "GradeResponse", self.session_id, {
            "accuracy": accuracy,
            "hallucination_rate": hallucination_rate,
            "tool_success_rate": tool_success_rate,
            "notes": notes_str
        })
        
        return {
            "accuracy": accuracy,
            "hallucination_rate": hallucination_rate,
            "tool_success_rate": tool_success_rate,
            "notes": notes_str
        }
