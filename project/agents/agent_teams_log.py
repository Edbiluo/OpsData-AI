"""
双Agent协作日志系统
Manager Agent: 思考、解析、下发任务
Worker Agent: 执行、调用技能、输出结果
"""
import os
from datetime import datetime
from pathlib import Path

LOG_FILE = Path(__file__).parent.parent / "data" / "logs" / "agent_log.txt"

class AgentLogger:
    """Agent协作日志记录器"""

    def __init__(self):
        LOG_FILE.parent.mkdir(parents=True, exist_ok=True)
        print(f"日志文件路径: {LOG_FILE}")

    def log_manager(self, message):
        """记录Manager Agent日志"""
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        log_entry = f"[{timestamp}] [Manager] {message}\n"
        self._write_log(log_entry)
        print(log_entry.strip())

    def log_worker(self, message):
        """记录Worker Agent日志"""
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        log_entry = f"[{timestamp}] [Worker] {message}\n"
        self._write_log(log_entry)
        print(log_entry.strip())

    def _write_log(self, log_entry):
        """写入日志文件"""
        with open(LOG_FILE, 'a', encoding='utf-8') as f:
            f.write(log_entry)

    def log_task_dispatch(self, task):
        """Manager下发任务"""
        self.log_manager(f"下发任务 → {task}")

    def log_task_receive(self, task):
        """Worker接收任务"""
        self.log_worker(f"接收任务 ← {task}")

    def log_execution(self, action, result):
        """Worker执行过程"""
        self.log_worker(f"执行: {action} | 结果: {result}")

    def clear_log(self):
        """清空日志"""
        if LOG_FILE.exists():
            LOG_FILE.unlink()


# 全局日志实例
logger = AgentLogger()


def demo():
    """演示双Agent协作"""
    logger.log_manager("解析用户需求：获取抖音博主数据")
    logger.log_task_dispatch("调用douyin_cookie_manager采集数据")

    logger.log_task_receive("调用douyin_cookie_manager采集数据")
    logger.log_worker("检查Cookie有效性")
    logger.log_execution("提取Chrome Cookie", "成功")
    logger.log_execution("请求博主主页", "HTTP 200")
    logger.log_worker("任务完成，返回结果给Manager")

    logger.log_manager("收到Worker结果，任务完成")


if __name__ == "__main__":
    demo()
