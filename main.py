from game_core import EscapeGame


def main():
    print("=" * 60)
    print("           文 字 密 室 逃 脱")
    print("=" * 60)
    print()
    print("你在一个陌生的房间中醒来，记忆模糊...")
    print("你必须找到逃出这里的方法。")
    print()
    
    game = EscapeGame()
    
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
    
    while True:
        if game.is_game_won():
            choice = input("\n你已经成功逃出！要开始新游戏还是退出？(新游戏/退出)：").strip().lower()
            if choice in ["新游戏", "restart", "new"]:
                game = EscapeGame()
                print("\n新游戏开始！")
                print(game.look_around())
                continue
            elif choice in ["退出", "quit", "q", "exit"]:
                print("感谢游玩！再见！")
                break
            else:
                print("请输入'新游戏'或'退出'。")
                continue
        
        try:
            command = input("\n> ").strip()
            
            if not command:
                continue
            
            cmd_lower = command.lower()
            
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
            
            elif cmd_lower.startswith("拾取") or cmd_lower.startswith("拿"):
                parts = command.split(maxsplit=1)
                if len(parts) > 1:
                    item_name = parts[1]
                    success, msg = game.pickup_item(item_name)
                    print(msg)
                else:
                    print("请输入要拾取的物品名称，例如：'拾取 旧照片'")
            
            elif cmd_lower.startswith("查看"):
                parts = command.split(maxsplit=1)
                if len(parts) > 1:
                    item_name = parts[1]
                    success, msg = game.use_item(item_name)
                    print(msg)
                else:
                    print("请输入要查看的物品名称，例如：'查看 旧照片'")
            
            elif cmd_lower.startswith("使用"):
                parts = command.split(maxsplit=1)
                if len(parts) > 1:
                    item_name = parts[1]
                    success, msg = game.use_item(item_name)
                    print(msg)
                else:
                    print("请输入要使用的物品名称，例如：'使用 最终钥匙'")
            
            elif cmd_lower.startswith("检查") or cmd_lower.startswith("调查"):
                parts = command.split(maxsplit=1)
                if len(parts) > 1:
                    location = parts[1]
                    success, msg = game.investigate_secret(location)
                    print(msg)
                else:
                    print("请输入要检查的地方，例如：'检查 沙发垫子下面'")
            
            elif cmd_lower.startswith("输入密码") or cmd_lower.startswith("密码"):
                parts = command.split(maxsplit=1)
                if len(parts) > 1:
                    password = parts[1].strip()
                    success, msg = game.try_password(password)
                    print(msg)
                else:
                    print("请输入密码，例如：'输入密码 1234'")
            
            elif cmd_lower in ["背包", "inventory", "i"]:
                print(game.show_inventory())
            
            elif cmd_lower in ["环顾", "look", "l"]:
                print(game.look_around())
            
            elif cmd_lower in ["帮助", "help", "h"]:
                print(game.show_help())
            
            elif cmd_lower in ["存档", "save"]:
                success, msg = game.save_game()
                print(msg)
            
            elif cmd_lower in ["读档", "load"]:
                success, msg = game.load_game()
                print(msg)
                if success:
                    print(game.look_around())
            
            elif cmd_lower in ["新游戏", "restart", "new"]:
                confirm = input("确定要开始新游戏吗？当前进度将丢失。(是/否)：").strip().lower()
                if confirm in ["是", "y", "yes"]:
                    game = EscapeGame()
                    print("新游戏开始！")
                    print(game.look_around())
            
            elif cmd_lower in ["退出", "quit", "q", "exit"]:
                if not game.is_game_won():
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
