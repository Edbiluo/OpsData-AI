"""
增量分析与Excel导出模块
"""
import pandas as pd
from datetime import datetime
from typing import List, Dict

class DataAnalyzer:
    def __init__(self, db_handler):
        self.db = db_handler

    def calculate_compare(self, post: Dict, snapshot_time: datetime) -> Dict:
        """计算增量数据"""
        last = self.db.get_last_snapshot(post['post_id'])

        if not last:
            return {
                'post_id': post['post_id'],
                'compare_time': snapshot_time,
                'time_interval_hours': 0,
                'digg_delta': 0,
                'comment_delta': 0,
                'share_delta': 0,
                'collect_delta': 0,
                'digg_growth_rate': 0,
                'comment_growth_rate': 0,
                'share_growth_rate': 0,
                'collect_growth_rate': 0
            }

        time_diff = (snapshot_time - last['snapshot_time']).total_seconds() / 3600

        def calc_rate(new, old):
            return round((new - old) / old, 4) if old > 0 else 0

        return {
            'post_id': post['post_id'],
            'compare_time': snapshot_time,
            'time_interval_hours': round(time_diff, 2),
            'digg_delta': post['digg_count'] - last['digg_count'],
            'comment_delta': post['comment_count'] - last['comment_count'],
            'share_delta': post['share_count'] - last['share_count'],
            'collect_delta': post['collect_count'] - last['collect_count'],
            'digg_growth_rate': calc_rate(post['digg_count'], last['digg_count']),
            'comment_growth_rate': calc_rate(post['comment_count'], last['comment_count']),
            'share_growth_rate': calc_rate(post['share_count'], last['share_count']),
            'collect_growth_rate': calc_rate(post['collect_count'], last['collect_count'])
        }

    def export_to_excel(self, output_path: str):
        """导出分析报告到Excel"""
        self.db.cursor.execute("""
            SELECT
                p.post_id, p.title, p.duration,
                DATE_FORMAT(FROM_UNIXTIME(p.publish_time), '%Y-%m-%d %H:%i') as publish_time,
                s.digg_count, s.comment_count, s.share_count, s.collect_count,
                c.digg_delta, c.comment_delta, c.share_delta, c.collect_delta,
                c.digg_growth_rate, c.comment_growth_rate, c.share_growth_rate, c.collect_growth_rate,
                c.time_interval_hours
            FROM Dim_Post p
            LEFT JOIN Fact_Post_Snapshot s ON p.post_id = s.post_id
            LEFT JOIN Fact_Post_Compare c ON p.post_id = c.post_id
            WHERE s.snapshot_time = (SELECT MAX(snapshot_time) FROM Fact_Post_Snapshot WHERE post_id = p.post_id)
            AND (c.compare_time = (SELECT MAX(compare_time) FROM Fact_Post_Compare WHERE post_id = p.post_id) OR c.compare_time IS NULL)
            ORDER BY p.publish_time DESC
        """)
        posts_data = self.db.cursor.fetchall()

        self.db.cursor.execute("""
            SELECT author_name, follower_count, total_favorited, aweme_count, update_time
            FROM Dim_Author
            LIMIT 1
        """)
        author_data = self.db.cursor.fetchone()

        with pd.ExcelWriter(output_path, engine='openpyxl') as writer:
            if posts_data:
                df_posts = pd.DataFrame(posts_data)
                df_posts.to_excel(writer, sheet_name='作品数据', index=False)

            if author_data:
                df_author = pd.DataFrame([author_data])
                df_author.to_excel(writer, sheet_name='作者数据', index=False)
