import sys
sys.path.insert(0, 'project/skills')

from douyin_simple_fetcher import DouyinSimpleFetcher
import csv
from datetime import datetime

# ===== Cookie已配置 =====
COOKIE = """enter_pc_once=1; ttwid=1%7CyRMK5WrbiIFliBrrXDvCnSFTfb9vtYqLbGkX-2J8csQ%7C1774836081%7C1c0d05a86c897a14bfe701ac13def5fb8ae32f02423968e3e7788d9d491e75d8; odin_tt=5d9e89bf052d7ed512eb444b8643b3c8fa173bd9687463628559c965056bdeb58268fbfcaf3acd683c040791f3f7c774; passport_auth_mix_state=26frco7sseapc374l1n4dy6wzw36o3e5azvdqtrlpe7bf5th"""
# ==========================================

user_url = "https://www.douyin.com/user/MS4wLjABAAAADzjlxfC2qYq59zZrhoVtQiKKVncEDVW-62oDtwugPgs4T77it447EX7sWB_8QoCa"

print("Fetching data...")

fetcher = DouyinSimpleFetcher(cookie=COOKIE.strip())
result = fetcher.fetch_user_videos(user_url, max_count=20)

if result["success"]:
    print(f"Success: {result['count']} videos")

    filename = f"data/douyin_data_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
    with open(filename, 'w', newline='', encoding='utf-8-sig') as f:
        if result["data"]:
            writer = csv.DictWriter(f, fieldnames=result["data"][0].keys())
            writer.writeheader()
            writer.writerows(result["data"])

    print(f"Exported: {filename}")
else:
    print(f"Failed: {result['error']}")
