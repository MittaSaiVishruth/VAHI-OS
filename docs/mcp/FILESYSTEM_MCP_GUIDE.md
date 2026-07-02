# Filesystem MCP Implementation Guide

## Overview

This document outlines the production-ready Filesystem MCP (Model Context Protocol) implementation for VAHI OS with integrated artifact management and secure file storage.

## Files Created

### Core Security & Storage Layer
- **`backend/services/file_safety.py`** (370 lines)
  - Sanitizes filenames and prevents path traversal attacks
  - Restricts all file operations to `backend/storage` directory
  - Provides functions: `sanitize_filename()`, `validate_path_traversal()`, `get_safe_path()`, `safe_read_file()`, `safe_write_file()`, `safe_delete_file()`, `safe_list_files()`, `safe_search_files()`
  - Enforces artifact type isolation (study, assignments, code, reports, career)

### MCP Server
- **`backend/mcp/filesystem.py`** (280 lines)
  - Implements `FilesystemMCPServer` class with Model Context Protocol tools
  - Exposes 5 tools: `list_files`, `read_file`, `write_file`, `search_files`, `delete_file`
  - Each tool includes proper MCP schema definitions and error handling
  - Async tool execution with structured return values

- **`backend/mcp/__init__.py`** (5 lines)
  - Module initialization and exports

### Storage Folders Created
```
backend/storage/artifacts/
├── study/
├── assignments/
├── code/
├── reports/
└── career/
```

## Files Modified

### Backend Configuration
- **`backend/config.py`**
  - Added `ARTIFACTS_DIR` environment variable configuration

### Database Layer
- **`backend/services/memory_db.py`**
  - Updated `add_artifact()` to use `file_safety.safe_write_file()` for secure storage
  - Added `get_artifact_file_content()` to retrieve artifact files from disk
  - Enhanced `delete_artifact()` for proper cleanup
  - Maintains artifact metadata in SQLite database

### API Server
- **`backend/main.py`**
  - Added import for `FilesystemMCPServer` and `file_safety` functions
  - Initialized `fs_mcp = FilesystemMCPServer()` instance
  - Added startup logging for filesystem MCP
  
  **New Endpoints:**
  - `GET /api/artifacts/{artifact_id}/file` - Serve artifact file for inline viewing
  - `GET /api/mcp/filesystem/tools` - List available filesystem MCP tools
  - `POST /api/mcp/filesystem/call` - Call filesystem MCP tools
  - `GET /api/storage/artifacts/{artifact_type}` - List files in artifact storage directory
  
  **Updated Endpoints:**
  - `GET /api/artifacts/{artifact_id}/download` - Now uses `FileResponse` for better file serving
  - `POST /api/artifacts` - Integrated with `file_safety` module

## Architecture Overview

### Security Flow
```
User Request
    ↓
FastAPI Endpoint
    ↓
Memory DB Layer (metadata)
    ↓
File Safety Layer (validation & sanitization)
    ↓
Backend Storage (backend/storage/artifacts/*)
```

### Path Safety Mechanisms
1. **Filename Sanitization**: Removes path separators, control characters, and special chars
2. **Path Traversal Prevention**: Validates resolved path stays within base directory
3. **Directory Isolation**: Each artifact type restricted to its own subdirectory
4. **Absolute Path Resolution**: All paths resolved to absolute before validation

## Testing Instructions

### 1. Backend Server Startup

```bash
# Terminal 1: Start backend
cd "c:\Users\saivi\OneDrive\Documents\Study\Workplace\5 day agentic ai course google x kaggle\VAHI OS"
python -m uvicorn backend.main:app --reload --host 127.0.0.1 --port 8000
```

Expected output:
```
INFO:     Will watch for changes in these directories: [...]
INFO:     Uvicorn running on http://127.0.0.1:8000
[Backend] Initialized Filesystem MCP Server
[Backend] Storage directory: C:\...\backend\storage
```

### 2. Test Filesystem MCP Tools

#### 2.1 List Available Tools
```bash
curl http://127.0.0.1:8000/api/mcp/filesystem/tools
```

Expected response: JSON array with 5 tools (list_files, read_file, write_file, search_files, delete_file)

#### 2.2 Write a File
```bash
curl -X POST http://127.0.0.1:8000/api/mcp/filesystem/call \
  -H "Content-Type: application/json" \
  -d '{
    "tool_name": "write_file",
    "arguments": {
      "artifact_type": "study",
      "filename": "test_notes.txt",
      "content": "This is a test study note.\nLine 2\nLine 3"
    }
  }'
```

Expected response:
```json
{
  "success": true,
  "artifact_type": "study",
  "filename": "test_notes.txt",
  "path": "C:\\...\\backend\\storage\\artifacts\\study\\test_notes.txt",
  "bytes_written": <number>
}
```

#### 2.3 List Files in Directory
```bash
curl -X POST http://127.0.0.1:8000/api/mcp/filesystem/call \
  -H "Content-Type: application/json" \
  -d '{
    "tool_name": "list_files",
    "arguments": {
      "artifact_type": "study"
    }
  }'
```

Expected response:
```json
{
  "success": true,
  "artifact_type": "study",
  "count": 1,
  "files": [
    {
      "name": "test_notes.txt",
      "size": <size>,
      "modified": <timestamp>
    }
  ]
}
```

#### 2.4 Read a File
```bash
curl -X POST http://127.0.0.1:8000/api/mcp/filesystem/call \
  -H "Content-Type: application/json" \
  -d '{
    "tool_name": "read_file",
    "arguments": {
      "artifact_type": "study",
      "filename": "test_notes.txt"
    }
  }'
```

Expected response:
```json
{
  "success": true,
  "artifact_type": "study",
  "filename": "test_notes.txt",
  "size": <size>,
  "content": "This is a test study note.\nLine 2\nLine 3"
}
```

#### 2.5 Search Files
```bash
curl -X POST http://127.0.0.1:8000/api/mcp/filesystem/call \
  -H "Content-Type: application/json" \
  -d '{
    "tool_name": "search_files",
    "arguments": {
      "artifact_type": "study",
      "pattern": "test.*\\.txt$"
    }
  }'
```

Expected response:
```json
{
  "success": true,
  "artifact_type": "study",
  "pattern": "test.*\\.txt$",
  "count": 1,
  "matches": [...]
}
```

#### 2.6 Delete a File
```bash
curl -X POST http://127.0.0.1:8000/api/mcp/filesystem/call \
  -H "Content-Type: application/json" \
  -d '{
    "tool_name": "delete_file",
    "arguments": {
      "artifact_type": "study",
      "filename": "test_notes.txt"
    }
  }'
```

Expected response:
```json
{
  "success": true,
  "artifact_type": "study",
  "filename": "test_notes.txt",
  "deleted": true
}
```

### 3. Test Artifact Integration

#### 3.1 Create Artifact with File
```bash
curl -F "title=Study Plan Q3" \
  -F "type=Study" \
  -F "generated_by_agent=PlannerAgent" \
  -F "evaluation_score=0.95" \
  -F "file=@test_plan.txt" \
  http://127.0.0.1:8000/api/artifacts
```

Expected response:
```json
{"success": true, "artifact_id": "abc-123..."}
```

#### 3.2 List Artifacts
```bash
curl http://127.0.0.1:8000/api/artifacts
```

#### 3.3 Get Artifact Details
```bash
curl http://127.0.0.1:8000/api/artifacts/{artifact_id}
```

#### 3.4 Download Artifact File
```bash
curl -o downloaded_file.txt \
  http://127.0.0.1:8000/api/artifacts/{artifact_id}/download
```

#### 3.5 View Storage Directory
```bash
curl http://127.0.0.1:8000/api/storage/artifacts/study
```

### 4. Security Tests

#### 4.1 Test Path Traversal Prevention
```bash
# This should fail - attempting to write outside storage
curl -X POST http://127.0.0.1:8000/api/mcp/filesystem/call \
  -H "Content-Type: application/json" \
  -d '{
    "tool_name": "write_file",
    "arguments": {
      "artifact_type": "study",
      "filename": "../../../dangerous.txt",
      "content": "hacked"
    }
  }'
```

Expected response: Error - path traversal attempt detected

#### 4.2 Test Invalid Artifact Type
```bash
curl -X POST http://127.0.0.1:8000/api/mcp/filesystem/call \
  -H "Content-Type: application/json" \
  -d '{
    "tool_name": "list_files",
    "arguments": {
      "artifact_type": "invalid_type"
    }
  }'
```

Expected response: Error - invalid artifact type

#### 4.3 Test Filename Sanitization
```bash
curl -X POST http://127.0.0.1:8000/api/mcp/filesystem/call \
  -H "Content-Type: application/json" \
  -d '{
    "tool_name": "write_file",
    "arguments": {
      "artifact_type": "code",
      "filename": "test<script>alert(1)</script>.py",
      "content": "print('safe')"
    }
  }'
```

Expected response: File successfully written with sanitized filename

### 5. Frontend Integration Test

#### 5.1 Start Frontend
```bash
# Terminal 2
cd "c:\Users\saivi\OneDrive\Documents\Study\Workplace\5 day agentic ai course google x kaggle\VAHI OS\frontend"
npm run dev -- --host 127.0.0.1
```

#### 5.2 Access Artifacts Page
- Navigate to http://127.0.0.1:5173
- Click on "Artifacts" in sidebar
- Verify artifact list displays
- Test filter buttons (All, Study, Code, Reports, etc.)
- Test action buttons (Open, Download, Copy, Regenerate)

### 6. Persistence Test

#### 6.1 Verify Artifact Persistence
1. Create an artifact with a file (step 3.1)
2. List artifacts and note the file path
3. Restart backend server:
   ```bash
   # In Terminal 1: Ctrl+C, then restart
   python -m uvicorn backend.main:app --reload --host 127.0.0.1 --port 8000
   ```
4. List artifacts again - should see the same artifact and file
5. Verify file can be read from storage

### 7. Full End-to-End Test

```bash
# 1. Clear previous test data (optional)
rm -r backend/storage/artifacts/*
mkdir -p backend/storage/artifacts/{study,assignments,code,reports,career}

# 2. Start backend (Terminal 1)
python -m uvicorn backend.main:app --reload --host 127.0.0.1 --port 8000

# 3. In a new terminal (Terminal 3), run test sequence
# Create multiple artifacts
curl -F "title=Math Study Guide" -F "type=Study" \
  -F "generated_by_agent=Tutor" -F "file=@math_guide.txt" \
  http://127.0.0.1:8000/api/artifacts

curl -F "title=Python Assignment" -F "type=Code" \
  -F "generated_by_agent=CodeAgent" -F "file=@solution.py" \
  http://127.0.0.1:8000/api/artifacts

# List all artifacts
curl http://127.0.0.1:8000/api/artifacts | python -m json.tool

# 4. Start frontend (Terminal 2) and view artifacts page
cd frontend && npm run dev -- --host 127.0.0.1

# 5. Open http://127.0.0.1:5173 in browser
# - Navigate to Artifacts tab
# - Verify both artifacts are listed
# - Test filtering by type
# - Test downloading artifacts
# - Test opening/viewing artifacts
```

## API Reference

### Artifacts Endpoints
| Method | Path | Description | Params |
|--------|------|-------------|--------|
| GET | `/api/artifacts` | List all artifacts | `limit`, `type` |
| GET | `/api/artifacts/{id}` | Get artifact metadata | - |
| GET | `/api/artifacts/{id}/file` | Serve artifact file | - |
| GET | `/api/artifacts/{id}/download` | Download artifact file | - |
| POST | `/api/artifacts` | Create new artifact | `title`, `type`, `generated_by_agent`, `file` (optional) |
| DELETE | `/api/artifacts/{id}` | Delete artifact | - |

### Filesystem MCP Endpoints
| Method | Path | Description |
|--------|------|-------------|
| GET | `/api/mcp/filesystem/tools` | List available MCP tools |
| POST | `/api/mcp/filesystem/call` | Execute MCP tool |

### Storage Endpoints
| Method | Path | Description | Params |
|--------|------|-------------|--------|
| GET | `/api/storage/artifacts/{type}` | List files in storage | - |

## Metadata Structure

Artifacts store the following metadata in SQLite:

```sql
{
  "id": 1,
  "artifact_id": "uuid-string",
  "title": "Study Plan Q3",
  "type": "Study",                    -- Study, Assignments, Code, Reports, Career
  "generated_by_agent": "PlannerAgent",
  "timestamp": "2026-06-23T10:43:13.412416",
  "evaluation_score": 0.95,
  "tools_used": ["SearchAgent", "Calendar"],
  "provenance": {
    "agent_name": "PlannerAgent",
    "mcp_calls": ["web_search", "calendar_lookup"]
  },
  "file_path": "C:\\...\\backend\\storage\\artifacts\\study\\filename.txt",
  "metadata": {}
}
```

## Error Handling

### Common Errors & Solutions

**Error: "Invalid artifact type"**
- Solution: Use one of: study, assignments, code, reports, career

**Error: "Path traversal attempt detected"**
- Solution: Filename sanitization is automatic; ensure no `../` in filenames

**Error: "File not found"**
- Solution: Check artifact exists with `GET /api/artifacts/{id}`

**Error: "Filename sanitization resulted in empty string"**
- Solution: Filename must contain at least one safe character after sanitization

## Performance Considerations

- **File Size Limit**: No limit enforced at application level (set in reverse proxy/nginx if needed)
- **Directory Listing**: O(n) where n = files in directory
- **Search Performance**: Uses regex matching; limit large directories or use pagination
- **Concurrent Access**: SQLite supports concurrent reads; writes are serialized

## Security Considerations

1. **Path Traversal**: All paths validated and resolved absolutely before use
2. **Filename Injection**: Special characters stripped/replaced
3. **Directory Escape**: Mounted paths checked against base directory
4. **File Access**: No symlink following (only real files)
5. **Content Type**: Not validated - files served as octet-stream by default

## Production Deployment

For production:

1. **Set environment variable**:
   ```bash
   export ARTIFACTS_DIR=/var/vahi/storage
   ```

2. **Configure reverse proxy** (nginx/Apache) for:
   - Rate limiting on file uploads
   - File size limits (e.g., 100MB)
   - Request timeouts
   - Compression

3. **Add authentication**:
   - Wrap endpoints with auth middleware
   - Add user isolation if multi-tenant

4. **Monitoring**:
   - Log all file operations to audit trail
   - Monitor storage usage
   - Alert on path traversal attempts

5. **Backup**:
   - Regular backups of `backend/storage/` directory
   - Database backups (SQLite database file)
