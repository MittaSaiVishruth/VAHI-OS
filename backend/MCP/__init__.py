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
    # Prefer the lowercase package (actual implementation). Also register an
    # uppercase `backend.MCP` alias so imports that use that casing still work
    # (helps on case-insensitive platforms and with older code).
    module_path = f"backend.mcp.{module_name}"
    try:
        module = importlib.import_module(module_path)
    except ModuleNotFoundError as exc:
        exc_name = str(exc.name) if exc.name is not None else ""
        if exc_name == module_path or exc_name.startswith("backend.mcp"):
            continue
        raise
    sys.modules[f"backend.mcp.{module_name}"] = module
    # also register uppercase alias
    sys.modules.setdefault(f"backend.MCP.{module_name}", module)

from backend.mcp.filesystem import FilesystemMCPServer

__all__ = ["FilesystemMCPServer"]
