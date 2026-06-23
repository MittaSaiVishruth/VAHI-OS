import asyncio
import json
from typing import Any, Dict, List

class EventBus:
    def __init__(self):
        self._subscribers: List[asyncio.Queue] = []

    def register(self) -> asyncio.Queue:
        queue = asyncio.Queue()
        self._subscribers.append(queue)
        return queue

    def unregister(self, queue: asyncio.Queue):
        try:
            self._subscribers.remove(queue)
        except ValueError:
            pass

    def publish(self, event: Dict[str, Any]):
        """Publish an event to all subscribers in a thread-safe manner."""
        for queue in list(self._subscribers):
            try:
                loop = asyncio.get_running_loop()
            except RuntimeError:
                loop = None

            if loop is not None:
                loop.call_soon_threadsafe(queue.put_nowait, event)
            else:
                try:
                    queue.put_nowait(event)
                except Exception:
                    pass

# Shared EventBus instance used by all backend services
event_bus = EventBus()


def publish_event(event: Dict[str, Any]):
    event_bus.publish(event)


def subscribe_events() -> asyncio.Queue:
    return event_bus.register()


def unsubscribe_events(queue: asyncio.Queue):
    event_bus.unregister(queue)


def emit_event(event_type: str, agent: str, action: str, session_id: str = None, details: dict = None):
    payload = {
        "event_type": event_type,
        "agent": agent,
        "action": action,
        "session_id": session_id,
        "timestamp": asyncio.get_event_loop().time() if False else None,
        "details": details or {},
    }
    # Use ISO timestamp here by default
    from datetime import datetime
    payload["timestamp"] = datetime.utcnow().isoformat() + "Z"
    publish_event(payload)
    return payload
