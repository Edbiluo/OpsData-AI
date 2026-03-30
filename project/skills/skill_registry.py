# 自进化技能注册表
# Manager自动检索，Worker自动更新

SKILL_REGISTRY = {
    "excel_export": {
        "desc": "导出Excel",
        "path": "data_exporter.py",
        "version": "1.0",
        "scenes": ["所有数据导出"]
    },
    "api_request": {
        "desc": "合规API请求",
        "path": "api_client.py",
        "version": "1.0",
        "scenes": ["平台数据获取"]
    },
    "data_clean": {
        "desc": "数据清洗格式化",
        "path": "data_clean.py",
        "version": "1.0",
        "scenes": ["数据去重", "格式化"]
    }
}

def get_skill(skill_name):
    """获取技能信息"""
    return SKILL_REGISTRY.get(skill_name)

def list_skills():
    """列出所有技能"""
    return SKILL_REGISTRY

def register_skill(name, desc, path, version, scenes):
    """注册新技能"""
    SKILL_REGISTRY[name] = {
        "desc": desc,
        "path": path,
        "version": version,
        "scenes": scenes
    }
