from datetime import datetime
from config import Colors
from agent import OpenClawAgent

def print_header():
    """打印启动头部信息"""
    print()
    print(f"{Colors.HEADER}{Colors.BOLD}╔══════════════════════════════════════════════════════════════╗{Colors.ENDC}")
    print(f"{Colors.HEADER}{Colors.BOLD}║                                                              ║{Colors.ENDC}")
    print(f"{Colors.HEADER}{Colors.BOLD}║                🎯 OpenClaw Agent v1.0                        ║{Colors.ENDC}")
    print(f"{Colors.HEADER}{Colors.BOLD}║                                                              ║{Colors.ENDC}")
    print(f"{Colors.HEADER}{Colors.BOLD}╚══════════════════════════════════════════════════════════════╝{Colors.ENDC}")
    print()
    print(f"{Colors.OKBLUE}📁 功能：文件操作、目录浏览、命令执行、天气查询、网络搜索{Colors.ENDC}")
    print(f"{Colors.OKBLUE}💡 指令：quit (退出) | reset (清空上下文){Colors.ENDC}")
    print(f"{Colors.OKBLUE}⏰ 当前时间：{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}{Colors.ENDC}")
    print()
    print(f"{Colors.HEADER}{'=' * 60}{Colors.ENDC}")

if __name__ == "__main__":
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    agent = OpenClawAgent()

    print_header()
    
    while True:
        try:
            user_input = input(f"\n{Colors.OKBLUE}💬 你: {Colors.ENDC}").strip()
            if not user_input:
                print(f"{Colors.WARNING}提示：请输入有效的问题或指令{Colors.ENDC}")
                continue
            if user_input.lower() == "quit":
                print(f"{Colors.OKGREEN}👋 再见！{Colors.ENDC}")
                break
            if user_input.lower() == "reset":
                agent.reset()
                print(f"{Colors.OKGREEN}🔄 上下文已清空{Colors.ENDC}")
                continue
            response = agent.chat(user_input)
            print(f"\n{Colors.HEADER}🤖 OpenClaw: {Colors.ENDC}")
            
            # 处理不同类型的响应
            if isinstance(response, list):
                # 处理列表类型的响应
                for item in response:
                    if isinstance(item, dict):
                        if item.get("type") == "thinking":
                            print(f"{Colors.WARNING}🤔 思考中：{item.get('thinking', '')}{Colors.ENDC}")
                        elif item.get("type") == "text":
                            print(f"{Colors.OKGREEN}💡 回答：{item.get('text', '')}{Colors.ENDC}")
                        else:
                            print(f"{Colors.OKGREEN}💡 回答：{item}{Colors.ENDC}")
                    else:
                        print(f"{Colors.OKGREEN}💡 回答：{item}{Colors.ENDC}")
            elif isinstance(response, dict):
                # 处理字典类型的响应
                if response.get("type") == "thinking":
                    print(f"{Colors.WARNING}🤔 思考中：{response.get('thinking', '')}{Colors.ENDC}")
                elif response.get("type") == "text":
                    print(f"{Colors.OKGREEN}💡 回答：{response.get('text', '')}{Colors.ENDC}")
                else:
                    print(f"{Colors.OKGREEN}💡 回答：{response}{Colors.ENDC}")
            elif response is None:
                # 处理空响应
                print(f"{Colors.WARNING}⚠️  无响应{Colors.ENDC}")
            else:
                # 处理其他类型的响应
                print(f"{Colors.OKGREEN}💡 回答：{response}{Colors.ENDC}")
        except KeyboardInterrupt:
            print(f"\n{Colors.OKGREEN}👋 再见！{Colors.ENDC}")
            break
        except Exception as e:
            print(f"{Colors.FAIL}❌ 错误：{str(e)}{Colors.ENDC}")
            continue
