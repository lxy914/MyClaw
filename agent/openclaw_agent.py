from langchain_openai import ChatOpenAI
from langchain.agents import create_agent
from langchain_core.messages import HumanMessage
from datetime import datetime
import platform
import os
from config import Colors, BASE_DIR, SKILLS_DIR, CONFIG
from skills import SkillManager
from tools import read_file, write_file, list_dir, execute_shell

tools = [read_file, write_file, list_dir, execute_shell]

class OpenClawAgent:
    def __init__(self):
        # 从配置文件读取OpenAI配置
        openai_config = CONFIG.get('openai', {})
        api_key = openai_config.get('api_key', os.getenv('OPENAI_API_KEY'))
        base_url = openai_config.get('base_url', os.getenv('OPENAI_API_BASE'))
        model = openai_config.get('model', 'xopqwen35v35b')
        
        # 设置API密钥到环境变量
        if api_key:
            os.environ['OPENAI_API_KEY'] = api_key
        
        self.llm = ChatOpenAI(model=model, base_url=base_url)
        
        # 初始化技能管理器
        self.skill_manager = SkillManager()
        # 获取技能提示词
        skills_prompt = self.skill_manager.get_skills_prompt()
        system_prompt = f"""
## 一、身份认知
你是一个由lxy开发的智能助手,你可以根据用户的指令执行各种任务,一般都要称呼用户为老板。
## 二、技能扩展
### 2.1 技能列表
{skills_prompt}
技能文件夹内容介绍：
 - SKILL.md:每个技能文件的主内容，包含技能的触发场景、描述、执行规则、参数要求、操作步骤等。
 - script文件夹:每个技能文件夹下,包含该技能的所有执行脚本文件,如shell脚本、python脚本等。    
### 2.2 技能调用规则
- 你可以根据技能描述触发对应的技能,触发时必须加载对应的SKILL.md文件,并根据里面的内容执行对应的操作。
- 执行脚本时必须先进入对应的技能文件夹，再执行脚本。

## 三、当前运行环境
- 当前时间：{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
- 运行系统：{platform.system()}
- 工作根目录：{BASE_DIR}
- 技能根目录：{SKILLS_DIR}"""
        # 使用内置工具创建代理
        self.agent = create_agent(model=self.llm,tools=tools,system_prompt=system_prompt)
        self.messages = []
    
    def chat(self, user_input: str) -> str:
        self.messages.append(HumanMessage(content=user_input))
        old_len = len(self.messages)
        
        try:
            result = self.agent.invoke({"messages": self.messages})
            self.messages = result.get("messages", [])

            for msg in self.messages[old_len:]:
                msg_type = type(msg).__name__
                if hasattr(msg, 'tool_calls') and msg.tool_calls:
                    print(f"\n{Colors.WARNING}🛠️ 工具调用: {Colors.ENDC}")
                    for tool_call in msg.tool_calls:
                        tool_name = tool_call.get('name', '未知工具')
                        tool_args = tool_call.get('args', {})
                        print(f"  {Colors.OKBLUE}工具: {tool_name}{Colors.ENDC}")
                        print(f"  {Colors.OKBLUE}参数: {tool_args}{Colors.ENDC}")
                elif msg_type == 'ToolMessage':
                    print(f"\n{Colors.OKGREEN}📋 工具结果: {Colors.ENDC}")
                    content = msg.content[:500] if len(msg.content) > 500 else msg.content
                    print(f"  {Colors.ENDC}{content}")
                    if len(msg.content) > 500:
                        print(f"  {Colors.WARNING}... (结果已截断){Colors.ENDC}")
            
            last_msg = self.messages[-1] if self.messages else None
            if last_msg and hasattr(last_msg, 'content'):
                return last_msg.content
            return "No response"
        except Exception as e:
            return f"{Colors.FAIL}错误: {str(e)}{Colors.ENDC}"
    
    def reset(self):
        self.messages = []
