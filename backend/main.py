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
    log_telemetry,
    add_artifact,
    list_artifacts,
    get_artifact,
    delete_artifact,
    get_artifact_file_content
)
from backend.services.event_bus import subscribe_events, unsubscribe_events
from backend.services.tools import parse_resume_pdf, run_code_sandbox
from backend.services.file_safety import safe_list_files, get_artifact_dir
from backend.agents.orchestrator import OrchestratorAgent
from backend.mcp.filesystem import FilesystemMCPServer
from fastapi.responses import StreamingResponse, FileResponse

app = FastAPI(title="VAHI OS Backend", version="1.0.0")

# Filesystem MCP Server instance
fs_mcp = FilesystemMCPServer()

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
    print("[Backend] Initialized Filesystem MCP Server")
    print(f"[Backend] Storage directory: {os.path.join(os.getcwd(), 'backend/storage')}")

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

@app.get("/api/auth/google/login")
async def google_login():
    pass

@app.get("/api/auth/google/callback")
async def google_callback():
    pass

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


# Artifacts API
@app.get("/api/artifacts")
def api_list_artifacts(limit: int = 100, type: Optional[str] = "all"):
    return list_artifacts(limit=limit, a_type=type)


@app.get("/api/artifacts/{artifact_id}")
def api_get_artifact(artifact_id: str):
    art = get_artifact(artifact_id)
    if not art:
        raise HTTPException(status_code=404, detail="Artifact not found")
    return art


@app.get("/api/artifacts/{artifact_id}/download")
def api_download_artifact(artifact_id: str):
    art = get_artifact(artifact_id)
    if not art:
        raise HTTPException(status_code=404, detail="Artifact not found")
    if not art.get('file_path') or not os.path.exists(art['file_path']):
        raise HTTPException(status_code=404, detail="Artifact file not found")
    
    filename = os.path.basename(art['file_path'])
    return FileResponse(path=art['file_path'], filename=filename, media_type="application/octet-stream")


@app.get("/api/artifacts/{artifact_id}/file")
def api_get_artifact_file(artifact_id: str):
    """Serve artifact file for inline viewing (not download)."""
    try:
        content = get_artifact_file_content(artifact_id)
        # Try to determine mimetype
        art = get_artifact(artifact_id)
        filename = os.path.basename(art.get('file_path', 'file.bin')) if art else 'file.bin'
        return FileResponse(
            content=content,
            filename=filename,
            media_type="application/octet-stream"
        )
    except FileNotFoundError:
        raise HTTPException(status_code=404, detail="Artifact file not found")
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/artifacts")
async def api_create_artifact(title: str = Form(...), type: str = Form(...), generated_by_agent: str = Form(...), evaluation_score: Optional[float] = Form(None), tools_used: Optional[str] = Form(None), provenance: Optional[str] = Form(None), file: UploadFile = File(None)):
    try:
        import uuid
        artifact_id = str(uuid.uuid4())
        timestamp = __import__('datetime').datetime.now().isoformat()
        file_bytes = None
        filename = None
        if file:
            filename = f"{artifact_id}_{file.filename}"
            file_bytes = await file.read()
        metadata = {}
        aid = add_artifact(
            artifact_id=artifact_id,
            title=title,
            a_type=type,
            generated_by_agent=generated_by_agent,
            timestamp=timestamp,
            evaluation_score=evaluation_score,
            tools_used=(json.loads(tools_used) if tools_used else None),
            provenance=(json.loads(provenance) if provenance else None),
            file_bytes=file_bytes,
            filename=filename,
            metadata=metadata
        )
        return {"success": True, "artifact_id": artifact_id}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.delete("/api/artifacts/{artifact_id}")
def api_delete_artifact(artifact_id: str):
    art = get_artifact(artifact_id)
    if not art:
        raise HTTPException(status_code=404, detail="Artifact not found")
    delete_artifact(artifact_id)
    return {"success": True}


# Filesystem MCP Server Endpoints
@app.get("/api/mcp/filesystem/tools")
def mcp_get_filesystem_tools():
    """Get available filesystem MCP tools."""
    return fs_mcp.get_tools()


class MCPToolCall(BaseModel):
    tool_name: str
    arguments: dict


@app.post("/api/mcp/filesystem/call")
async def mcp_call_filesystem_tool(request: MCPToolCall):
    """Call a filesystem MCP tool."""
    try:
        result = await fs_mcp.call_tool(request.tool_name, request.arguments)
        return result
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/storage/artifacts/{artifact_type}")
def api_list_storage_artifacts(artifact_type: str):
    """List files in an artifact storage directory."""
    try:
        files = safe_list_files(artifact_type)
        return {
            "artifact_type": artifact_type,
            "count": len(files),
            "files": files,
            "directory": get_artifact_dir(artifact_type)
        }
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/stream")
async def stream_logs():
    """Server-Sent Events endpoint to stream telemetry logs in real time to the observatory."""
    event_queue = subscribe_events()

    async def event_generator():
        try:
            # Keep the connection alive and deliver events as they arrive
            while True:
                event = await event_queue.get()
                if not isinstance(event, dict):
                    continue
                yield f"data: {json.dumps(event)}\n\n"
        finally:
            unsubscribe_events(event_queue)

    return StreamingResponse(event_generator(), media_type="text/event-stream")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("backend.main:app", host="0.0.0.0", port=PORT, reload=True)
