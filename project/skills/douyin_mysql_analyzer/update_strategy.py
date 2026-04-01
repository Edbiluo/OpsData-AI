"""智能更新策略 v5.0"""
import time
from datetime import datetime, timedelta
from typing import List, Dict, Set

class UpdateStrategy:
    """按发布时间分级更新策略"""

    @staticmethod
    def should_update(publish_time: int, last_update_date: str, today: str) -> bool:
        """判断作品是否需要更新

        规则：
        - 发布≤30天：每日更新
        - 30天<发布≤60天：每2天更新
        - 60天<发布≤90天：每周更新
        - 发布>90天：每月更新
        """
        if not last_update_date:
            return True

        if last_update_date == today:
            return False

        now = int(time.time())
        days_since_publish = (now - publish_time) // 86400

        last_date = datetime.strptime(last_update_date, '%Y%m%d')
        today_date = datetime.strptime(today, '%Y%m%d')
        days_since_update = (today_date - last_date).days

        if days_since_publish <= 30:
            return days_since_update >= 1
        elif days_since_publish <= 60:
            return days_since_update >= 2
        elif days_since_publish <= 90:
            return days_since_update >= 7
        else:
            return days_since_update >= 30

    @staticmethod
    def classify_posts(posts: List[Dict], existing_ids: Set[str], db_posts: List[Dict],
                      last_snapshots: Dict[str, str], today: str) -> Dict[str, List]:
        """分类作品：新增/需更新/无需更新"""
        new_posts = []
        update_posts = []
        skip_posts = []

        db_publish_times = {p['Post_ID']: p['Publish_Time'] for p in db_posts}

        for post in posts:
            post_id = post['post_id']

            if post_id not in existing_ids:
                new_posts.append(post)
            else:
                publish_time = db_publish_times.get(post_id, post['publish_time'])
                last_date = last_snapshots.get(post_id)

                if UpdateStrategy.should_update(publish_time, last_date, today):
                    update_posts.append(post)
                else:
                    skip_posts.append(post_id)

        return {
            'new': new_posts,
            'update': update_posts,
            'skip': skip_posts
        }
