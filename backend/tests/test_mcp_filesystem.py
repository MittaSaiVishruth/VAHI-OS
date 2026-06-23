import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from backend.main import app
from backend.services.memory_db import init_db
from fastapi.testclient import TestClient

client = TestClient(app)

class TestFilesystemMCP(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        init_db()

    def test_mcp_filesystem_tools_list(self):
        res = client.get("/api/mcp/filesystem/tools")
        self.assertEqual(res.status_code, 200)
        data = res.json()
        self.assertIsInstance(data, list)
        self.assertTrue(any(tool["name"] == "list_files" for tool in data))
        self.assertTrue(any(tool["name"] == "read_file" for tool in data))

    def test_mcp_filesystem_tool_call_validation(self):
        valid_call = {
            "tool_name": "list_files",
            "arguments": {"artifact_type": "study"}
        }
        res = client.post("/api/mcp/filesystem/call", json=valid_call)
        self.assertEqual(res.status_code, 200)
        data = res.json()
        self.assertTrue(data.get("success"))
        self.assertEqual(data.get("artifact_type"), "study")

    def test_mcp_filesystem_tool_call_invalid_tool(self):
        res = client.post("/api/mcp/filesystem/call", json={"tool_name": "unknown_tool", "arguments": {}})
        self.assertEqual(res.status_code, 400)
        self.assertIn("Unknown tool", res.json()["detail"])

    def test_mcp_filesystem_tool_call_missing_arguments(self):
        res = client.post("/api/mcp/filesystem/call", json={"tool_name": "read_file", "arguments": {"artifact_type": "study"}})
        self.assertEqual(res.status_code, 200)
        data = res.json()
        self.assertIn("error", data)
        self.assertIn("filename required", data["error"])

    def test_storage_artifacts_invalid_type(self):
        res = client.get("/api/storage/artifacts/unsafe_type")
        self.assertEqual(res.status_code, 400)
        self.assertIn("Invalid artifact type", res.json()["detail"])
