# 抖音博主数据获取 + CPM预算计算
# 用法：python project/run_cpm_calc.py
# 需要：在下方填入有效的抖音 Cookie

import sys
import os
import json
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from project.skills.douyin_simple_fetcher import DouyinSimpleFetcher

# ===== 配置区 =====
USER_URL = "https://www.douyin.com/user/MS4wLjABAAAAq4QJWuTBTuzeA8ucKYm0FtFR57sj5PyZJYP7jM6eZLr8XuXooft10kXRpy6R0sw7"
CPM = 30          # 每千次播放费用（元）
MAX_VIDEOS = 30   # 取最近N条视频计算均值（None=全量）

# 从 douyin_config.json 读取 Cookie
_config_path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "douyin_config.json")
with open(_config_path, "r", encoding="utf-8") as _f:
    COOKIE = json.load(_f).get("cookies", "")

def calc_cpm_budget(avg_play, cpm):
    """预算 = 平均播放量 / 1000 × CPM"""
    return round(avg_play / 1000 * cpm, 2)

def main():
    print(f"[目标博主] {USER_URL}")
    print(f"[CPM设定] {CPM} 元/千次播放")
    print("-" * 50)

    fetcher = DouyinSimpleFetcher(cookie=COOKIE)
    result = fetcher.fetch_user_videos(USER_URL, max_count=MAX_VIDEOS)

    if not result["success"]:
        print(f"[FAIL] 获取失败：{result['error']}")
        return

    videos = result["data"]
    print(f"\n[OK] 获取到 {len(videos)} 条视频\n")

    # 统计
    play_counts = [v["播放量"] for v in videos]
    avg_play = sum(play_counts) / len(play_counts) if play_counts else 0
    max_play = max(play_counts) if play_counts else 0
    min_play = min(play_counts) if play_counts else 0

    budget = calc_cpm_budget(avg_play, CPM)

    print(f"{'指标':<15} {'数值':>15}")
    print("-" * 32)
    print(f"{'视频数量':<15} {len(videos):>15}")
    print(f"{'平均播放量':<15} {avg_play:>15,.0f}")
    print(f"{'最高播放量':<15} {max_play:>15,}")
    print(f"{'最低播放量':<15} {min_play:>15,}")
    print("-" * 32)
    print(f"{'CPM':<15} {CPM:>14} 元")
    print(f"{'预估单条预算':<15} {budget:>14,.2f} 元")
    print()

    # 导出CSV
    csv_path = fetcher.export_csv(videos)
    print(f"[CSV] 数据已导出：{csv_path}")

if __name__ == "__main__":
    main()
