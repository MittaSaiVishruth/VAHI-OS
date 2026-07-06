"""
VAHI OS Backend Package
"""

import importlib
import sys

# Compatibility shim so both backend.mcp and backend.MCP resolve to the same implementation.
try:
    _mcp_pkg = importlib.import_module("backend.MCP")
except Exception:
    _mcp_pkg = None
else:
    sys.modules.setdefault("backend.mcp", _mcp_pkg)
    for _module_name in [
        "filesystem",
        "github",
        "search",
        "youtube",
        "local_knowledge",
        "gmail",
        "calendar",
        "gateway",
    ]:
        try:
            sys.modules.setdefault(
                f"backend.mcp.{_module_name}",
                importlib.import_module(f"backend.MCP.{_module_name}"),
            )
        except Exception:
            continue
