import time
from backend.config import get_gemini_model, SIMULATION_MODE
from backend.services.memory_db import log_telemetry
from backend.services.tools import run_code_sandbox
from backend.agents.mcp_agents import GitHubAgent

class CodingAgent:
    def __init__(self, session_id="session_default"):
        self.session_id = session_id
        self.github_agent = GitHubAgent(session_id)
        
    def generate_and_test_code(self, task_description, language="python"):
        """Generates code, runs compile/tests in sandbox, and debugs in a loop if error occurs."""
        start_time = time.time()
        
        # 1. Code Generation
        code = self._generate_code_initial(task_description, language)
        
        # Log coding attempt
        log_telemetry(
            session_id=self.session_id,
            agent_name="CodingAgent",
            action="GenerateCode",
            input_data={"task": task_description, "lang": language},
            output_data={"code_preview": code[:100]}
        )
        
        # 2. Compile and Test Loop (Self-Debugging Loop - Max 3 attempts)
        sandbox_res = None
        attempt = 1
        max_attempts = 3
        debug_logs = []
        
        while attempt <= max_attempts:
            # Run code in sandbox
            file_name = f"student_code_v{attempt}.py" if language == "python" else f"StudentCodeV{attempt}.java"
            sandbox_res = run_code_sandbox(code, language, file_name)
            
            # Log sandbox run
            log_telemetry(
                session_id=self.session_id,
                agent_name="SandboxExecutor",
                action="RunCode",
                input_data={"file": file_name, "attempt": attempt},
                output_data={"success": sandbox_res["success"], "exit_code": sandbox_res.get("exit_code")}
            )
            
            if sandbox_res["success"]:
                debug_logs.append(f"Attempt {attempt}: Success! Code ran with exit code 0.")
                break
            else:
                # Code failed. Call the Debug Agent!
                err_msg = sandbox_res.get("stderr") or sandbox_res.get("output")
                debug_logs.append(f"Attempt {attempt} Failed. Error: {err_msg}")
                
                # Engage DebugAgent
                log_telemetry(
                    session_id=self.session_id,
                    agent_name="DebugAgent",
                    action="DebugCode",
                    input_data={"code": code, "error": err_msg},
                    output_data={"fixing_attempt": attempt}
                )
                
                code = self._debug_code(code, err_msg, language, task_description)
                attempt += 1
                
        # 3. GitHub Commit (If execution passed)
        github_res = None
        if sandbox_res and sandbox_res["success"]:
            # Commit the working code version
            github_res = self.github_agent.commit_code_to_repo(
                repo_name="CS_Assignments",
                file_name="assignment_bst.py" if language == "python" else "BSTAssignment.java",
                code=code,
                commit_message=f"Commit working solution for: {task_description}"
            )
            
        latency = int((time.time() - start_time) * 1000)
        log_telemetry(
            session_id=self.session_id,
            agent_name="CodingAgent",
            action="FinalizeCodingTask",
            input_data={"task": task_description},
            output_data={"success": sandbox_res.get("success", False), "attempts": attempt, "github_commited": github_res is not None},
            latency_ms=latency
        )
        
        return {
            "code": code,
            "success": sandbox_res.get("success", False),
            "stdout": sandbox_res.get("stdout", ""),
            "stderr": sandbox_res.get("stderr", ""),
            "attempts": min(attempt, max_attempts),
            "debug_history": debug_logs,
            "github_result": github_res
        }
        
    def _generate_code_initial(self, task, language):
        """Mock initial code with custom errors built-in for simulation testing or real LLM calls."""
        if SIMULATION_MODE:
            # Let's inject a syntax error intentionally on version 1 to demonstrate the Debug Agent loop!
            # We'll omit a colon or parenthese.
            if "binary search" in task.lower():
                return """# Python implementation of Binary Search
def binary_search(arr, x):
    low = 0
    high = len(arr) - 1
    
    while low <= high
        mid = (low + high) // 2
        if arr[mid] < x:
            low = mid + 1
        elif arr[mid] > x:
            high = mid - 1
        else:
            return mid
    return -1

# Test run
arr = [2, 3, 4, 10, 40]
print(f"Element is at index {binary_search(arr, 10)}")
"""
            # General fallback script with a typo
            return """# Student task script
print("Starting task execution...")
# Intentionally trigger NameError
print(undefined_variable_name)
"""
        else:
            model = get_gemini_model()
            prompt = f"""
            You are a Coding Agent for VAHI OS.
            Write a complete, runnable {language} script to: "{task}".
            
            IMPORTANT:
            - Make sure it contains a basic test case at the bottom that executes when run directly.
            - Output ONLY the raw code inside standard code markdown block, no extra explanation text.
            """
            try:
                res = model.generate_content(prompt)
                code_text = res.text
                if "```python" in code_text:
                    code_text = code_text.split("```python")[1].split("```")[0]
                elif "```java" in code_text:
                    code_text = code_text.split("```java")[1].split("```")[0]
                elif "```" in code_text:
                    code_text = code_text.split("```")[1].split("```")[0]
                return code_text.strip()
            except Exception as e:
                print(f"[Coding] Initial generation failed: {e}. Falling back to template.")
                return "# Failed generation fallback script\nprint('Generation Error')"

    def _debug_code(self, faulty_code, error_message, language, task):
        """Fixes faulty code using rules in simulation, or LLM in live mode."""
        if SIMULATION_MODE:
            # Fix standard simulation scripts
            if "while low <= high" in faulty_code:
                # Fix syntax error by adding colon
                fixed = faulty_code.replace("while low <= high", "while low <= high:")
                return fixed
            if "print(undefined_variable_name)" in faulty_code:
                # Fix name error by defining the variable
                fixed = faulty_code.replace("print(undefined_variable_name)", "undefined_variable_name = 'Success'\nprint(undefined_variable_name)")
                return fixed
            return faulty_code + "\n# Simple debug pass applied"
        else:
            model = get_gemini_model()
            prompt = f"""
            You are a Debug Agent for VAHI OS.
            The following {language} code failed execution:
            
            ```
            {faulty_code}
            ```
            
            Error logs:
            {error_message}
            
            Fix the code to correctly achieve: "{task}".
            Output ONLY the corrected code inside standard markdown block, no extra explanation text.
            """
            try:
                res = model.generate_content(prompt)
                code_text = res.text
                if "```python" in code_text:
                    code_text = code_text.split("```python")[1].split("```")[0]
                elif "```" in code_text:
                    code_text = code_text.split("```")[1].split("```")[0]
                return code_text.strip()
            except Exception as e:
                print(f"[Coding] Debug Agent call failed: {e}.")
                return faulty_code
