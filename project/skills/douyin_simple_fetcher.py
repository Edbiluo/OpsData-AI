# 纯Python抖音数据获取 Skill v3.0
# 依赖：requests, csv
# v3.0 核心修复：
#   1. 强制绕过系统代理（proxies={'http':None,'https':None}）
#      —— Windows环境下若 https_proxy 未运行会触发 ConnectionAbortedError(10053)
#   2. 增加完整webapp请求参数（device_platform/aid/channel等）
#      —— 缺少这些参数会导致 status_code:5（签名校验失败）
#   3. 支持分页全量拉取
#   4. 支持直接导出CSV

import requests
import json
import time
import csv
import os
from datetime import datetime


class DouyinSimpleFetcher:
    """纯Python实现的抖音数据获取器 v3.0"""

    def __init__(self, cookie=""):
        self.cookie = cookie
        # 关键修复：强制绕过系统代理，避免 10053 ConnectionAbortedError
        self.proxies = {"http": None, "https": None}
        self.headers = {
            "User-Agent": (
                "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                "AppleWebKit/537.36 (KHTML, like Gecko) "
                "Chrome/124.0.0.0 Safari/537.36"
            ),
            "Referer": "https://www.douyin.com/",
            "Accept": "application/json, text/plain, */*",
            "Accept-Language": "zh-CN,zh;q=0.9,en;q=0.8",
            "Accept-Encoding": "gzip, deflate, br",
            "Connection": "keep-alive",
            "Cookie": cookie,
            "Sec-Ch-Ua": '"Chromium";v="124", "Google Chrome";v="124", "Not-A.Brand";v="99"',
            "Sec-Ch-Ua-Mobile": "?0",
            "Sec-Ch-Ua-Platform": '"Windows"',
            "Sec-Fetch-Dest": "empty",
            "Sec-Fetch-Mode": "cors",
            "Sec-Fetch-Site": "same-origin",
        }

    def extract_sec_uid(self, user_url):
        """从用户主页URL提取sec_uid"""
        try:
            if "user/" in user_url:
                return user_url.split("user/")[1].split("?")[0]
        except Exception:
            pass
        return None

    def _build_api_url(self, sec_uid, cursor=0, count=20):
        """
        构造API请求URL
        关键修复：必须携带 device_platform/aid/channel 等参数
        否则返回 status_code:5（签名校验失败）
        """
        return (
            f"https://www.douyin.com/aweme/v1/web/aweme/post/"
            f"?sec_user_id={sec_uid}"
            f"&count={count}"
            f"&max_cursor={cursor}"
            f"&device_platform=webapp"
            f"&aid=6383"
            f"&channel=channel_pc_web"
            f"&pc_client_type=1"
            f"&version_code=190500"
            f"&version_name=19.5.0"
            f"&cookie_enabled=true"
            f"&screen_width=1920"
            f"&screen_height=1080"
            f"&browser_language=zh-CN"
            f"&browser_platform=Win32"
            f"&browser_name=Chrome"
            f"&browser_version=124.0.0.0"
            f"&browser_online=true"
            f"&engine_name=Blink"
            f"&engine_version=124.0.0.0"
            f"&os_name=Windows"
            f"&os_version=10"
            f"&cpu_core_num=12"
            f"&device_memory=8"
            f"&platform=PC"
            f"&downlink=7.2"
            f"&effective_type=4g"
            f"&round_trip_time=100"
        )

    def fetch_user_videos(self, user_url, max_count=None):
        """
        获取用户全量作品数据（支持分页）
        max_count=None 表示获取全部
        """
        sec_uid = self.extract_sec_uid(user_url)
        if not sec_uid:
            return {"success": False, "error": "无效的用户链接，无法提取sec_uid"}

        videos = []
        cursor = 0
        page = 1

        try:
            while True:
                # 达到上限则停止
                if max_count and len(videos) >= max_count:
                    break

                api_url = self._build_api_url(sec_uid, cursor)
                # 关键：使用 proxies 绕过系统代理
                response = requests.get(
                    api_url,
                    headers=self.headers,
                    proxies=self.proxies,
                    timeout=15,
                )

                if response.status_code != 200:
                    return {"success": False, "error": f"HTTP {response.status_code}"}

                data = response.json()

                # status_code:5 = 签名校验失败；status_code:0 = 成功
                if data.get("status_code") != 0:
                    return {
                        "success": False,
                        "error": f"API status_code={data.get('status_code')}，可能需要更新Cookie或请求参数",
                    }

                aweme_list = data.get("aweme_list") or []
                if not aweme_list:
                    break

                for aweme in aweme_list:
                    if max_count and len(videos) >= max_count:
                        break
                    stats = aweme.get("statistics", {})
                    videos.append({
                        "序号": len(videos) + 1,
                        "视频ID": aweme.get("aweme_id", ""),
                        "标题": aweme.get("desc", ""),
                        "点赞数": stats.get("digg_count", 0),
                        "评论数": stats.get("comment_count", 0),
                        "分享数": stats.get("share_count", 0),
                        "收藏数": stats.get("collect_count", 0),
                        "视频链接": f'https://www.douyin.com/video/{aweme.get("aweme_id", "")}',
                    })

                print(f"  第{page}页: {len(aweme_list)} 条，累计 {len(videos)} 条")

                if not data.get("has_more", False):
                    break

                cursor = data.get("max_cursor", 0)
                page += 1
                time.sleep(1.5)  # 避免限流

            return {"success": True, "data": videos, "count": len(videos)}

        except Exception as e:
            return {"success": False, "error": str(e)}

    def export_csv(self, videos, output_path=None):
        """导出为CSV（UTF-8 BOM，Excel直接打开不乱码）"""
        if not videos:
            return None

        if not output_path:
            os.makedirs("project/data/output", exist_ok=True)
            ts = datetime.now().strftime("%Y%m%d_%H%M%S")
            output_path = f"project/data/output/douyin_{ts}.csv"

        fieldnames = ["序号", "视频ID", "标题", "点赞数", "评论数", "分享数", "收藏数", "视频链接"]
        with open(output_path, "w", newline="", encoding="utf-8-sig") as f:
            writer = csv.DictWriter(f, fieldnames=fieldnames)
            writer.writeheader()
            writer.writerows(videos)

        return output_path


# ===== 使用示例 =====
# fetcher = DouyinSimpleFetcher(cookie="你的Cookie")
# result = fetcher.fetch_user_videos("https://www.douyin.com/user/MS4xxx", max_count=None)
# if result["success"]:
#     path = fetcher.export_csv(result["data"])
#     print(f"导出完成: {path}，共 {result['count']} 条")
