from typing import Dict, List, Optional, Any


class Item:
    def __init__(self, item_id: str, name: str, description: str, can_pickup: bool = True, 
                 use_room: Optional[str] = None, use_effect: Optional[Dict] = None):
        self.item_id = item_id
        self.name = name
        self.description = description
        self.can_pickup = can_pickup
        self.use_room = use_room
        self.use_effect = use_effect or {}

    def to_dict(self) -> Dict:
        return {
            "item_id": self.item_id,
            "name": self.name,
            "description": self.description,
            "can_pickup": self.can_pickup,
            "use_room": self.use_room,
            "use_effect": self.use_effect
        }

    @classmethod
    def from_dict(cls, data: Dict) -> "Item":
        return cls(
            item_id=data["item_id"],
            name=data["name"],
            description=data["description"],
            can_pickup=data["can_pickup"],
            use_room=data.get("use_room"),
            use_effect=data.get("use_effect", {})
        )


class Room:
    def __init__(self, room_id: str, name: str, description: str, 
                 connections: Dict[str, str], items: List[Item], 
                 secrets: List[Dict], locked_doors: Dict[str, Dict] = None):
        self.room_id = room_id
        self.name = name
        self.description = description
        self.connections = connections
        self.items = items
        self.secrets = secrets
        self.locked_doors = locked_doors or {}

    def get_available_exits(self, game_state: Dict) -> Dict[str, str]:
        available = {}
        for direction, room_id in self.connections.items():
            lock_info = self.locked_doors.get(direction)
            if lock_info:
                if game_state.get("unlocked_doors", {}).get(lock_info["lock_id"], False):
                    available[direction] = room_id
                else:
                    available[direction + " (锁住)"] = room_id
            else:
                available[direction] = room_id
        return available

    def to_dict(self) -> Dict:
        return {
            "room_id": self.room_id,
            "name": self.name,
            "description": self.description,
            "connections": self.connections,
            "items": [item.to_dict() for item in self.items],
            "secrets": self.secrets,
            "locked_doors": self.locked_doors
        }

    @classmethod
    def from_dict(cls, data: Dict) -> "Room":
        return cls(
            room_id=data["room_id"],
            name=data["name"],
            description=data["description"],
            connections=data["connections"],
            items=[Item.from_dict(item_data) for item_data in data["items"]],
            secrets=data["secrets"],
            locked_doors=data.get("locked_doors", {})
        )
