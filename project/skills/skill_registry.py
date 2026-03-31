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
    },
    "douyin_simple_fetcher": {
        "desc": "纯Python抖音数据获取(仅依赖requests)，支持全量分页+CSV导出",
        "path": "douyin_simple_fetcher.py",
        "version": "3.0",
        "scenes": ["抖音数据采集", "零编译环境", "CSV导出", "全量分页获取"],
        "fixes": ["Windows代理冲突(10053)", "API签名参数缺失(status_code:5)"]
    },
    "task_workflow": {
        "desc": "任务执行工作流：1.尝试现有skill 2.GitHub找开源方案 3.成功后保存为skill",
        "path": "task_workflow.md",
        "version": "1.0",
        "scenes": ["新需求处理", "技能学习"]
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
