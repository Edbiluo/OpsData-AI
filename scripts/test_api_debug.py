import sys
sys.path.insert(0, 'project/skills')

from douyin_simple_fetcher import DouyinSimpleFetcher

COOKIE = """enter_pc_once=1; ttwid=1%7CyRMK5WrbiIFliBrrXDvCnSFTfb9vtYqLbGkX-2J8csQ%7C1774836081%7C1c0d05a86c897a14bfe701ac13def5fb8ae32f02423968e3e7788d9d491e75d8; odin_tt=a0b54b8e744bb564840a37062ea3bb526790d14b808b72fff32701f39becfa5c928c3d249605d69a68a0e196042bbd911826f63d0fe630125a1f081cef14b7bdfccb2bafad96164ee8df594f7d40f109"""

user_url = "https://www.douyin.com/user/MS4wLjABAAAADzjlxfC2qYq59zZrhoVtQiKKVncEDVW-62oDtwugPgs4T77it447EX7sWB_8QoCa"

print("Testing API connection...")

fetcher = DouyinSimpleFetcher(cookie=COOKIE.strip())
sec_uid = fetcher.extract_sec_uid(user_url)

print(f"Extracted sec_uid: {sec_uid}")

import requests
api_url = f"https://www.douyin.com/aweme/v1/web/aweme/post/?sec_user_id={sec_uid}&count=5&max_cursor=0"

print(f"Testing URL: {api_url[:80]}...")

try:
    response = requests.get(api_url, headers=fetcher.headers, timeout=15)
    print(f"Status: {response.status_code}")
    print(f"Response length: {len(response.text)}")
    print(f"First 200 chars: {response.text[:200]}")
except Exception as e:
    print(f"Error: {type(e).__name__}: {e}")
