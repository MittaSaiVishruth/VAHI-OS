import os
import json
import asyncio
from fastapi import FastAPI, HTTPException, UploadFile, File, Form
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Optional
from backend.config import PORT
from backend.services.memory_db import (
    init_db,
    get_user_profile,
    update_user_profile,
    get_tasks,
    update_task_completion,
    get_schedules,
    get_telemetry,
    get_evaluation_logs,
    log_telemetry
)
from backend.services.tools import parse_resume_pdf, run_code_sandbox
from backend.agents.orchestrator import OrchestratorAgent
from fastapi.responses import StreamingResponse

app = FastAPI(title="VAHI OS Backend", version="1.0.0")

# Setup CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], # In development, allow all origins
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize Database on App Startup
@app.on_event("startup")
def startup_event():
    init_db()

class ChatRequest(BaseModel):
    message: str
    session_id: Optional[str] = None

class ProfileRequest(BaseModel):
    key: str
    value: str

class SandboxRequest(BaseModel):
    code: str
    language: str = "python"

@app.post("/api/chat")
async def chat(request: ChatRequest):
    try:
        orchestrator = OrchestratorAgent(request.session_id)
        result = orchestrator.process_request(request.message)
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/profile")
def get_profile():
    return get_user_profile()

@app.post("/api/profile")
def update_profile(request: ProfileRequest):
    try:
        update_user_profile(request.key, request.value)
        return {"success": True}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/resume")
async def upload_resume(file: UploadFile = File(...)):
    # Save file temporarily
    temp_path = os.path.join(os.getcwd(), f"temp_{file.filename}")
    try:
        with open(temp_path, "wb") as buffer:
            buffer.write(await file.read())
            
        parsed_data = parse_resume_pdf(temp_path)
        
        if "error" in parsed_data:
            raise HTTPException(status_code=400, detail=parsed_data["error"])
            
        # Update user profile memory with extracted data
        update_user_profile("name", parsed_data["name"])
        update_user_profile("major", parsed_data["major"])
        update_user_profile("skills", parsed_data["skills"])
        
        # Log this event
        log_telemetry(
            session_id="system_upload",
            agent_name="ResumeAgent",
            action="ParseResume",
            input_data={"filename": file.filename},
            output_data=parsed_data
        )
        
        return parsed_data
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
    finally:
        if os.path.exists(temp_path):
            os.remove(temp_path)

@app.get("/api/tasks")
def get_student_tasks(completed: Optional[bool] = None):
    return get_tasks(completed)

@app.post("/api/tasks/{task_id}/complete")
def complete_task(task_id: int, completed: bool = True):
    try:
        update_task_completion(task_id, completed)
        return {"success": True}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/sandbox")
async def execute_sandbox(request: SandboxRequest):
    try:
        res = run_code_sandbox(request.code, request.language)
        return res
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/schedules")
def get_student_schedules():
    return get_schedules()

@app.get("/api/telemetry")
def get_telemetry_logs(limit: int = 50):
    return get_telemetry(limit)

@app.get("/api/evaluations")
def get_eval_logs(limit: int = 50):
    return get_evaluation_logs(limit)

@app.get("/api/stream")
async def stream_logs():
    """Server-Sent Events endpoint to stream telemetry logs in real time to the observatory."""
    async def event_generator():
        last_id = 0
        # Initialize last_id with the max log id in db
        logs = get_telemetry(limit=1)
        if logs:
            last_id = logs[0]["id"]
            
        while True:
            await asyncio.sleep(1.0) # Check every 1 second
            
            # Fetch logs and yield any new ones since last_id
            current_logs = get_telemetry(limit=20)
            new_logs = [log for log in current_logs if log["id"] > last_id]
            
            if new_logs:
                # Sort in ascending order to stream chronologically
                new_logs.sort(key=lambda x: x["id"])
                last_id = new_logs[-1]["id"]
                for log in new_logs:
                    yield f"data: {json.dumps(log)}\n\n"
                    
    return StreamingResponse(event_generator(), media_type="text/event-stream")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("backend.main:app", host="0.0.0.0", port=PORT, reload=True)
