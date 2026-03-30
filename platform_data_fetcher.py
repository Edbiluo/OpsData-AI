# -*- coding: utf-8 -*-
"""
平台数据采集器 - 基于开源API获取博主详细数据
项目来源: https://github.com/Evil0ctal/Douyin_TikTok_Download_API
"""
import json
import csv
from datetime import datetime
from urllib import request, parse, error

class PlatformDataFetcher:
    def __init__(self, api_base="https://api.douyin.wtf"):
        self.api_base = api_base
        self.headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
            'Accept': 'application/json'
        }

    def fetch_douyin_user(self, sec_uid):
        """获取抖音用户详细信息"""
        endpoint = f"{self.api_base}/api/douyin/web/handler_user_profile"
        params = {'sec_user_id': sec_uid}
        url = f"{endpoint}?{parse.urlencode(params)}"

        try:
            req = request.Request(url, headers=self.headers)
            with request.urlopen(req, timeout=15) as response:
                data = json.loads(response.read().decode('utf-8'))
                return self._parse_user_data(data)
        except error.URLError as e:
            return {'error': str(e), 'sec_uid': sec_uid}
        except Exception as e:
            return {'error': str(e), 'sec_uid': sec_uid}

    def _parse_user_data(self, api_response):
        """解析API返回的用户数据"""
        try:
            user = api_response.get('data', {}).get('user', {})

            return {
                '昵称': user.get('nickname', ''),
                '抖音号': user.get('unique_id', ''),
                'SEC_UID': user.get('sec_uid', ''),
                '粉丝数': user.get('follower_count', 0),
                '关注数': user.get('following_count', 0),
                '作品数': user.get('aweme_count', 0),
                '获赞数': user.get('total_favorited', 0),
                '个性签名': user.get('signature', ''),
                '获取时间': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            }
        except Exception as e:
            return {'error': f'解析失败: {str(e)}'}

    def export_to_csv(self, data, filename='douyin_dashboard_data'):
        """导出数据到CSV"""
        output_file = f"{filename}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
        with open(output_file, 'w', newline='', encoding='utf-8-sig') as f:
            writer = csv.DictWriter(f, fieldnames=data.keys())
            writer.writeheader()
            writer.writerow(data)
        print(f"[OK] 数据已导出: {output_file}")
        return output_file

if __name__ == '__main__':
    fetcher = PlatformDataFetcher()
    sec_uid = "MS4wLjABAAAADzjlxfC2qYq59zZrhoVtQiKKVncEDVW-62oDtwugPgs4T77it447EX7sWB_8QoCa"

    print("[Worker] 正在调用开源API获取博主数据...")
    user_data = fetcher.fetch_douyin_user(sec_uid)

    if 'error' not in user_data:
        print(f"[OK] 昵称: {user_data.get('昵称')}")
        print(f"[OK] 粉丝数: {user_data.get('粉丝数')}")
        print(f"[OK] 作品数: {user_data.get('作品数')}")
        print(f"[OK] 获赞数: {user_data.get('获赞数')}")
        fetcher.export_to_csv(user_data)
    else:
        print(f"[ERROR] {user_data.get('error')}")

