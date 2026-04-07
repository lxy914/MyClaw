from config import Colors
from agent import MyClaw
import sys


def agent_mode(agent: MyClaw):
    """本地交互模式"""
    print()
    print(f"{Colors.HEADER}{Colors.BOLD}╔══════════════════════════════════════════════════════════════╗{Colors.ENDC}")
    print(f"{Colors.HEADER}{Colors.BOLD}║                                                              ║{Colors.ENDC}")
    print(f"{Colors.HEADER}{Colors.BOLD}║                🎯 OpenClaw Agent v1.0                        ║{Colors.ENDC}")
    print(f"{Colors.HEADER}{Colors.BOLD}║                                                              ║{Colors.ENDC}")
    print(f"{Colors.HEADER}{Colors.BOLD}╚══════════════════════════════════════════════════════════════╝{Colors.ENDC}")
    print()
    print(f"{Colors.OKBLUE}📁 功能：文件操作、目录浏览、命令执行、天气查询、网络搜索{Colors.ENDC}")
    print(f"{Colors.OKBLUE}💡 指令：quit (退出) | reset (清空上下文){Colors.ENDC}")
    print()
    print(f"{Colors.HEADER}{'=' * 60}{Colors.ENDC}")
    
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

def gateway_mode(agent: MyClaw):
    """网关模式"""
    import asyncio
    import os
    import botpy
    from botpy import logging
    from botpy.message import C2CMessage
    from config import CONFIG
    _log = logging.get_logger()
    
    class MyClient(botpy.Client):
        async def on_ready(self):
            _log.info(f"robot 「{self.robot.name}」 on_ready!")

        async def on_c2c_message_create(self, message: C2CMessage):
            _log.info(f"收到消息：{message.content}")
            reply_content = await asyncio.to_thread(agent.chat, message.content)
            _log.info(f"回复消息：{reply_content}")
            await message._api.post_c2c_message(
                openid=message.author.user_openid, 
                msg_type=0, msg_id=message.id, 
                content=reply_content
            )
    
    # 通过kwargs，设置需要监听的事件通道
    intents = botpy.Intents(public_messages=True)
    client = MyClient(intents=intents)
    appid = CONFIG["qq"]["appid"]
    secret = CONFIG["qq"]["secret"]
    if not appid or not secret:
        raise ValueError("QQ配置文件中缺少必要的参数: appid, secret")
    client.run(appid=appid, secret=secret)

if __name__ == "__main__":
    agent = MyClaw()
    # 读取第1个参数（脚本名之后的第一个值）
    if len(sys.argv) > 1:
        mode = sys.argv[1]
        if mode.lower() == "agent":
            agent_mode(agent)
        elif mode.lower() == "gateway":
            gateway_mode(agent)
        else:
            print("未知模式：", mode)
    else:
        print("请输入启动参数:")
        print(" agent本地交互模式")
        print(" gateway网关模式")
