import sys
sys.path.insert(0, 'project/skills')

from douyin_simple_fetcher import DouyinSimpleFetcher
import csv
from datetime import datetime

print("=== Douyin Data Fetcher ===\n")
print("Please provide your Douyin Cookie:")
print("(Open douyin.com in browser, F12 > Network > Copy Cookie)\n")

cookie = input("Cookie: ").strip()

if not cookie:
    print("Error: Cookie is required")
    sys.exit(1)

user_url = "https://www.douyin.com/user/MS4wLjABAAAADzjlxfC2qYq59zZrhoVtQiKKVncEDVW-62oDtwugPgs4T77it447EX7sWB_8QoCa"

print("\nFetching data...")

fetcher = DouyinSimpleFetcher(cookie=cookie)
result = fetcher.fetch_user_videos(user_url, max_count=20)

if result["success"]:
    print(f"Success: {result['count']} videos fetched")

    filename = f"douyin_data_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
    with open(filename, 'w', newline='', encoding='utf-8-sig') as f:
        if result["data"]:
            writer = csv.DictWriter(f, fieldnames=result["data"][0].keys())
            writer.writeheader()
            writer.writerows(result["data"])

    print(f"Exported: {filename}")
else:
    print(f"Failed: {result['error']}")
