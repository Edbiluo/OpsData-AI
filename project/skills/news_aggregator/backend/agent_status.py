"""
Agent调度中心 - 状态管理
记录每个Agent的任务执行状态、进度、结果
"""
from datetime import datetime

# Agent角色定义
AGENTS = {
    "manager": {"nickname": "包子", "emoji": "🧠", "role": "调度中心"},
    "scout": {"nickname": "饺子", "emoji": "🔍", "role": "侦察兵"},
    "builder": {"nickname": "馒头", "emoji": "🔧", "role": "工程师"},
    "reviewer": {"nickname": "烧麦", "emoji": "🏷️", "role": "审核员"},
    "tester": {"nickname": "窝头", "emoji": "🧪", "role": "测试员"},
}

# 每个Agent的当前状态
agent_current_status = {key: {"status": "idle", "task": ""} for key in AGENTS}

# 任务日志存储（内存，重启清空）
task_logs = []


def log_task(agent_key, task_name, status, detail=""):
    """记录一条任务日志
    status: running / done / error
    """
    entry = {
        "agent": agent_key,
        "task": task_name,
        "status": status,
        "detail": detail,
        "time": datetime.now().strftime("%H:%M:%S"),
        "timestamp": datetime.now().isoformat(),
    }
    task_logs.insert(0, entry)
    # 只保留最近200条
    if len(task_logs) > 200:
        task_logs[:] = task_logs[:200]

    # 更新Agent当前状态
    if agent_key in agent_current_status:
        if status == "running":
            agent_current_status[agent_key] = {"status": "running", "task": task_name}
        elif status == "done":
            agent_current_status[agent_key] = {"status": "idle", "task": ""}
        elif status == "error":
            agent_current_status[agent_key] = {"status": "error", "task": task_name}

    return entry


def get_agent_status():
    """返回所有Agent当前状态"""
    result = []
    for key, info in AGENTS.items():
        cur = agent_current_status.get(key, {"status": "idle", "task": ""})
        result.append({
            "key": key,
            "nickname": info["nickname"],
            "emoji": info["emoji"],
            "role": info["role"],
            "status": cur["status"],
            "current_task": cur["task"],
        })
    return result


def get_task_history(limit=50):
    """返回最近的任务历史"""
    items = task_logs[:limit]
    result = []
    for entry in items:
        agent_info = AGENTS.get(entry["agent"], {})
        result.append({
            "time": entry["time"],
            "agent": entry["agent"],
            "nickname": agent_info.get("nickname", entry["agent"]),
            "emoji": agent_info.get("emoji", ""),
            "task": entry["task"],
            "status": entry["status"],
            "detail": entry["detail"],
        })
    return result
