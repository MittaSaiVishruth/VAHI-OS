"""
Filesystem MCP Server - Model Context Protocol server for filesystem operations.
Exposes tools for safe file manipulation within backend/storage directory.
"""

from typing import Any, Optional
from backend.services.file_safety import (
    safe_read_file,
    safe_write_file,
    safe_delete_file,
    safe_list_files,
    safe_search_files,
    get_artifact_dir,
)


class FilesystemMCPServer:
    """MCP server for filesystem operations with safety controls."""
    
    def __init__(self, session_id: str = None):
        self.session_id = session_id
        self.tools = {
            "list_files": self._tool_list_files,
            "read_file": self._tool_read_file,
            "write_file": self._tool_write_file,
            "search_files": self._tool_search_files,
            "delete_file": self._tool_delete_file,
        }
    
    def get_tools(self) -> list:
        """Return list of available tools for MCP schema."""
        return [
            {
                "name": "list_files",
                "description": "List all files in an artifact type directory",
                "inputSchema": {
                    "type": "object",
                    "properties": {
                        "artifact_type": {
                            "type": "string",
                            "enum": ["study", "assignments", "code", "reports", "career"],
                            "description": "Type of artifact directory to list"
                        }
                    },
                    "required": ["artifact_type"]
                }
            },
            {
                "name": "read_file",
                "description": "Read contents of a file from artifact storage",
                "inputSchema": {
                    "type": "object",
                    "properties": {
                        "artifact_type": {
                            "type": "string",
                            "enum": ["study", "assignments", "code", "reports", "career"],
                            "description": "Type of artifact directory"
                        },
                        "filename": {
                            "type": "string",
                            "description": "Name of file to read"
                        }
                    },
                    "required": ["artifact_type", "filename"]
                }
            },
            {
                "name": "write_file",
                "description": "Write content to a file in artifact storage",
                "inputSchema": {
                    "type": "object",
                    "properties": {
                        "artifact_type": {
                            "type": "string",
                            "enum": ["study", "assignments", "code", "reports", "career"],
                            "description": "Type of artifact directory"
                        },
                        "filename": {
                            "type": "string",
                            "description": "Name of file to write"
                        },
                        "content": {
                            "type": "string",
                            "description": "File content as string (will be UTF-8 encoded)"
                        }
                    },
                    "required": ["artifact_type", "filename", "content"]
                }
            },
            {
                "name": "search_files",
                "description": "Search for files matching a regex pattern in artifact directory",
                "inputSchema": {
                    "type": "object",
                    "properties": {
                        "artifact_type": {
                            "type": "string",
                            "enum": ["study", "assignments", "code", "reports", "career"],
                            "description": "Type of artifact directory to search"
                        },
                        "pattern": {
                            "type": "string",
                            "description": "Regex pattern to match filenames"
                        }
                    },
                    "required": ["artifact_type", "pattern"]
                }
            },
            {
                "name": "delete_file",
                "description": "Delete a file from artifact storage",
                "inputSchema": {
                    "type": "object",
                    "properties": {
                        "artifact_type": {
                            "type": "string",
                            "enum": ["study", "assignments", "code", "reports", "career"],
                            "description": "Type of artifact directory"
                        },
                        "filename": {
                            "type": "string",
                            "description": "Name of file to delete"
                        }
                    },
                    "required": ["artifact_type", "filename"]
                }
            }
        ]
    
    async def call_tool(self, name: str, arguments: dict) -> Any:
        """Call a tool by name with arguments."""
        if name not in self.tools:
            raise ValueError(f"Unknown tool: {name}")
        return await self.tools[name](arguments)
    
    async def _tool_list_files(self, args: dict) -> dict:
        """List files in artifact type directory."""
        try:
            artifact_type = args.get("artifact_type")
            if not artifact_type:
                return {"error": "artifact_type required"}
            
            files = safe_list_files(artifact_type)
            return {
                "success": True,
                "artifact_type": artifact_type,
                "count": len(files),
                "files": files
            }
        except Exception as e:
            return {"error": str(e)}
    
    async def _tool_read_file(self, args: dict) -> dict:
        """Read file contents."""
        try:
            artifact_type = args.get("artifact_type")
            filename = args.get("filename")
            if not artifact_type or not filename:
                return {"error": "artifact_type and filename required"}
            
            content = safe_read_file(artifact_type, filename)
            # Try to decode as UTF-8, fallback to base64
            try:
                text = content.decode('utf-8')
            except UnicodeDecodeError:
                import base64
                text = f"[BINARY - base64]\n{base64.b64encode(content).decode('ascii')}"
            
            return {
                "success": True,
                "artifact_type": artifact_type,
                "filename": filename,
                "size": len(content),
                "content": text
            }
        except FileNotFoundError as e:
            return {"error": f"File not found: {e}"}
        except Exception as e:
            return {"error": str(e)}
    
    async def _tool_write_file(self, args: dict) -> dict:
        """Write file contents."""
        try:
            artifact_type = args.get("artifact_type")
            filename = args.get("filename")
            content = args.get("content")
            if not artifact_type or not filename or content is None:
                return {"error": "artifact_type, filename, and content required"}
            
            # Convert string to bytes
            content_bytes = content.encode('utf-8') if isinstance(content, str) else content
            
            safe_path, written = safe_write_file(artifact_type, filename, content_bytes)
            return {
                "success": True,
                "artifact_type": artifact_type,
                "filename": filename,
                "path": safe_path,
                "bytes_written": written
            }
        except Exception as e:
            return {"error": str(e)}
    
    async def _tool_search_files(self, args: dict) -> dict:
        """Search for files matching pattern."""
        try:
            artifact_type = args.get("artifact_type")
            pattern = args.get("pattern")
            if not artifact_type or not pattern:
                return {"error": "artifact_type and pattern required"}
            
            matches = safe_search_files(artifact_type, pattern)
            return {
                "success": True,
                "artifact_type": artifact_type,
                "pattern": pattern,
                "count": len(matches),
                "matches": matches
            }
        except Exception as e:
            return {"error": str(e)}
    
    async def _tool_delete_file(self, args: dict) -> dict:
        """Delete a file."""
        try:
            artifact_type = args.get("artifact_type")
            filename = args.get("filename")
            if not artifact_type or not filename:
                return {"error": "artifact_type and filename required"}
            
            deleted = safe_delete_file(artifact_type, filename)
            return {
                "success": deleted,
                "artifact_type": artifact_type,
                "filename": filename,
                "deleted": deleted
            }
        except Exception as e:
            return {"error": str(e)}
