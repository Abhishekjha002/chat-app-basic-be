"""
This class handles below operations: 
1. Connection LifeCycle -> Connect or Disconnect
2. Direct Message
3. Broadcast messages
4. Room Management
"""
from typing import Dict, Set
from fastapi import WebSocket

class ConnectionManager:

    def __init__(self):
        self.user_connections : Dict[str, WebSocket] = {}
        self.rooms: Dict[str, Set[str]] = {}

    # Connection Lifecycle
    async def connect(self, user_id: str, websocket: WebSocket):
        await websocket.accept()
        self.user_connections[user_id] = websocket
    
    def disconnect(self, user_id: str):
        if user_id in self.user_connections:
            self.user_connections.pop(user_id)

        for room_id in self.rooms:
            self.leave_room(room_id, user_id)  

    # Direct Message
    async def send_to_user(self, user_id: str, message: str):
        if user_id not in self.user_connections: # user with that id is not present
            return
        await self.user_connections[user_id].send_text(message)
    
    # Broadcast messages
    async def broadcast(self, message: str):
        for user_id in self.user_connections:
            await self.send_to_user(user_id, message)

    # Room Management
    def join_room(self, room_id: str, user_id: str):
        if room_id not in self.rooms:
            self.rooms[room_id] = set()
        self.rooms[room_id].add(user_id)

    async def send_message_to_room(self, room_id: str, message: str):
        if room_id not in self.rooms: # Room with that id is not present
            return
        for user_id in self.rooms[room_id]:
            await self.send_to_user(user_id, message)
        
    def leave_room(self, room_id: str, user_id: str):
        if user_id in self.rooms[room_id]:
            self.rooms[room_id].remove(user_id)
