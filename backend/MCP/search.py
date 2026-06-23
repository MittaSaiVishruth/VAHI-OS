import json
import urllib.parse
import urllib.request
from typing import Any
from backend.services.event_bus import emit_event
from backend.services.memory_db import log_telemetry

class SearchMCPServer:
    """MCP server for free web search using DuckDuckGo."""

    def __init__(self, session_id: str = None):
        self.session_id = session_id
        self.tools = {
            "search_web": self._tool_search_web,
        }

    def get_tools(self) -> list:
        return [
            {
                "name": "search_web",
                "description": "Perform a free web search using DuckDuckGo and return title, url, snippet, and source.",
                "inputSchema": {
                    "type": "object",
                    "properties": {
                        "query": {"type": "string", "description": "Search query text."},
                        "limit": {"type": "integer", "default": 5, "description": "Maximum number of results."}
                    },
                    "required": ["query"]
                }
            }
        ]

    async def call_tool(self, name: str, arguments: dict) -> Any:
        if name not in self.tools:
            raise ValueError(f"Unknown tool: {name}")
        return await self.tools[name](arguments)

    async def _tool_search_web(self, args: dict) -> dict:
        query = args.get("query")
        limit = int(args.get("limit", 5))
        if not query:
            return {"error": "query is required"}

        query_text = query.strip()
        url = "https://api.duckduckgo.com/?" + urllib.parse.urlencode({
            "q": query_text,
            "format": "json",
            "no_html": 1,
            "skip_disambig": 1,
        })

        results = []
        try:
            with urllib.request.urlopen(url, timeout=10) as res:
                body = res.read().decode("utf-8", errors="ignore")
                data = json.loads(body)
                topics = data.get("RelatedTopics", [])
                for topic in topics:
                    if len(results) >= limit:
                        break
                    if isinstance(topic, dict):
                        text = topic.get("Text") or ""
                        first_url = topic.get("FirstURL") or ""
                        if first_url:
                            results.append({
                                "title": text.split(" - ")[0][:120],
                                "url": first_url,
                                "snippet": text[:240],
                                "source": "DuckDuckGo"
                            })
                    elif isinstance(topic, list):
                        for sub in topic:
                            if len(results) >= limit:
                                break
                            text = sub.get("Text") or ""
                            first_url = sub.get("FirstURL") or ""
                            if first_url:
                                results.append({
                                    "title": text.split(" - ")[0][:120],
                                    "url": first_url,
                                    "snippet": text[:240],
                                    "source": "DuckDuckGo"
                                })
                if not results and data.get("AbstractURL"):
                    results.append({
                        "title": data.get("Heading", query_text),
                        "url": data.get("AbstractURL"),
                        "snippet": data.get("AbstractText", ""),
                        "source": "DuckDuckGo"
                    })
        except Exception as e:
            results = [
                {
                    "title": f"Fallback search result for {query_text}",
                    "url": f"https://duckduckgo.com/?q={urllib.parse.quote(query_text)}",
                    "snippet": "Could not retrieve live search results. Showing fallback reference link.",
                    "source": "Fallback"
                }
            ]

        log_telemetry(
            session_id=self.session_id,
            agent_name="SearchMCPServer",
            action="SearchWeb",
            input_data={"query": query_text, "limit": limit},
            output_data={"results_count": len(results)}
        )

        emit_event("mcp_call", "SearchMCPServer", "SearchWeb", self.session_id, {
            "service": "web_search",
            "query": query_text,
            "results_count": len(results)
        })

        return {"success": True, "query": query_text, "results": results[:limit]}
