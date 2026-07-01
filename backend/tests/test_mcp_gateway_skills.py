import os
import sys
import unittest
import uuid

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from backend.main import app
from backend.services.memory_db import init_db
from fastapi.testclient import TestClient

client = TestClient(app)

class TestMCPGatewayAndSkillsAPI(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        init_db()

    def test_list_mcp_tools(self):
        res = client.get("/api/mcp/tools")
        self.assertEqual(res.status_code, 200)
        tools = res.json()
        self.assertIsInstance(tools, list)
        self.assertTrue(any(t["name"] == "list_files" for t in tools))
        self.assertTrue(any(t["name"] == "search_web" for t in tools))

    def test_call_mcp_tool_invalid_tool(self):
        res = client.post("/api/mcp/call", json={"tool_name": "unknown_tool", "arguments": {}})
        self.assertEqual(res.status_code, 400)
        self.assertIn("Unknown MCP tool", res.json()["detail"])

    def test_call_search_web_tool(self):
        payload = {
            "tool_name": "search_web",
            "arguments": {"query": "python programming", "limit": 1}
        }
        res = client.post("/api/mcp/call", json=payload)
        self.assertEqual(res.status_code, 200)
        data = res.json()
        result_data = data.get("result", data)
        self.assertTrue(result_data.get("success"))
        self.assertEqual(result_data.get("query"), "python programming")
        self.assertIn("results", result_data)

    def test_list_skills_endpoint(self):
        res = client.get("/api/skills")
        self.assertEqual(res.status_code, 200)
        skills = res.json()
        self.assertIsInstance(skills, list)
        self.assertTrue(any(skill.get("name") == "study_planning" for skill in skills))

    def test_get_skill_by_name(self):
        res = client.get("/api/skills/study_planning")
        self.assertEqual(res.status_code, 200)
        skill = res.json()
        self.assertEqual(skill.get("name"), "study_planning")
        self.assertIn("description", skill)

    def test_get_missing_skill_returns_404(self):
        res = client.get("/api/skills/nonexistent_skill")
        self.assertEqual(res.status_code, 404)
        self.assertIn("Skill not found", res.json()["detail"])
