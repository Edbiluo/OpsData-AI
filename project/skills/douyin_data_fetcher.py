# 抖音数据获取技能 v1.0
import asyncio
import sys
import os

# 添加douyin_api_tool到路径
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..', 'douyin_api_tool'))

from crawlers.douyin.web.web_crawler import DouyinWebCrawler
from crawlers.douyin.web.utils import SecUserIdFetcher

async def fetch_user_videos(user_url, max_count=20):
    """
    获取博主作品数据
    :param user_url: 博主主页链接
    :param max_count: 最大获取数量
    :return: 作品数据列表
    """
    try:
        # 初始化爬虫
        crawler = DouyinWebCrawler()

        # 从URL提取sec_user_id
        sec_user_id = await SecUserIdFetcher.get_sec_user_id(user_url)

        videos_data = []
        max_cursor = 0

        while len(videos_data) < max_count:
            # 每次获取20条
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
                    '收藏数': aweme.get('statistics', {}).get('collect_count', 0),
                    '视频ID': aweme.get('aweme_id', ''),
                    '创建时间': aweme.get('create_time', 0),
                }
                videos_data.append(video_info)

            # 检查是否还有更多数据
            if not response.get('has_more', False):
                break
            max_cursor = response.get('max_cursor', 0)

        return {"success": True, "data": videos_data, "count": len(videos_data)}

    except Exception as e:
        return {"success": False, "error": str(e)}
