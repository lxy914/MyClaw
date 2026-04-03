import json
import subprocess
from pathlib import Path
from tavily import TavilyClient
import requests
import os
from langchain.agents import create_agent
from langchain_cloudflare.chat_models import ChatCloudflareWorkersAI
from langchain_openai import ChatOpenAI
from langchain_core.messages import HumanMessage
from langchain_core.tools import tool
from datetime import datetime
import re
import platform
from pathlib import Path
import sys
import io
sys.stdin = io.TextIOWrapper(sys.stdin.buffer, encoding='utf-8')
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8')
os.environ["PYTHONIOENCODING"] = "utf-8"
if platform.system() == "Windows":
    os.system("chcp 65001 > nul")

# 固定获取当前脚本的文件夹
BASE_DIR = Path(__file__).parent.resolve()
# 技能文件夹绝对路径（无论在哪运行都精准定位）
SKILLS_DIR = BASE_DIR / "skills"

# 颜色代码
class Colors:
    HEADER = '\033[95m'
    OKBLUE = '\033[94m'
    OKGREEN = '\033[92m'
    WARNING = '\033[93m'
    FAIL = '\033[91m'
    ENDC = '\033[0m'
    BOLD = '\033[1m'
    UNDERLINE = '\033[4m'

class SkillManager:
    def __init__(self, skills_dir="skills"):
        self.skills_dir = Path(skills_dir)
        self.skills = {}
        self._initialize()
    
    def _initialize(self):
        """初始化技能管理器"""
        if not self.skills_dir.exists():
            self.skills_dir.mkdir(parents=True, exist_ok=True)
        self.load_all_skills()
    
    def load_all_skills(self):
        """加载所有技能"""
        self.skills = {}
        
        try:
            # 扫描技能目录
            for skill_dir in self.skills_dir.iterdir():
                if skill_dir.is_dir():
                    skill_file = skill_dir / "SKILL.md"
                    if skill_file.exists():
                        self._load_skill(skill_dir.name, skill_file)
        except Exception as e:
            print(f"{Colors.FAIL}加载技能时出错: {e}{Colors.ENDC}")
    
    def _load_skill(self, skill_name, skill_file):
        """加载单个技能"""
        try:
            content = skill_file.read_text(encoding="utf-8")
            skill_data = self._parse_skill_file(content)
            
            if skill_data:
                # 添加技能文件的绝对路径
                skill_data['path'] = str(skill_file.resolve())
                self.skills[skill_name] = skill_data
                print(f"{Colors.OKGREEN}加载技能: {skill_name}{Colors.ENDC}")
            else:
                print(f"{Colors.WARNING}技能格式错误: {skill_name}{Colors.ENDC}")
        except Exception as e:
            print(f"{Colors.FAIL}加载技能 {skill_name} 时出错: {e}{Colors.ENDC}")
    
    def _parse_skill_file(self, content):
        """解析SKILL.md文件的YAML front matter"""
        skill_data = {}
        
        # 解析YAML front matter
        front_matter_match = re.search(r'^---\n([\s\S]*?)\n---', content)
        if front_matter_match:
            front_matter = front_matter_match.group(1)
            # 提取name和description
            name_match = re.search(r'name:\s*(.+)$', front_matter, re.MULTILINE)
            if name_match:
                skill_data['name'] = name_match.group(1).strip()
            
            desc_match = re.search(r'description:\s*(.+)$', front_matter, re.MULTILINE)
            if desc_match:
                skill_data['description'] = desc_match.group(1).strip()
        
        return skill_data if 'name' in skill_data else None
    
    def get_skills_prompt(self):
        """生成Markdown表格格式的技能提示词（LLM解析更稳定）"""
        if not self.skills:
            return "暂无可用技能"
        
        # Markdown表格表头
        table_header = "| 技能名称 | 技能描述 | SKILL.md文件路径 |\n|----------|----------------|------------------|"
        table_rows = []
        
        for skill_name, skill_data in self.skills.items():
            name = skill_data.get('name', skill_name)
            description = skill_data.get('description', '无描述')
            abs_path = skill_data.get('path', '未知')
            
            # 核心优化2：转义表格特殊字符（避免破坏Markdown格式）
            name = name.replace('|', '\\|')
            description = description.replace('|', '\\|')
            abs_path = abs_path.replace('|', '\\|')
            
            # 拼接表格行
            table_rows.append(f"| {name} | {description} | {abs_path} |")
        
        # 合并表头和内容
        return f"{table_header}\n" + "\n".join(table_rows)



@tool
def read_file(path: str) -> str:
    """读取文件内容"""
    try:
        file_path = Path(path).resolve()
        if not file_path.exists():
            return f"Error: File not found: {path}"
        return file_path.read_text(encoding="utf-8")
    except Exception as e:
        return f"Error reading file: {e}"


@tool
def write_file(path: str, content: str) -> str:
    """写入内容到文件"""
    try:
        file_path = Path(path).resolve()
        file_path.parent.mkdir(parents=True, exist_ok=True)
        file_path.write_text(content, encoding="utf-8")
        return f"Success: Written to {file_path}"
    except Exception as e:
        return f"Error writing file: {e}"


@tool
def list_dir(path: str = ".") -> str:
    """列出目录内容"""
    try:
        dir_path = Path(path).resolve()
        if not dir_path.exists():
            return f"Error: Directory not found: {path}"
        if not dir_path.is_dir():
            return f"Error: Not a directory: {path}"
        items = []
        for item in dir_path.iterdir():
            item_type = "DIR" if item.is_dir() else "FILE"
            items.append(f"[{item_type}] {item.name}")
        return "\n".join(items) if items else "Empty directory"
    except Exception as e:
        return f"Error listing directory: {e}"


@tool
def execute_shell(command: str, timeout: int = 30) -> str:
    """执行shell命令"""
    try:
        result = subprocess.run(
            command,
            shell=True,
            capture_output=True,
            text=True,
            timeout=timeout,
            encoding="utf-8"
        )
        output = f"[Return Code: {result.returncode}]\n"
        if result.stdout:
            output += f"STDOUT:\n{result.stdout}"
        if result.stderr:
            output += f"STDERR:\n{result.stderr}"
        return output
    except subprocess.TimeoutExpired:
        return f"Error: Command timed out after {timeout} seconds"
    except Exception as e:
        return f"Error: {e}"
# @tool
# def get_weather(city: str) -> str:
#     """查询指定城市的实时天气"""
#     try:
#         # 免费天气接口（无需申请API Key，直接用）
#         url = f"https://wttr.in/{city}?format=3&lang=zh"
#         # 发送请求，设置超时避免卡死
#         response = requests.get(url, timeout=10)
#         # 校验请求是否成功
#         response.encoding='utf-8'
#         response.raise_for_status()
#         # 获取天气结果
#         weather_result = response.text.strip()
#         return f"Success: {weather_result}"
#     except Exception as e:
#         return f"Error querying weather: {e}"

# @tool
# def tavily_search(query: str, search_depth: str = "basic") -> str:
#     """
#     使用 Tavily 搜索引擎获取实时网络信息。
#     参数：
#     - query: 搜索关键词
#     - search_depth: 搜索深度，'basic' 或 'advanced'
#     """
#     client = TavilyClient(os.getenv("TAVILY_API_KEY"))
#     response = client.search(query=query, search_depth=search_depth)

#     # 格式化结果（同方式一）
#     results = response.get("results", [])
#     if not results:
#         return "未找到结果"

#     return "\n".join([
#         f"【{i+1}】{r['title']}\n链接：{r['url']}\n摘要：{r['content']}\n"
#         for i, r in enumerate(results)
#     ])



tools = [read_file, write_file, list_dir, execute_shell]


class OpenClawAgent:
    def __init__(self):
        self.llm = ChatOpenAI(model="xopqwen35v35b",base_url=os.getenv("OPENAI_API_BASE"))
        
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
                
