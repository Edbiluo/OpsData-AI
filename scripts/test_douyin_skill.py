import asyncio
import sys
sys.path.insert(0, 'project/skills')

from douyin_data_fetcher import fetch_user_videos
from data_exporter import export_to_csv
from datetime import datetime

async def main():
    print("=== 抖音博主作品数据获取测试 ===\n")

    # 示例：输入博主主页链接
    user_url = input("请输入博主主页链接: ").strip()
    max_count = input("获取作品数量 (默认20): ").strip()
    max_count = int(max_count) if max_count.isdigit() else 20

    print(f"\n正在获取数据...")
    result = await fetch_user_videos(user_url, max_count)

    if result["success"]:
        print(f"✓ 成功获取 {result['count']} 个作品")

        # 导出数据
        filename = f"douyin_videos_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
        export_to_csv(result["data"], filename)
        print(f"✓ 数据已导出: {filename}")
    else:
        print(f"✗ 获取失败: {result['error']}")

if __name__ == "__main__":
    asyncio.run(main())
