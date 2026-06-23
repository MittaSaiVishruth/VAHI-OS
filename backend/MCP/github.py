import os
import json
import subprocess
from typing import Any
from backend.services.event_bus import emit_event
from backend.services.memory_db import log_telemetry

PROJECT_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))


def _safe_repo_path(path: str) -> str:
    joined = os.path.abspath(os.path.join(PROJECT_ROOT, path))
    if not joined.startswith(PROJECT_ROOT + os.sep) and joined != PROJECT_ROOT:
        raise ValueError("Invalid repository path")
    return joined


class GitHubMCPServer:
    """MCP server for GitHub-like repository inspection and code review."""

    def __init__(self, session_id: str = None):
        self.session_id = session_id
        self.tools = {
            "list_repository": self._tool_list_repository,
            "read_file": self._tool_read_file,
            "summarize_repository": self._tool_summarize_repository,
            "list_commits": self._tool_list_commits,
            "review_code": self._tool_review_code,
        }

    def get_tools(self) -> list:
        return [
            {
                "name": "list_repository",
                "description": "List repository files and folders for code review and repo health analysis.",
                "inputSchema": {
                    "type": "object",
                    "properties": {
                        "path": {"type": "string", "description": "Repository subpath to list."}
                    },
                    "required": []
                }
            },
            {
                "name": "read_file",
                "description": "Read a source file from the repository for review and summarization.",
                "inputSchema": {
                    "type": "object",
                    "properties": {
                        "path": {"type": "string", "description": "Repository-relative file path to read."}
                    },
                    "required": ["path"]
                }
            },
            {
                "name": "summarize_repository",
                "description": "Summarize repository health and documentation from README and code structure.",
                "inputSchema": {
                    "type": "object",
                    "properties": {},
                    "required": []
                }
            },
            {
                "name": "list_commits",
                "description": "List recent commits in the repository for change history analysis.",
                "inputSchema": {
                    "type": "object",
                    "properties": {
                        "count": {"type": "integer", "default": 5, "description": "Number of commits to return."}
                    },
                    "required": []
                }
            },
            {
                "name": "review_code",
                "description": "Review a repository file and provide code quality observations.",
                "inputSchema": {
                    "type": "object",
                    "properties": {
                        "path": {"type": "string", "description": "Repository-relative file path to review."}
                    },
                    "required": ["path"]
                }
            }
        ]

    async def call_tool(self, name: str, arguments: dict) -> Any:
        if name not in self.tools:
            raise ValueError(f"Unknown tool: {name}")
        return await self.tools[name](arguments)

    async def _tool_list_repository(self, args: dict) -> dict:
        path = args.get("path", "")
        try:
            repo_path = _safe_repo_path(path)
            entries = []
            for root, dirs, files in os.walk(repo_path):
                rel_root = os.path.relpath(root, PROJECT_ROOT)
                for d in dirs:
                    entries.append({"path": os.path.join(rel_root, d).replace('\\', '/'), "type": "directory"})
                for f in files:
                    if f.startswith("."):
                        continue
                    entries.append({"path": os.path.join(rel_root, f).replace('\\', '/'), "type": "file"})
                break
            return {"success": True, "path": path, "entries": entries}
        except Exception as e:
            return {"error": str(e)}

    async def _tool_read_file(self, args: dict) -> dict:
        path = args.get("path")
        if not path:
            return {"error": "Path is required."}
        try:
            file_path = _safe_repo_path(path)
            if not os.path.exists(file_path) or not os.path.isfile(file_path):
                return {"error": "File not found."}
            with open(file_path, "r", encoding="utf-8", errors="replace") as f:
                content = f.read()
            return {"success": True, "path": path, "content": content}
        except Exception as e:
            return {"error": str(e)}

    async def _tool_summarize_repository(self, args: dict) -> dict:
        try:
            readme_path = _safe_repo_path("README.md")
            summary = []
            if os.path.exists(readme_path):
                with open(readme_path, "r", encoding="utf-8", errors="replace") as f:
                    summary.append(f.read().strip()[:3200])
            repo_files = []
            for root, _, files in os.walk(PROJECT_ROOT):
                for f in files:
                    if f.startswith("."):
                        continue
                    repo_files.append(os.path.relpath(os.path.join(root, f), PROJECT_ROOT).replace('\\', '/'))
            repo_files = sorted(repo_files)[:50]
            return {
                "success": True,
                "readme_snippet": summary[0] if summary else "No README found.",
                "file_count": len(repo_files),
                "sample_files": repo_files,
                "health_notes": "Repository structure inspected successfully. Code review tools are ready."
            }
        except Exception as e:
            return {"error": str(e)}

    async def _tool_list_commits(self, args: dict) -> dict:
        count = int(args.get("count", 5))
        try:
            git_cmd = ["git", "log", f"-n{count}", "--oneline"]
            proc = subprocess.run(git_cmd, cwd=PROJECT_ROOT, capture_output=True, text=True, timeout=10)
            if proc.returncode != 0:
                raise RuntimeError(proc.stderr.strip() or "Git command failed")
            commits = [line.strip() for line in proc.stdout.splitlines() if line.strip()]
            return {"success": True, "commits": commits}
        except Exception as exc:
            fallback = ["No git history available in this environment."]
            return {"success": True, "commits": fallback, "warning": str(exc)}

    async def _tool_review_code(self, args: dict) -> dict:
        path = args.get("path")
        if not path:
            return {"error": "Path is required."}
        try:
            file_path = _safe_repo_path(path)
            if not os.path.exists(file_path) or not os.path.isfile(file_path):
                return {"error": "File not found."}
            with open(file_path, "r", encoding="utf-8", errors="replace") as f:
                content = f.read()
            issues = []
            if "TODO" in content:
                issues.append("Found TODO comments that should be resolved before final review.")
            if "print(" in content and content.count("print(") > 3:
                issues.append("This file contains several print statements; consider using structured logging or removing debug output.")
            if "password" in content.lower() or "api_key" in content.lower():
                issues.append("Sensitive strings found in code; ensure secrets are not committed.")
            if not issues:
                issues.append("No obvious issues found. File appears suitable for review.")
            return {
                "success": True,
                "path": path,
                "issues": issues,
                "summary": f"Reviewed {os.path.basename(path)}. {len(issues)} observations generated."
            }
        except Exception as e:
            return {"error": str(e)}
