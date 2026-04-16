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
    "douyin_mysql_analyzer": {
        "desc": "抖音每日快照数据采集系统 v5.0：三级表架构+智能更新策略+每日快照覆盖+路径规范+JSON配置+数据看板",
        "path": "douyin_mysql_analyzer/",
        "version": "5.0",
        "scenes": ["抖音数据采集", "SQLite存储", "每日快照", "智能分级更新", "数据去重", "离线定时任务", "数据看板"],
        "features": ["三级表架构(Authors/Dim_Posts/Fact_Daily_Snapshots)", "按发布时间分级更新(30/60/90天规则)", "当日快照覆盖", "新增作品自动识别", "无需更新作品复制前日数据", "JSON配置文件", "路径规范(data/db,data/report,data/log)", "HTML数据看板(新增作品+增长率TOP10)", "本地时间修复"],
        "limitations": ["粉丝数API已限制，字段标记为0", "播放数API已限制，字段标记为0"]
    },
    "dual_agent_workflow": {
        "desc": "多Agent工作流 v3.0：Manager调度 + Scout调研 + Builder执行，一脑二将架构",
        "path": "dual_agent_workflow.py",
        "version": "3.0",
        "scenes": ["所有任务执行", "需求解析", "任务拆解", "外部调研", "代码实现", "进度监控", "问题上报", "结果验收"],
        "features": [
            "三角色分工：Manager调度/Scout调研/Builder执行",
            "Scout负责GitHub等外部平台调研学习",
            "Builder负责编码实现和技能进化",
            "Scout调研成果经Manager审核后转交Builder",
            "完整打印思考过程",
            "问题上报机制",
            "Manager验收机制"
        ],
        "status": "永久生效"
    },
    "news_aggregator": {
        "desc": "金融新闻聚合系统 v2.0：25源RSS采集 + AI审核分类（烧麦）+ 前后端分离",
        "path": "news_aggregator/",
        "version": "2.0",
        "scenes": ["金融新闻采集", "RSS聚合", "AI分类审核", "新闻浏览", "数据存储"],
        "features": [
            "25个金融新闻源（Bloomberg/WSJ/Reuters/FT/CNBC等）",
            "RSS优先 + Google News代理兜底",
            "AI审核分类（烧麦，支持OpenAI兼容接口）",
            "13种金融新闻分类",
            "图片自动下载保存",
            "SQLite存储",
            "FastAPI后端 + Vue3前端",
            "采集进度实时展示",
            "文章列表/详情/筛选/搜索"
        ]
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
