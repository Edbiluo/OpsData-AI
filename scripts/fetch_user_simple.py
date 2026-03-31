import requests
import csv
from datetime import datetime

COOKIE = """enter_pc_once=1; ttwid=1%7CyRMK5WrbiIFliBrrXDvCnSFTfb9vtYqLbGkX-2J8csQ%7C1774836081%7C1c0d05a86c897a14bfe701ac13def5fb8ae32f02423968e3e7788d9d491e75d8; odin_tt=5d9e89bf052d7ed512eb444b8643b3c8fa173bd9687463628559c965056bdeb58268fbfcaf3acd683c040791f3f7c774"""

headers = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
    "Cookie": COOKIE
}

url = "https://www.douyin.com/user/MS4wLjABAAAADzjlxfC2qYq59zZrhoVtQiKKVncEDVW-62oDtwugPgs4T77it447EX7sWB_8QoCa"

print("Fetching user page...")

try:
    response = requests.get(url, headers=headers, timeout=10)
    print(f"Status: {response.status_code}")

    if response.status_code == 200:
        # 简单提取信息
        user_data = {
            "用户链接": url,
            "状态码": response.status_code,
            "采集时间": datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        }

        # 导出CSV
        filename = f"data/user_info_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
        with open(filename, 'w', newline='', encoding='utf-8-sig') as f:
            writer = csv.DictWriter(f, fieldnames=user_data.keys())
            writer.writeheader()
            writer.writerow(user_data)

        print(f"Success: {filename}")
    else:
        print(f"Failed: Status {response.status_code}")

except Exception as e:
    print(f"Error: {e}")
