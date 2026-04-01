"""数据对比与指标计算模块"""
from typing import Dict, Optional
from datetime import datetime

class DataComparator:
    @staticmethod
    def calculate_diff(last: Optional[Dict], current: Dict) -> Dict:
        """计算快照差值"""
        if not last:
            return {'post_id': current['Post_ID'], 'last_time': None, 'current_time': datetime.now(), 'likes_diff': 0, 'comments_diff': 0, 'shares_diff': 0, 'collects_diff': 0, 'views_diff': 0, 'growth_rate': 0.0}

        likes_diff = current['Likes'] - last['Likes']
        comments_diff = current['Comments'] - last['Comments']
        shares_diff = current['Shares'] - last['Shares']
        collects_diff = current['Collects'] - last['Collects']
        views_diff = current['Views'] - last['Views']

        total_last = last['Likes'] + last['Comments'] + last['Shares'] + last['Collects']
        total_current = current['Likes'] + current['Comments'] + current['Shares'] + current['Collects']
        growth_rate = ((total_current - total_last) / max(total_last, 1)) * 100 if total_last > 0 else 0.0

        return {'post_id': current['Post_ID'], 'last_time': last['Capture_Time'], 'current_time': datetime.now(), 'likes_diff': likes_diff, 'comments_diff': comments_diff, 'shares_diff': shares_diff, 'collects_diff': collects_diff, 'views_diff': views_diff, 'growth_rate': round(growth_rate, 2)}
