import sys
sys.path.insert(0, 'project/skills')

from douyin_simple_fetcher import DouyinSimpleFetcher
import csv
from datetime import datetime

# 配置Cookie（需要从浏览器获取）
COOKIE = ""  # 在这里填入你的抖音Cookie

# 测试链接
user_url = "https://www.douyin.com/user/MS4wLjABAAAADzjlxfC2qYq59zZrhoVtQiKKVncEDVW-62oDtwugPgs4T77it447EX7sWB_8QoCa"

print("=== Pure Python Douyin Fetcher Test ===\n")

fetcher = DouyinSimpleFetcher(cookie=COOKIE)
result = fetcher.fetch_user_videos(user_url, max_count=10)

if result["success"]:
    print(f"Success: {result['count']} videos fetched\n")

    # 导出CSV
    filename = f"douyin_simple_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
    with open(filename, 'w', newline='', encoding='utf-8-sig') as f:
        if result["data"]:
            writer = csv.DictWriter(f, fieldnames=result["data"][0].keys())
            writer.writeheader()
            writer.writerows(result["data"])

    print(f"Exported: {filename}")
else:
    print(f"Failed: {result['error']}")
