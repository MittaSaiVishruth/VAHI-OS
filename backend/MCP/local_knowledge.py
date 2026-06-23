import os
import json
import re
import uuid
from typing import Any, Dict, List
from backend.services.memory_db import log_telemetry
from backend.services.event_bus import emit_event
from backend.services.file_safety import get_base_storage_dir
from PyPDF2 import PdfReader

KNOWLEDGE_DIR = os.path.join(get_base_storage_dir(), "local_knowledge")
INDEX_FILE = os.path.join(KNOWLEDGE_DIR, "index.json")
CHUNK_SIZE = 400


def _ensure_knowledge_storage():
    os.makedirs(KNOWLEDGE_DIR, exist_ok=True)
    if not os.path.exists(INDEX_FILE):
        with open(INDEX_FILE, "w", encoding="utf-8") as f:
            json.dump({"documents": {}}, f)


def _load_index() -> Dict[str, Any]:
    _ensure_knowledge_storage()
    with open(INDEX_FILE, "r", encoding="utf-8") as f:
        return json.load(f)


def _save_index(data: Dict[str, Any]):
    _ensure_knowledge_storage()
    with open(INDEX_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)


def _chunk_text(text: str) -> List[str]:
    words = text.split()
    chunks = []
    current = []
    for word in words:
        current.append(word)
        if len(" ".join(current)) >= CHUNK_SIZE:
            chunks.append(" ".join(current).strip())
            current = []
    if current:
        chunks.append(" ".join(current).strip())
    return chunks


def _extract_text_from_pdf(file_path: str) -> str:
    reader = PdfReader(file_path)
    pages = [page.extract_text() or "" for page in reader.pages]
    return "\n\n".join(pages)


def _normalize(text: str) -> str:
    return re.sub(r"\s+", " ", text.strip().lower())


class LocalKnowledgeMCPServer:
    """MCP server for local knowledge ingestion and retrieval."""

    def __init__(self, session_id: str = None):
        self.session_id = session_id
        self.tools = {
            "ingest_document": self._tool_ingest_document,
            "list_documents": self._tool_list_documents,
            "delete_document": self._tool_delete_document,
            "search_documents": self._tool_search_documents,
            "retrieve_chunks": self._tool_retrieve_chunks,
        }

    def get_tools(self) -> list:
        return [
            {
                "name": "ingest_document",
                "description": "Ingest a text, markdown, or PDF document into the local knowledge index.",
                "inputSchema": {
                    "type": "object",
                    "properties": {
                        "source_name": {"type": "string", "description": "A human-friendly name for the document."},
                        "content": {"type": "string", "description": "Text content to ingest."},
                        "file_path": {"type": "string", "description": "Optional path to a PDF or text file."}
                    },
                    "required": ["source_name"]
                }
            },
            {
                "name": "list_documents",
                "description": "List documents currently indexed in local knowledge.",
                "inputSchema": {"type": "object", "properties": {}, "required": []}
            },
            {
                "name": "delete_document",
                "description": "Delete a document from local knowledge index.",
                "inputSchema": {"type": "object", "properties": {"document_id": {"type": "string"}}, "required": ["document_id"]}
            },
            {
                "name": "search_documents",
                "description": "Search local knowledge for relevant chunks by query.",
                "inputSchema": {
                    "type": "object",
                    "properties": {
                        "query": {"type": "string"},
                        "top_k": {"type": "integer", "default": 5}
                    },
                    "required": ["query"]
                }
            },
            {
                "name": "retrieve_chunks",
                "description": "Retrieve top-k relevant document chunks from local knowledge.",
                "inputSchema": {
                    "type": "object",
                    "properties": {
                        "query": {"type": "string"},
                        "top_k": {"type": "integer", "default": 5}
                    },
                    "required": ["query"]
                }
            }
        ]

    async def call_tool(self, name: str, arguments: dict) -> Any:
        if name not in self.tools:
            raise ValueError(f"Unknown tool: {name}")
        return await self.tools[name](arguments)

    async def _tool_ingest_document(self, args: dict) -> dict:
        source_name = args.get("source_name")
        content = args.get("content")
        file_path = args.get("file_path")
        if not source_name:
            return {"error": "source_name is required"}

        if file_path and os.path.exists(file_path):
            ext = os.path.splitext(file_path)[1].lower()
            if ext == ".pdf":
                content = _extract_text_from_pdf(file_path)
            else:
                with open(file_path, "r", encoding="utf-8", errors="replace") as f:
                    content = f.read()

        if not content:
            return {"error": "No content available to ingest"}

        index = _load_index()
        doc_id = str(uuid.uuid4())
        chunks = _chunk_text(content)
        index["documents"][doc_id] = {
            "document_id": doc_id,
            "source_name": source_name,
            "content_preview": content[:240],
            "chunk_count": len(chunks),
            "chunks": chunks,
            "source_path": file_path,
        }
        _save_index(index)

        log_telemetry(
            session_id=self.session_id,
            agent_name="LocalKnowledgeMCPServer",
            action="IngestDocument",
            input_data={"source_name": source_name, "chunk_count": len(chunks)},
            output_data={"document_id": doc_id}
        )
        emit_event("mcp_call", "LocalKnowledgeMCPServer", "IngestDocument", self.session_id, {
            "service": "local_knowledge",
            "document_id": doc_id,
            "source_name": source_name,
            "chunk_count": len(chunks)
        })
        return {"success": True, "document_id": doc_id, "chunk_count": len(chunks)}

    async def _tool_list_documents(self, args: dict) -> dict:
        index = _load_index()
        documents = [
            {"document_id": doc_id, "source_name": doc["source_name"], "chunk_count": doc["chunk_count"]}
            for doc_id, doc in index.get("documents", {}).items()
        ]
        return {"success": True, "documents": documents}

    async def _tool_delete_document(self, args: dict) -> dict:
        document_id = args.get("document_id")
        if not document_id:
            return {"error": "document_id required"}
        index = _load_index()
        if document_id not in index.get("documents", {}):
            return {"error": "Document not found"}
        del index["documents"][document_id]
        _save_index(index)
        return {"success": True, "document_id": document_id}

    async def _tool_search_documents(self, args: dict) -> dict:
        query = args.get("query")
        top_k = int(args.get("top_k", 5))
        if not query:
            return {"error": "query is required"}
        norm_query = _normalize(query)
        index = _load_index()
        matches = []
        for doc_id, doc in index.get("documents", {}).items():
            score = 0
            for chunk in doc.get("chunks", []):
                normalized = _normalize(chunk)
                if all(term in normalized for term in norm_query.split()):
                    score += 1
            if score > 0:
                matches.append({
                    "document_id": doc_id,
                    "source_name": doc["source_name"],
                    "score": score,
                    "content_preview": doc["content_preview"]
                })
        matches.sort(key=lambda item: item["score"], reverse=True)
        return {"success": True, "query": query, "results": matches[:top_k]}

    async def _tool_retrieve_chunks(self, args: dict) -> dict:
        query = args.get("query")
        top_k = int(args.get("top_k", 5))
        if not query:
            return {"error": "query is required"}
        norm_query = _normalize(query)
        index = _load_index()
        scored = []
        for doc_id, doc in index.get("documents", {}).items():
            for chunk in doc.get("chunks", []):
                normalized = _normalize(chunk)
                score = sum(1 for term in norm_query.split() if term in normalized)
                if score > 0:
                    scored.append({
                        "document_id": doc_id,
                        "source_name": doc["source_name"],
                        "score": score,
                        "chunk": chunk[:500]
                    })
        scored.sort(key=lambda item: item["score"], reverse=True)
        return {"success": True, "query": query, "chunks": scored[:top_k]}
