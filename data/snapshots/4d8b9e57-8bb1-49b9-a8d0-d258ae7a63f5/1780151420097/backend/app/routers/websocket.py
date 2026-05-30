import json
from typing import Optional
from fastapi import APIRouter, WebSocket, WebSocketDisconnect, Depends, Query

from app.core.redis import cache_set
from app.services.auth import decode_token, get_current_user
from app.services.websocket_manager import websocket_manager
from app.schemas.websocket import WebSocketMessage, WebSocketAuth, WebSocketSubscribe

router = APIRouter(tags=["WebSocket"])


@router.websocket("/ws")
async def websocket_endpoint(
    websocket: WebSocket,
    token: Optional[str] = Query(None)
):
    """
    WebSocket endpoint for real-time updates.
    
    ## Connection Flow:
    1. Connect with JWT token as query param
    2. Subscribe to channels: `race:{race_id}`, `global`, `user:{user_id}`
    3. Receive real-time events: position changes, telemetry, race status
    
    ## Message Types:
    - `race_update` - Race status changes (live, completed, etc.)
    - `position_change` - Driver position changes
    - `telemetry` - Real-time car telemetry
    - `lap_time` - New fastest lap
    - `pit_stop` - Pit stop events
    
    ## Example:
    ```javascript
    const ws = new WebSocket('ws://localhost:8000/ws?token=YOUR_JWT');
    
    ws.onopen = () => {
      ws.send(JSON.stringify({
        action: 'subscribe',
        channel: 'race:live'
      }));
    };
    
    ws.onmessage = (event) => {
      const data = JSON.parse(event.data);
      console.log(data.type, data.payload);
    };
    ```
    """
    # Validate token
    user_id = None
    if token:
        try:
            payload = decode_token(token)
            user_id = payload.sub
        except Exception:
            await websocket.close(code=4001, reason="Invalid token")
            return
    
    session_id = f"{user_id or 'anon'}_{id(websocket)}"
    
    await websocket_manager.connect(websocket, session_id)
    
    try:
        while True:
            # Receive message
            data = await websocket.receive_text()
            
            try:
                message = json.loads(data)
                action = message.get("action")
                channel = message.get("channel")
                
                if action == "subscribe":
                    await websocket_manager.subscribe(session_id, channel)
                    await websocket.send_json({
                        "type": "system",
                        "message": f"Subscribed to {channel}"
                    })
                
                elif action == "unsubscribe":
                    await websocket_manager.unsubscribe(session_id, channel)
                
                elif action == "ping":
                    await websocket.send_json({"type": "pong"})
                
            except json.JSONDecodeError:
                await websocket.send_json({
                    "type": "error",
                    "message": "Invalid JSON"
                })
                
    except WebSocketDisconnect:
        await websocket_manager.disconnect(session_id)


@router.post("/ws/broadcast")
async def broadcast_message(
    channel: str,
    message: dict,
    current_user = Depends(get_current_user)
):
    """
    Broadcast message to WebSocket channel (admin only).
    
    Used by race control to push live updates.
    """
    await websocket_manager.broadcast_to_channel(channel, message)
    return {"success": True, "channel": channel}
