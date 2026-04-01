"""智能增量更新规则引擎"""
import time
from typing import List, Dict
from config import UPDATE_RULES

class UpdateEngine:
    def __init__(self):
        self.task_counter = 0

    def should_update(self, publish_time: int, current_time: int) -> bool:
        """判断作品是否需要更新"""
        days_old = (current_time - publish_time) // 86400

        for threshold, frequency in sorted(UPDATE_RULES.items()):
            if days_old <= threshold:
                self.task_counter += 1
                return self.task_counter % frequency == 0
        return False

    def filter_posts_to_update(self, posts: List[Dict]) -> List[Dict]:
        """筛选需要更新的作品"""
        current_time = int(time.time())
        return [p for p in posts if self.should_update(p['publish_time'], current_time)]

    def calculate_delay(self, total_authors: int, total_posts: int, target_minutes: int = 3) -> float:
        """计算动态延时"""
        total_requests = total_authors + total_posts
        return (target_minutes * 60) / max(total_requests, 1)
