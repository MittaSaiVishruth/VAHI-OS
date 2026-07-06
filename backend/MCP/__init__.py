"""Compatibility package for lowercase backend.mcp imports."""

import importlib
import sys

for module_name in [
    "filesystem",
    "github",
    "search",
    "youtube",
    "local_knowledge",
    "gmail",
    "calendar",
    "gateway",
]:
    module_path = f"backend.MCP.{module_name}"
    try:
        module = importlib.import_module(module_path)
    except ModuleNotFoundError as exc:
        exc_name = str(exc.name) if exc.name is not None else ""
        if exc_name == module_path or exc_name.startswith("backend.MCP"):
            continue
        raise
    sys.modules[f"backend.mcp.{module_name}"] = module

from backend.MCP.filesystem import FilesystemMCPServer

__all__ = ["FilesystemMCPServer"]
