import os
import sys
import unittest
import uuid

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from backend.main import app
from backend.services.memory_db import init_db, add_artifact, get_artifact, list_artifacts, delete_artifact
from fastapi.testclient import TestClient

client = TestClient(app)

class TestArtifactsAPI(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        init_db()

    def test_artifact_lifecycle(self):
        artifact_id = str(uuid.uuid4())
        title = "Test Artifact"
        a_type = "Reports"
        generated_by_agent = "UnitTestAgent"
        timestamp = "2026-06-23T12:00:00Z"
        file_bytes = b"Hello, world!"
        filename = f"{artifact_id}_result.txt"

        aid = add_artifact(
            artifact_id=artifact_id,
            title=title,
            a_type=a_type,
            generated_by_agent=generated_by_agent,
            timestamp=timestamp,
            evaluation_score=0.8,
            tools_used=["unit_test"],
            provenance={"source": "test"},
            file_bytes=file_bytes,
            filename=filename,
            metadata={"intent": "test"}
        )
        self.assertIsNotNone(aid)

        artifact = get_artifact(artifact_id)
        self.assertIsNotNone(artifact)
        self.assertEqual(artifact["title"], title)
        self.assertEqual(artifact["type"], a_type)
        self.assertIsNotNone(artifact["file_path"])

        self.assertTrue(os.path.exists(artifact["file_path"]))

        res = client.get(f"/api/artifacts/{artifact_id}/file")
        self.assertEqual(res.status_code, 200)
        data = res.json()
        self.assertEqual(data["artifact_id"], artifact_id)
        self.assertEqual(data["filename"], filename)
        self.assertIn("content", data)
        self.assertEqual(data["content"], file_bytes.decode("utf-8"))

        list_res = client.get("/api/artifacts?type=Reports")
        self.assertEqual(list_res.status_code, 200)
        artifacts = list_res.json()
        self.assertTrue(any(a["artifact_id"] == artifact_id for a in artifacts))

        delete_res = client.delete(f"/api/artifacts/{artifact_id}")
        self.assertEqual(delete_res.status_code, 200)
        self.assertEqual(delete_res.json()["success"], True)

        artifact_deleted = get_artifact(artifact_id)
        self.assertIsNone(artifact_deleted)
