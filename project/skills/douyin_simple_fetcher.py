# 纯Python抖音数据获取 Skill v2.1
# 依赖：requests
# 优化：完整请求头 + 延时 + 风控对抗

import requests
import json
import time
from datetime import datetime

class DouyinSimpleFetcher:
    """纯Python实现的抖音数据获取器 - 优化版"""

    def __init__(self, cookie=""):
        self.cookie = cookie
        self.headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
            "Referer": "https://www.douyin.com/",
            "Accept": "application/json, text/plain, */*",
            "Accept-Language": "zh-CN,zh;q=0.9,en;q=0.8",
            "Accept-Encoding": "gzip, deflate, br",
            "Connection": "keep-alive",
            "Cookie": cookie,
            "Sec-Fetch-Dest": "empty",
            "Sec-Fetch-Mode": "cors",
            "Sec-Fetch-Site": "same-origin"
        }

    def extract_sec_uid(self, user_url):
        """从用户主页URL提取sec_uid"""
        try:
            if "user/" in user_url:
                sec_uid = user_url.split("user/")[1].split("?")[0]
                return sec_uid
        except:
            pass
        return None

    def fetch_user_videos(self, user_url, max_count=20):
        """获取用户作品数据 - 优化版"""
        sec_uid = self.extract_sec_uid(user_url)
        if not sec_uid:
            return {"success": False, "error": "无效的用户链接"}

        videos = []
        cursor = 0

        try:
            while len(videos) < max_count:
                # 抖音Web API端点
                api_url = f"https://www.douyin.com/aweme/v1/web/aweme/post/?sec_user_id={sec_uid}&count=20&max_cursor={cursor}"

                # 添加2秒延时，模拟真人操作
                time.sleep(2)

                response = requests.get(api_url, headers=self.headers, timeout=15)

                if response.status_code != 200:
                    break

                data = response.json()
                aweme_list = data.get("aweme_list", [])

                if not aweme_list:
                    break

                for aweme in aweme_list:
                    if len(videos) >= max_count:
                        break

                    stats = aweme.get("statistics", {})
                    videos.append({
                        "标题": aweme.get("desc", ""),
                        "播放数": stats.get("play_count", 0),
                        "点赞数": stats.get("digg_count", 0),
                        "评论数": stats.get("comment_count", 0),
                        "分享数": stats.get("share_count", 0),
                        "视频ID": aweme.get("aweme_id", "")
                    })

                if not data.get("has_more", False):
                    break

                cursor = data.get("max_cursor", 0)

            return {"success": True, "data": videos, "count": len(videos)}

        except Exception as e:
            return {"success": False, "error": str(e)}
