import json
import os
from typing import Dict, List, Optional, Any, Tuple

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


class EscapeGame:
    SAVE_FILE = "savegame.json"
    
    def __init__(self):
        self.rooms: Dict[str, Room] = {}
        self.current_room: str = ""
        self.inventory: List[Item] = []
        self.game_state: Dict[str, Any] = {
            "unlocked_doors": {},
            "found_secrets": [],
            "used_items": [],
            "solved_puzzles": [],
            "story_branch": 0
        }
        self._init_rooms()

    def _init_rooms(self):
        living_room = Room(
            room_id="living_room",
            name="客厅",
            description="你醒来发现自己在一个陌生的客厅里。\n"
                       "房间里光线昏暗，只有一盏台灯发出微弱的光。\n"
                       "你看到：一个旧沙发、一张茶几、一个书架、一扇门通往北边的走廊。\n"
                       "【提示】仔细观察房间，寻找可能的线索。",
            connections={
                "北": "corridor",
                "东": "study"
            },
            items=[
                Item(
                    item_id="old_photo",
                    name="旧照片",
                    description="一张泛黄的全家福照片，背面写着：'1998年7月14日'。\n"
                               "照片上有四个人：一对夫妇和两个孩子。\n"
                               "注意：日期中的数字可能暗示着什么...",
                    can_pickup=True
                ),
                Item(
                    item_id="broken_clock",
                    name="坏钟",
                    description="一个古老的挂钟，指针停在3点45分的位置。\n"
                               "钟面上的数字已经模糊不清，但能看出时针在3和4之间。\n"
                               "也许这个时间有什么含义？",
                    can_pickup=False
                )
            ],
            secrets=[
                {
                    "secret_id": "sofa_cushion",
                    "description": "沙发垫子下面",
                    "hint": "试试掀开沙发垫子看看？",
                    "item": Item(
                        item_id="small_key",
                        name="小钥匙",
                        description="一把小巧的铜钥匙，上面刻着数字'1'。\n"
                                   "可以用来打开某个锁着的东西。",
                        can_pickup=True
                    ),
                    "found": False
                }
            ],
            locked_doors={
                "东": {
                    "lock_id": "study_door",
                    "password": "345",
                    "hint": "门锁上刻着：'时间是唯一的答案'"
                }
            }
        )

        study = Room(
            room_id="study",
            name="书房",
            description="这是一间堆满书籍的书房。\n"
                       "书桌上放着一台老式打字机，旁边有一个上锁的抽屉。\n"
                       "墙上挂着一幅地图，书架上的书似乎有些特别的排列。\n"
                       "【提示】书架上的书脊颜色可能隐藏着信息。",
            connections={
                "西": "living_room",
                "南": "corridor"
            },
            items=[
                Item(
                    item_id="diary",
                    name="日记本",
                    description="一本破旧的日记本，翻开到有字迹的一页：\n"
                               "'第1天：他们把我关在这里...\n"
                               "第3天：我发现了仓库的秘密...\n"
                               "第7天：密码就藏在眼前的数字中...'\n"
                               "注意：日记中的数字可能是关键！",
                    can_pickup=True
                ),
                Item(
                    item_id="locked_drawer",
                    name="上锁的抽屉",
                    description="一个紧锁的抽屉，锁孔很小。\n"
                               "需要一把小钥匙才能打开。",
                    can_pickup=False
                )
            ],
            secrets=[
                {
                    "secret_id": "bookshelf_code",
                    "description": "书架上的书",
                    "hint": "仔细看看书架上的书，颜色和顺序有什么规律？",
                    "clue": "书脊的颜色依次是：红(1)、蓝(2)、绿(3)、红(1)。\n"
                            "这似乎是一个密码序列：1-2-3-1",
                    "found": False
                }
            ],
            locked_doors={}
        )

        corridor = Room(
            room_id="corridor",
            name="走廊",
            description="一条昏暗的走廊，墙上挂着几幅模糊的画。\n"
                       "走廊尽头有一扇大门，上面有一个四位数字密码锁。\n"
                       "西边是仓库门，东边是书房。\n"
                       "【提示】密码锁的密码可能分散在各个房间的线索中。",
            connections={
                "南": "living_room",
                "北": "exit_door",
                "西": "warehouse",
                "东": "study"
            },
            items=[
                Item(
                    item_id="wall_painting",
                    name="墙上的画",
                    description="一幅风景画，画中有一座房子和三棵树。\n"
                               "画框上刻着：'家是一切的起点'。\n"
                               "注意：画中的元素数量可能有意义。",
                    can_pickup=False
                ),
                Item(
                    item_id="floor_mat",
                    name="脚垫",
                    description="一个破旧的脚垫，上面写着'欢迎回家'。\n"
                               "翻开看看，下面有没有什么东西？",
                    can_pickup=False
                )
            ],
            secrets=[
                {
                    "secret_id": "mat_hidden",
                    "description": "脚垫下面",
                    "hint": "试着移动脚垫看看？",
                    "item": Item(
                        item_id="note_piece",
                        name="纸条碎片",
                        description="一张撕碎的纸条，上面写着：\n"
                                   "'...密码第一位是生日的月份...'\n"
                                   "【提示】生日可能在某个地方提到过...",
                        can_pickup=True
                    ),
                    "found": False
                }
            ],
            locked_doors={
                "北": {
                    "lock_id": "exit_door",
                    "password": "7141",
                    "hint": "密码锁上贴着一张纸条：'四位数字，生日在前，秘密在后'"
                },
                "西": {
                    "lock_id": "warehouse_door",
                    "password": "1231",
                    "hint": "门锁上写着：'书架的秘密'"
                }
            }
        )

        warehouse = Room(
            room_id="warehouse",
            name="仓库",
            description="这是一间堆满旧物的仓库。\n"
                       "空气中弥漫着灰尘的味道，角落里有一个旧箱子。\n"
                       "货架上放着各种杂物，墙上贴着一张发黄的海报。\n"
                       "【提示】旧箱子和海报可能藏着重要信息。",
            connections={
                "东": "corridor"
            },
            items=[
                Item(
                    item_id="old_box",
                    name="旧箱子",
                    description="一个落满灰尘的木箱子，上面有一个三位数字密码锁。\n"
                               "箱子侧面刻着：'当时针与分针相遇的时刻'\n"
                               "【提示】回想一下客厅里那台坏钟...",
                    can_pickup=False
                ),
                Item(
                    item_id="yellow_poster",
                    name="发黄的海报",
                    description="一张1998年的电影海报，是《泰坦尼克号》。\n"
                               "海报上的日期写着：'1998年7月上映'\n"
                               "注意：月份和日期可能是密码的一部分...",
                    can_pickup=False
                )
            ],
            secrets=[
                {
                    "secret_id": "shelf_item",
                    "description": "货架顶层",
                    "hint": "抬头看看货架顶层，有没有被忽略的东西？",
                    "item": Item(
                        item_id="magnifying_glass",
                        name="放大镜",
                        description="一个老式放大镜，可以用来观察细节。\n"
                                   "也许能发现一些用肉眼看不到的线索。",
                        can_pickup=True,
                        use_room="any",
                        use_effect={"type": "reveal_clue"}
                    ),
                    "found": False
                }
            ],
            locked_doors={}
        )

        self.rooms = {
            "living_room": living_room,
            "study": study,
            "corridor": corridor,
            "warehouse": warehouse
        }
        self.current_room = "living_room"

    def get_current_room(self) -> Room:
        return self.rooms[self.current_room]

    def move_to(self, direction: str) -> Tuple[bool, str]:
        room = self.get_current_room()
        direction = direction.replace(" (锁住)", "")
        
        if direction in room.connections:
            lock_info = room.locked_doors.get(direction)
            if lock_info:
                if not self.game_state["unlocked_doors"].get(lock_info["lock_id"], False):
                    return False, f"这扇门被锁住了！{lock_info['hint']}"
            
            self.current_room = room.connections[direction]
            new_room = self.get_current_room()
            return True, f"你来到了{new_room.name}。\n{new_room.description}"
        
        return False, "那个方向没有路。"

    def pickup_item(self, item_name: str) -> Tuple[bool, str]:
        room = self.get_current_room()
        
        for item in room.items:
            if item.name == item_name or item_name in item.name:
                if not item.can_pickup:
                    if item.item_id == "locked_drawer":
                        has_key = any(i.item_id == "small_key" for i in self.inventory)
                        if has_key:
                            # 打开抽屉
                            self.inventory = [i for i in self.inventory if i.item_id != "small_key"]
                            self.game_state["solved_puzzles"].append("drawer_opened")
                            # 添加抽屉里的物品
                            letter = Item(
                                item_id="mystery_letter",
                                name="神秘信件",
                                description="一封密封的信件，上面写着：\n"
                                           "'亲爱的孩子，当你读到这封信时，\n"
                                           "我已经不在了。但记住，7月14日是我们家最重要的日子。\n"
                                           "密码的最后一位，永远是开始。'\n"
                                           "【提示】'开始'可能指数字1...",
                                can_pickup=True
                            )
                            self.inventory.append(letter)
                            return True, "你用小钥匙打开了抽屉！里面有一封神秘信件，你把它放进了背包。"
                        else:
                            return False, "抽屉被锁住了，需要一把小钥匙才能打开。"
                    return False, f"{item.name}不能被拾取。"
                
                room.items = [i for i in room.items if i.item_id != item.item_id]
                self.inventory.append(item)
                return True, f"你拾取了{item.name}。"
        
        return False, f"这里没有叫'{item_name}'的东西。"

    def investigate_secret(self, secret_desc: str) -> Tuple[bool, str]:
        room = self.get_current_room()
        
        for secret in room.secrets:
            if secret_desc in secret["description"] or secret["description"] in secret_desc:
                if secret["secret_id"] in self.game_state["found_secrets"]:
                    return False, "你已经仔细检查过这里了。"
                
                self.game_state["found_secrets"].append(secret["secret_id"])
                
                if "item" in secret:
                    self.inventory.append(secret["item"])
                    return True, f"你发现了{secret['item'].name}！\n{secret['item'].description}"
                elif "clue" in secret:
                    return True, f"你发现了一个线索！\n{secret['clue']}"
        
        return False, "你仔细检查了这里，但没有发现什么特别的。"

    def use_item(self, item_name: str) -> Tuple[bool, str]:
        for item in self.inventory:
            if item.name == item_name or item_name in item.name:
                # 特殊物品处理
                if item.item_id == "magnifying_glass":
                    room = self.get_current_room()
                    clues = []
                    for secret in room.secrets:
                        if secret["secret_id"] not in self.game_state["found_secrets"]:
                            clues.append(f"你注意到{secret['description']}似乎有些不对劲...")
                    if clues:
                        return True, "\n".join(clues)
                    else:
                        return True, "用放大镜仔细观察后，这里似乎没有更多隐藏的线索了。"
                
                # 物品使用效果
                if item.use_effect:
                    effect_type = item.use_effect.get("type")
                    if effect_type == "reveal_clue":
                        return True, f"你使用了{item.name}。"
                
                return True, f"你查看了{item.name}：\n{item.description}"
        
        return False, f"你的背包里没有叫'{item_name}'的东西。"

    def try_password(self, password: str, lock_id: str = None) -> Tuple[bool, str]:
        room = self.get_current_room()
        
        # 确定是哪个锁
        target_lock = None
        for direction, lock_info in room.locked_doors.items():
            if self.game_state["unlocked_doors"].get(lock_info["lock_id"], False):
                continue
            target_lock = lock_info
            break
        
        # 特殊处理：仓库里的旧箱子
        if room.room_id == "warehouse":
            # 检查旧箱子密码
            if password == "345":
                if "box_opened" not in self.game_state["solved_puzzles"]:
                    self.game_state["solved_puzzles"].append("box_opened")
                    final_key = Item(
                        item_id="final_key",
                        name="最终钥匙",
                        description="一把精致的金色钥匙，上面刻着'自由'二字。\n"
                                   "这应该是打开大门的最后一把钥匙了！",
                        can_pickup=True
                    )
                    self.inventory.append(final_key)
                    return True, "密码正确！旧箱子打开了！里面有一把金色的最终钥匙，你把它放进了背包。\n【提示】现在你可以去尝试打开出口大门了！"
        
        if not target_lock:
            # 检查是否有特殊的可交互物品
            if room.room_id == "warehouse":
                return False, f"密码错误！提示：当时针指向3，分针指向9的时候...（三位数）"
            return False, "这里没有需要输入密码的锁。"
        
        if password == target_lock["password"]:
            self.game_state["unlocked_doors"][target_lock["lock_id"]] = True
            self.game_state["solved_puzzles"].append(target_lock["lock_id"])
            
            success_messages = {
                "study_door": "密码正确！书房的门打开了！\n【提示】3-4-5，坏钟的时间果然是线索！",
                "warehouse_door": "密码正确！仓库的门打开了！\n【提示】书架上的颜色顺序果然是密码！",
                "exit_door": "恭喜！你破解了最终密码！大门缓缓打开...\n\n★★★ 恭喜你成功逃出密室！ ★★★\n\n"
                            "你推开门，阳光照射进来，你终于自由了！\n"
                            "回想起这次冒险，你意识到所有的线索都巧妙地隐藏在细节中。\n"
                            "生日7月14日（714）加上书架的最后一位1，组成了最终密码7141。\n\n"
                            "感谢游玩！你可以选择重新开始或退出游戏。"
            }
            
            return True, success_messages.get(target_lock["lock_id"], "密码正确！锁打开了！")
        else:
            # 错误提示
            error_hints = {
                "study_door": f"密码错误！提示：{target_lock['hint']}\n【提示】回想一下客厅里那台坏钟...",
                "warehouse_door": f"密码错误！提示：{target_lock['hint']}\n【提示】仔细研究书房书架上的线索...",
                "exit_door": f"密码错误！提示：{target_lock['hint']}\n【提示】生日是7月14日，书架的最后一位是1..."
            }
            return False, error_hints.get(target_lock["lock_id"], "密码错误！请再试一次。")

    def show_inventory(self) -> str:
        if not self.inventory:
            return "你的背包是空的。"
        
        result = "你的背包里有：\n"
        for i, item in enumerate(self.inventory, 1):
            result += f"{i}. {item.name}\n"
        result += "\n输入'查看 [物品名]'来查看详细信息。"
        return result

    def show_help(self) -> str:
        return """
可用命令：
  北/南/东/西        - 移动到指定方向
  拾取 [物品名]       - 拾取物品
  查看 [物品名]       - 查看背包中的物品
  检查 [地点]         - 仔细检查某个地方（可能发现秘密）
  输入密码 [密码]     - 尝试输入密码解锁
  背包                - 查看背包内容
  环顾                - 重新查看当前房间
  帮助                - 显示帮助信息
  存档                - 保存游戏进度
  读档                - 读取游戏进度
  新游戏              - 开始新游戏
  退出                - 退出游戏

【游戏提示】
1. 仔细阅读房间描述，线索可能隐藏在文字中
2. 注意数字、日期、颜色等可能的密码线索
3. 多"检查"房间里的各个角落，可能发现隐藏物品
4. 收集的物品要仔细查看，描述中可能有线索
5. 如果卡住了，试试重新"环顾"房间或查看"背包"
"""

    def look_around(self) -> str:
        room = self.get_current_room()
        result = f"\n=== {room.name} ===\n"
        result += room.description + "\n\n"
        
        if room.items:
            result += "你看到以下物品：\n"
            for item in room.items:
                result += f"  - {item.name}\n"
        
        exits = room.get_available_exits(self.game_state)
        if exits:
            result += "\n可以前往的方向：\n"
            for direction, _ in exits.items():
                result += f"  - {direction}\n"
        
        return result

    def save_game(self) -> Tuple[bool, str]:
        try:
            save_data = {
                "current_room": self.current_room,
                "inventory": [item.to_dict() for item in self.inventory],
                "game_state": self.game_state,
                "rooms": {
                    room_id: {
                        "items": [item.to_dict() for item in room.items]
                    }
                    for room_id, room in self.rooms.items()
                }
            }
            
            with open(self.SAVE_FILE, "w", encoding="utf-8") as f:
                json.dump(save_data, f, ensure_ascii=False, indent=2)
            
            return True, "游戏已保存！"
        except Exception as e:
            return False, f"保存失败：{str(e)}"

    def load_game(self) -> Tuple[bool, str]:
        if not os.path.exists(self.SAVE_FILE):
            return False, "没有找到存档文件。"
        
        try:
            with open(self.SAVE_FILE, "r", encoding="utf-8") as f:
                save_data = json.load(f)
            
            # 重新初始化房间
            self._init_rooms()
            
            # 恢复游戏状态
            self.current_room = save_data.get("current_room", "living_room")
            self.inventory = [Item.from_dict(item_data) for item_data in save_data.get("inventory", [])]
            self.game_state = save_data.get("game_state", {
                "unlocked_doors": {},
                "found_secrets": [],
                "used_items": [],
                "solved_puzzles": [],
                "story_branch": 0
            })
            
            # 恢复房间中的物品状态
            rooms_data = save_data.get("rooms", {})
            for room_id, room_data in rooms_data.items():
                if room_id in self.rooms:
                    self.rooms[room_id].items = [
                        Item.from_dict(item_data) 
                        for item_data in room_data.get("items", [])
                    ]
            
            return True, f"游戏已加载！你现在在{self.get_current_room().name}。"
        except Exception as e:
            return False, f"读取失败：{str(e)}"

    def has_save_file(self) -> bool:
        return os.path.exists(self.SAVE_FILE)


def main():
    print("=" * 60)
    print("           文 字 密 室 逃 脱")
    print("=" * 60)
    print()
    print("你在一个陌生的房间中醒来，记忆模糊...")
    print("你必须找到逃出这里的方法。")
    print()
    
    game = EscapeGame()
    
    # 检查是否有存档
    if game.has_save_file():
        print("检测到之前的游戏存档...")
        while True:
            choice = input("是否继续上次的游戏？(是/否)：").strip().lower()
            if choice in ["是", "y", "yes"]:
                success, msg = game.load_game()
                print(msg)
                if not success:
                    print("开始新游戏...")
                break
            elif choice in ["否", "n", "no"]:
                print("开始新游戏...")
                break
            else:
                print("请输入'是'或'否'。")
    
    print()
    print(game.look_around())
    print("\n输入'帮助'查看可用命令。")
    
    game_won = False
    
    while True:
        try:
            command = input("\n> ").strip()
            
            if not command:
                continue
            
            cmd_lower = command.lower()
            
            # 移动
            if cmd_lower in ["北", "n", "north"]:
                success, msg = game.move_to("北")
                print(msg)
            elif cmd_lower in ["南", "s", "south"]:
                success, msg = game.move_to("南")
                print(msg)
            elif cmd_lower in ["东", "e", "east"]:
                success, msg = game.move_to("东")
                print(msg)
            elif cmd_lower in ["西", "w", "west"]:
                success, msg = game.move_to("西")
                print(msg)
            
            # 拾取
            elif cmd_lower.startswith("拾取") or cmd_lower.startswith("拿"):
                parts = command.split(maxsplit=1)
                if len(parts) > 1:
                    item_name = parts[1]
                    success, msg = game.pickup_item(item_name)
                    print(msg)
                else:
                    print("请输入要拾取的物品名称，例如：'拾取 旧照片'")
            
            # 查看
            elif cmd_lower.startswith("查看"):
                parts = command.split(maxsplit=1)
                if len(parts) > 1:
                    item_name = parts[1]
                    success, msg = game.use_item(item_name)
                    print(msg)
                else:
                    print("请输入要查看的物品名称，例如：'查看 旧照片'")
            
            # 检查/调查
            elif cmd_lower.startswith("检查") or cmd_lower.startswith("调查"):
                parts = command.split(maxsplit=1)
                if len(parts) > 1:
                    location = parts[1]
                    success, msg = game.investigate_secret(location)
                    print(msg)
                else:
                    print("请输入要检查的地方，例如：'检查 沙发垫子下面'")
            
            # 输入密码
            elif cmd_lower.startswith("输入密码") or cmd_lower.startswith("密码"):
                parts = command.split(maxsplit=1)
                if len(parts) > 1:
                    password = parts[1].strip()
                    success, msg = game.try_password(password)
                    print(msg)
                    if "恭喜你成功逃出密室" in msg:
                        game_won = True
                else:
                    print("请输入密码，例如：'输入密码 1234'")
            
            # 背包
            elif cmd_lower in ["背包", "inventory", "i"]:
                print(game.show_inventory())
            
            # 环顾
            elif cmd_lower in ["环顾", "look", "l"]:
                print(game.look_around())
            
            # 帮助
            elif cmd_lower in ["帮助", "help", "h"]:
                print(game.show_help())
            
            # 存档
            elif cmd_lower in ["存档", "save"]:
                success, msg = game.save_game()
                print(msg)
            
            # 读档
            elif cmd_lower in ["读档", "load"]:
                success, msg = game.load_game()
                print(msg)
                if success:
                    print(game.look_around())
            
            # 新游戏
            elif cmd_lower in ["新游戏", "restart"]:
                confirm = input("确定要开始新游戏吗？当前进度将丢失。(是/否)：").strip().lower()
                if confirm in ["是", "y", "yes"]:
                    game = EscapeGame()
                    print("新游戏开始！")
                    print(game.look_around())
            
            # 退出
            elif cmd_lower in ["退出", "quit", "q", "exit"]:
                if not game_won:
                    save_choice = input("是否保存游戏进度？(是/否)：").strip().lower()
                    if save_choice in ["是", "y", "yes"]:
                        success, msg = game.save_game()
                        print(msg)
                print("感谢游玩！再见！")
                break
            
            else:
                print("我不理解这个命令。输入'帮助'查看可用命令。")
        
        except KeyboardInterrupt:
            print("\n\n检测到中断，是否保存游戏？")
            save_choice = input("(是/否)：").strip().lower()
            if save_choice in ["是", "y", "yes"]:
                success, msg = game.save_game()
                print(msg)
            print("再见！")
            break
        
        except Exception as e:
            print(f"发生错误：{str(e)}")
            print("请重试或输入'帮助'查看命令。")


if __name__ == "__main__":
    main()
