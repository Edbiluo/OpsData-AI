import asyncio
from playwright.async_api import async_playwright
import csv
from datetime import datetime

class DouyinManager:
    def __init__(self):
        self.browser = None
        self.context = None
        self.page = None

    async def init_browser(self):
        """初始化浏览器"""
        playwright = await async_playwright().start()
        self.browser = await playwright.chromium.launch(headless=False)
        self.context = await self.browser.new_context(
            viewport={'width': 1920, 'height': 1080},
            user_agent='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        )
        self.page = await self.context.new_page()

    async def get_user_info(self, user_url):
        """获取博主主页信息"""
        await self.page.goto(user_url)
        await asyncio.sleep(3)

        user_data = {}

        try:
            # 获取昵称
            nickname = await self.page.locator('[data-e2e="user-info"] .Nu66P_ba').text_content()
            user_data['昵称'] = nickname.strip() if nickname else ''
        except:
            user_data['昵称'] = ''

        try:
            # 获取抖音号
            douyin_id = await self.page.locator('[data-e2e="user-info"] .ViF_OuYO').text_content()
            user_data['抖音号'] = douyin_id.strip() if douyin_id else ''
        except:
            user_data['抖音号'] = ''

        try:
            # 获取粉丝数、关注数、获赞数
            stats = await self.page.locator('[data-e2e="user-info"] .FnsXUXYH').all_text_contents()
            user_data['获赞'] = stats[0] if len(stats) > 0 else '0'
            user_data['粉丝'] = stats[1] if len(stats) > 1 else '0'
            user_data['关注'] = stats[2] if len(stats) > 2 else '0'
        except:
            user_data['获赞'] = '0'
            user_data['粉丝'] = '0'
            user_data['关注'] = '0'

        try:
            # 获取作品数
            works_count = await self.page.locator('[data-e2e="user-post-count"]').text_content()
            user_data['作品数'] = works_count.strip() if works_count else '0'
        except:
            user_data['作品数'] = '0'

        user_data['采集时间'] = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        user_data['主页链接'] = user_url

        return user_data

    async def get_user_videos(self, user_url, max_videos=20):
        """获取博主作品详细信息"""
        await self.page.goto(user_url)
        await asyncio.sleep(3)

        videos_data = []

        # 获取博主昵称
        try:
            nickname = await self.page.locator('[data-e2e="user-info"] .Nu66P_ba').text_content()
            nickname = nickname.strip() if nickname else '未知'
        except:
            nickname = '未知'

        # 滚动加载更多视频
        for _ in range(3):
            await self.page.evaluate('window.scrollTo(0, document.body.scrollHeight)')
            await asyncio.sleep(2)

        # 获取视频列表
        video_items = await self.page.locator('[data-e2e="user-post-item"]').all()

        for idx, item in enumerate(video_items[:max_videos]):
            try:
                video_data = {'博主': nickname}

                # 获取视频标题
                try:
                    title = await item.locator('[data-e2e="video-title"]').text_content()
                    video_data['标题'] = title.strip() if title else ''
                except:
                    video_data['标题'] = ''

                # 获取播放数
                try:
                    play_count = await item.locator('[data-e2e="video-play-count"]').text_content()
                    video_data['播放数'] = play_count.strip() if play_count else '0'
                except:
                    video_data['播放数'] = '0'

                # 获取点赞数
                try:
                    like_count = await item.locator('[data-e2e="video-like-count"]').text_content()
                    video_data['点赞数'] = like_count.strip() if like_count else '0'
                except:
                    video_data['点赞数'] = '0'

                # 获取评论数
                try:
                    comment_count = await item.locator('[data-e2e="video-comment-count"]').text_content()
                    video_data['评论数'] = comment_count.strip() if comment_count else '0'
                except:
                    video_data['评论数'] = '0'

                # 获取分享数
                try:
                    share_count = await item.locator('[data-e2e="video-share-count"]').text_content()
                    video_data['分享数'] = share_count.strip() if share_count else '0'
                except:
                    video_data['分享数'] = '0'

                # 获取视频链接
                try:
                    video_link = await item.locator('a').get_attribute('href')
                    video_data['视频链接'] = f"https://www.douyin.com{video_link}" if video_link else ''
                except:
                    video_data['视频链接'] = ''

                video_data['采集时间'] = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
                videos_data.append(video_data)

            except Exception as e:
                print(f"获取第{idx+1}个视频失败: {e}")
                continue

        return videos_data

    async def export_to_excel(self, data_list, filename='douyin_data.csv'):
        """导出数据到CSV"""
        if not data_list:
            return

        keys = data_list[0].keys()
        with open(filename, 'w', newline='', encoding='utf-8-sig') as f:
            writer = csv.DictWriter(f, fieldnames=keys)
            writer.writeheader()
            writer.writerows(data_list)
        print(f"数据已导出到: {filename}")

    async def close(self):
        """关闭浏览器"""
        if self.browser:
            await self.browser.close()


async def main():
    manager = DouyinManager()
    await manager.init_browser()

    print("浏览器已启动，请手动登录抖音...")
    print("\n选择采集模式：")
    print("1. 采集博主主页信息")
    print("2. 采集博主作品详细信息")

    mode = input("请选择模式 (1/2): ").strip()

    if mode == '1':
        print("\n输入要采集的博主主页链接（输入 'done' 结束）：")
        data_list = []

        while True:
            user_url = input("博主链接: ").strip()
            if user_url.lower() == 'done':
                break
            if not user_url:
                continue

            try:
                print(f"正在采集: {user_url}")
                user_data = await manager.get_user_info(user_url)
                data_list.append(user_data)
                print(f"✓ 采集成功: {user_data.get('昵称', 'Unknown')}")
            except Exception as e:
                print(f"✗ 采集失败: {e}")

        if data_list:
            filename = f"douyin_user_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
            await manager.export_to_excel(data_list, filename)

    elif mode == '2':
        user_url = input("\n输入博主主页链接: ").strip()
        max_videos = input("采集作品数量 (默认20): ").strip()
        max_videos = int(max_videos) if max_videos.isdigit() else 20

        try:
            print(f"正在采集作品信息...")
            videos_data = await manager.get_user_videos(user_url, max_videos)
            print(f"✓ 成功采集 {len(videos_data)} 个作品")

            if videos_data:
                filename = f"douyin_videos_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
                await manager.export_to_excel(videos_data, filename)
        except Exception as e:
            print(f"✗ 采集失败: {e}")

    await manager.close()


if __name__ == "__main__":
    asyncio.run(main())
