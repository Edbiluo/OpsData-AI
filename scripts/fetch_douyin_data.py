"""
使用说明：
1. 确保已安装依赖: pip install -r douyin_api_tool/requirements.txt
2. 配置Cookie: 编辑 douyin_api_tool/crawlers/douyin/web/config.yaml
3. 运行此脚本获取数据
"""
import asyncio
import sys
import os
import csv
from datetime import datetime

# 添加路径
sys.path.insert(0, 'douyin_api_tool')

from crawlers.douyin.web.web_crawler import DouyinWebCrawler
from crawlers.douyin.web.utils import SecUserIdFetcher

async def main():
    user_url = "https://www.douyin.com/user/MS4wLjABAAAADzjlxfC2qYq59zZrhoVtQiKKVncEDVW-62oDtwugPgs4T77it447EX7sWB_8QoCa"
    max_count = 10

    print(f"正在获取数据...")

    crawler = DouyinWebCrawler()
    sec_user_id = await SecUserIdFetcher.get_sec_user_id(user_url)

    videos_data = []
    max_cursor = 0

    while len(videos_data) < max_count:
        response = await crawler.fetch_user_post_videos(sec_user_id, max_cursor, 20)

        if not response or 'aweme_list' not in response:
            break

        aweme_list = response.get('aweme_list', [])
        if not aweme_list:
            break

        for aweme in aweme_list:
            if len(videos_data) >= max_count:
                break

            video_info = {
                '标题': aweme.get('desc', ''),
                '播放数': aweme.get('statistics', {}).get('play_count', 0),
                '点赞数': aweme.get('statistics', {}).get('digg_count', 0),
                '评论数': aweme.get('statistics', {}).get('comment_count', 0),
                '分享数': aweme.get('statistics', {}).get('share_count', 0),
            }
            videos_data.append(video_info)

        if not response.get('has_more', False):
            break
        max_cursor = response.get('max_cursor', 0)

    # 导出CSV
    filename = f"douyin_videos_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
    with open(filename, 'w', newline='', encoding='utf-8-sig') as f:
        writer = csv.DictWriter(f, fieldnames=videos_data[0].keys())
        writer.writeheader()
        writer.writerows(videos_data)

    print(f"✓ 成功获取 {len(videos_data)} 个作品")
    print(f"✓ 数据已导出: {filename}")

if __name__ == "__main__":
    asyncio.run(main())
