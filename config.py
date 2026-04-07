from pathlib import Path
import platform
import os
import json

# 固定获取当前脚本的文件夹
BASE_DIR = Path(__file__).parent.resolve()
# 技能文件夹绝对路径（无论在哪运行都精准定位）
SKILLS_DIR = BASE_DIR / "skills"
# 配置文件路径
CONFIG_FILE = BASE_DIR / "config.json"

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

# 读取配置文件
def load_config():
    """加载配置文件"""
    if CONFIG_FILE.exists():
        try:
            with open(CONFIG_FILE, 'r', encoding='utf-8') as f:
                return json.load(f)
        except Exception as e:
            print(f"{Colors.FAIL}加载配置文件失败: {e}{Colors.ENDC}")
            return {}
    else:
        print(f"{Colors.WARNING}配置文件不存在: {CONFIG_FILE}{Colors.ENDC}")
        # 创建一个空配置文件
        with open(CONFIG_FILE, 'w', encoding='utf-8') as f:
            json.dump({
                "openai": {
                    "api_key": "",
                    "base_url": "",
                    "model": ""
                },
                "qq":{
                    "appid": "",
                    "secret": ""
                }
            }, f, ensure_ascii=False)
        return {}

# 配置数据
CONFIG = load_config()

# 编码设置
import sys
import io
sys.stdin = io.TextIOWrapper(sys.stdin.buffer, encoding='utf-8')
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8')
os.environ["PYTHONIOENCODING"] = "utf-8"
if platform.system() == "Windows":
    os.system("chcp 65001 > nul")
