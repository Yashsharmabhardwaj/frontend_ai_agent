import json
import asyncio
from typing import Dict, Set, Optional
from datetime import datetime

from fastapi import WebSocket

from app.core.redis import get_redis, publish_message, subscribe_channel


class WebSocketManager:
    """Manage WebSocket connections with Redis pub/sub for multi-instance scaling."""
    
    def __init__(self):
        self.active_connections: Dict[str, WebSocket] = {}
        self.user_channels: Dict[str, Set[str]] = {}  # session_id -> set of channels
        self.channel_sessions: Dict[str, Set[str]] = {}  # channel -> set of session_ids
        self._redis_subscriber = None
        self._running = False
    
    async def connect(self, websocket: WebSocket, session_id: str):
        """Accept WebSocket connection."""
        await websocket.accept()
        self.active_connections[session_id] = websocket
        self.user_channels[session_id] = set()
    
    async def disconnect(self, session_id: str):
        """Clean up disconnected session."""
        if session_id in self.active_connections:
            del self.active_connections[session_id]
        
        # Remove from all channels
        channels = self.user_channels.get(session_id, set())
        for channel in channels:
            if channel in self.channel_sessions:
                self.channel_sessions[channel].discard(session_id)
        
        if session_id in self.user_channels:
            del self.user_channels[session_id]
    
    async def subscribe(self, session_id: str, channel: str):
        """Subscribe session to channel."""
        if session_id not in self.user_channels:
            return
        
        self.user_channels[session_id].add(channel)
        
        if channel not in self.channel_sessions:
            self.channel_sessions[channel] = set()
        self.channel_sessions[channel].add(session_id)
    
    async def unsubscribe(self, session_id: str, channel: str):
        """Unsubscribe session from channel."""
        if session_id in self.user_channels:
            self.user_channels[session_id].discard(channel)
        
        if channel in self.channel_sessions:
            self.channel_sessions[channel].discard(session_id)
    
    async def broadcast_to_channel(self, channel: str, message: dict):
        """Broadcast message to all sessions in channel via Redis."""
        # Publish to Redis for cross-instance broadcast
        await publish_message(f"ws:{channel}", {
            "channel": channel,
            "message": message,
            "timestamp": datetime.utcnow().isoformat()
        })
    
    async def send_personal_message(self, session_id: str, message: dict):
        """Send message to specific session."""
        if session_id in self.active_connections:
            await self.active_connections[session_id].send_json(message)
    
    async def _handle_redis_messages(self):
        """Subscribe to Redis and forward messages to local connections."""
        pubsub = await subscribe_channel("ws:*")
        
        async for message in pubsub.listen():
            if message["type"] == "message":
                try:
                    data = json.loads(message["data"])
                    channel = data.get("channel")
                    msg = data.get("message")
                    
                    # Send to all local connections subscribed to this channel
                    sessions = self.channel_sessions.get(channel, set())
                    for session_id in list(sessions):
                        if session_id in self.active_connections:
                            try:
                                await self.active_connections[session_id].send_json(msg)
                            except Exception:
                                # Connection likely closed
                                await self.disconnect(session_id)
                except Exception:
                    pass
    
    async def start_redis_listener(self):
        """Start Redis pub/sub listener in background."""
        if self._running:
            return
        
        self._running = True
        try:
            await self._handle_redis_messages()
        finally:
            self._running = False
    
    async def stop(self):
        """Stop manager and close connections."""
        self._running = False
        for session_id in list(self.active_connections.keys()):
            await self.disconnect(session_id)


# Singleton instance
websocket_manager = WebSocketManager()
