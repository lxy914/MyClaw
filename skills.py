from pathlib import Path
import re
from config import Colors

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
            name_match = re.search(r'name:\s*(.+)', front_matter, re.MULTILINE)
            if name_match:
                skill_data['name'] = name_match.group(1).strip()
            
            desc_match = re.search(r'description:\s*(.+)', front_matter, re.MULTILINE)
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
