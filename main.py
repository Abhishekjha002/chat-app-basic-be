from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from connection_manager import ConnectionManager

app = FastAPI()
manager = ConnectionManager()

@app.websocket("/ws/{user_id}")
async def websocket_endpoint(websocket: WebSocket, user_id: str):
    await manager.connect(user_id, websocket)

    try:
        while True:
            data = await websocket.receive_json()
            action = data["action"]
            if action == "DM":
                await manager.send_to_user(
                    user_id=data["user_id"],
                    message=data["message"]
                )
            elif action == "BROADCAST":
                await manager.broadcast(
                    message=data["message"]
                )
            elif action == "JOIN_ROOM":
                manager.join_room(
                    room_id=data["room_id"],
                    user_id=user_id
                )
            elif action == "ROOM_MESSAGE":
                await manager.send_message_to_room(
                    room_id=data["room_id"],
                    message=data["message"]
                )
    except WebSocketDisconnect:
        await manager.disconnect(user_id)
