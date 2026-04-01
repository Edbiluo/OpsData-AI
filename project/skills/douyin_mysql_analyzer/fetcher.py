"""抖音数据采集器 v4.0 - 高并发反爬+智能限流"""
import requests
import time
import random
from datetime import datetime
from typing import Dict, List, Optional

class DouyinFetcher:
    def __init__(self, sec_uid: str, cookie: str, delay: float = 2.0, max_retry: int = 3):
        self.sec_uid = sec_uid
        self.headers = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36', 'Cookie': cookie, 'Referer': 'https://www.douyin.com/'}
        self.proxies = {"http": None, "https": None}
        self.delay = delay
        self.max_retry = max_retry
        self.request_count = 0

    def _request_with_retry(self, url: str) -> Optional[Dict]:
        """带重试的请求"""
        for attempt in range(self.max_retry):
            try:
                time.sleep(self.delay + random.uniform(0, 1))
                resp = requests.get(url, headers=self.headers, proxies=self.proxies, timeout=10)
                self.request_count += 1
                if resp.status_code == 200:
                    return resp.json()
            except Exception as e:
                if attempt == self.max_retry - 1:
                    print(f"请求失败(重试{attempt+1}次): {e}")
        return None

    def fetch_author_info(self) -> Optional[Dict]:
        """获取作者信息（从HTML页面提取）"""
        import re
        import json
        import urllib.parse

        url = f"https://www.douyin.com/user/{self.sec_uid}"
        try:
            time.sleep(self.delay)
            resp = requests.get(url, headers=self.headers, proxies=self.proxies, timeout=10)
            if resp.status_code == 200:
                match = re.search(r'<script id="RENDER_DATA" type="application/json">(.*?)</script>', resp.text)
                if match:
                    data_str = urllib.parse.unquote(match.group(1))
                    data = json.loads(data_str)
                    if 'app' in data and 'user' in data['app'] and 'info' in data['app']['user']:
                        user = data['app']['user']['info']
                        return {
                            'author_id': user['uid'],
                            'name': user['nickname'],
                            'fans': int(user.get('followerCount', 0)),
                            'likes': int(user.get('totalFavorited', 0)),
                            'posts': int(user.get('awemeCount', 0)),
                            'last_post_time': 0
                        }
        except Exception as e:
            print(f"获取作者信息失败: {e}")
        return None

    def fetch_all_posts(self) -> List[Dict]:
        """获取所有作品数据（分页+扩展字段）"""
        posts = []
        max_cursor = 0
        has_more = True

        while has_more:
            url = f"https://www.douyin.com/aweme/v1/web/aweme/post/?device_platform=webapp&aid=6383&channel=channel_pc_web&sec_user_id={self.sec_uid}&max_cursor={max_cursor}&count=20"
            data = self._request_with_retry(url)
            if not data or data.get('status_code') != 0:
                break

            for aweme in data.get('aweme_list', []):
                post_type = 'Video' if aweme.get('video') else 'Image'
                posts.append({
                    'post_id': aweme['aweme_id'],
                    'author_id': aweme['author']['uid'],
                    'author_name': aweme['author'].get('nickname', 'Unknown'),
                    'title': aweme.get('desc', ''),
                    'url': aweme['video']['play_addr']['url_list'][0] if aweme.get('video') else aweme.get('share_url', ''),
                    'duration': aweme['video'].get('duration', 0) // 1000 if aweme.get('video') else 0,
                    'publish_time': aweme.get('create_time', 0),
                    'post_type': post_type,
                    'likes': aweme['statistics'].get('digg_count', 0),
                    'comments': aweme['statistics'].get('comment_count', 0),
                    'shares': aweme['statistics'].get('share_count', 0),
                    'collects': aweme['statistics'].get('collect_count', 0),
                    'views': aweme['statistics'].get('play_count', 0)
                })

            has_more = data.get('has_more', 0) == 1
            max_cursor = data.get('max_cursor', 0)

        return posts
