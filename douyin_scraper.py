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
    print("登录完成后，输入要采集的博主主页链接（输入 'done' 结束）：")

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
        filename = f"douyin_data_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
        await manager.export_to_excel(data_list, filename)

    await manager.close()


if __name__ == "__main__":
    asyncio.run(main())
