import json
import urllib.parse
import urllib.request
from typing import Any
from backend.services.event_bus import emit_event
from backend.services.memory_db import log_telemetry

class YouTubeMCPServer:
    """MCP server for YouTube-style study and relaxation recommendations."""

    def __init__(self, session_id: str = None):
        self.session_id = session_id
        self.tools = {
            "search_videos": self._tool_search_videos,
        }

    def get_tools(self) -> list:
        return [
            {
                "name": "search_videos",
                "description": "Search for YouTube videos related to study topics or relaxation content.",
                "inputSchema": {
                    "type": "object",
                    "properties": {
                        "query": {"type": "string", "description": "Search query text."},
                        "limit": {"type": "integer", "default": 5, "description": "Maximum number of videos."}
                    },
                    "required": ["query"]
                }
            }
        ]

    async def call_tool(self, name: str, arguments: dict) -> Any:
        if name not in self.tools:
            raise ValueError(f"Unknown tool: {name}")
        return await self.tools[name](arguments)

    async def _tool_search_videos(self, args: dict) -> dict:
        query = args.get("query")
        limit = int(args.get("limit", 5))
        if not query:
            return {"error": "query is required"}

        query_text = query.strip()
        results = []

        # Try to use DuckDuckGo site search for YouTube results
        ddg_query = f"{query_text} site:youtube.com"
        url = "https://api.duckduckgo.com/?" + urllib.parse.urlencode({
            "q": ddg_query,
            "format": "json",
            "no_html": 1,
            "skip_disambig": 1,
        })

        try:
            with urllib.request.urlopen(url, timeout=10) as res:
                data = json.loads(res.read().decode("utf-8", errors="ignore"))
                topics = data.get("RelatedTopics", [])
                for topic in topics:
                    if len(results) >= limit:
                        break
                    if isinstance(topic, dict):
                        text = topic.get("Text") or ""
                        first_url = topic.get("FirstURL") or ""
                        if "youtube.com/watch" in first_url:
                            results.append({
                                "title": text.split(" - ")[0][:120],
                                "channel": "YouTube",
                                "url": first_url,
                                "duration": "unknown",
                                "snippet": text[:240],
                                "source": "DuckDuckGo"
                            })
                    elif isinstance(topic, list):
                        for sub in topic:
                            if len(results) >= limit:
                                break
                            text = sub.get("Text") or ""
                            first_url = sub.get("FirstURL") or ""
                            if "youtube.com/watch" in first_url:
                                results.append({
                                    "title": text.split(" - ")[0][:120],
                                    "channel": "YouTube",
                                    "url": first_url,
                                    "duration": "unknown",
                                    "snippet": text[:240],
                                    "source": "DuckDuckGo"
                                })
        except Exception:
            pass

        if not results:
            # Fallback curated playlist results
            results = [
                {
                    "title": "Lofi Jazz Study Beats",
                    "channel": "Lofi Girl",
                    "url": "https://www.youtube.com/watch?v=jfKfPfyJRdk",
                    "duration": "3:00:00",
                    "snippet": "Ambient study music with chill jazz and soft instrumental vibes.",
                    "source": "Curated"
                },
                {
                    "title": "Crash Course Statistics",
                    "channel": "CrashCourse",
                    "url": "https://www.youtube.com/watch?v=5cNNGkMZmjE",
                    "duration": "14:28",
                    "snippet": "A short statistics lecture perfect for a quick study session.",
                    "source": "Curated"
                }
            ][:limit]

        log_telemetry(
            session_id=self.session_id,
            agent_name="YouTubeMCPServer",
            action="SearchVideos",
            input_data={"query": query_text, "limit": limit},
            output_data={"results_count": len(results)}
        )

        emit_event("mcp_call", "YouTubeMCPServer", "SearchVideos", self.session_id, {
            "service": "youtube",
            "query": query_text,
            "results_count": len(results)
        })

        return {"success": True, "query": query_text, "videos": results[:limit]}
