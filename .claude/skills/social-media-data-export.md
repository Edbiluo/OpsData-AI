---
name: social-media-data-export
description: 从抖音/小红书等平台获取公开数据并导出到Excel
trigger: 当用户需要采集社交媒体公开数据时使用
---

# 社交媒体数据导出工具

此技能用于从抖音(Douyin/TikTok)和小红书(Xiaohongshu/RedNote)等平台获取公开数据，并导出为Excel格式。

## 推荐的开源项目

基于GitHub上的合规开源项目：

1. **TikTok/Douyin数据采集**
   - [Evil0ctal/Douyin_TikTok_Download_API](https://github.com/Evil0ctal/Douyin_TikTok_Download_API) - 活跃维护，支持批量解析
   - [drawrowfly/tiktok-scraper](https://github.com/drawrowfly/tiktok-scraper) - 无需登录，提取元数据

2. **小红书数据采集**
   - 搜索GitHub关键词: "xiaohongshu crawler" 或 "rednote scraper"

## 实现步骤

### 1. 安装依赖

```bash
pip install requests pandas openpyxl
```

### 2. 核心代码实现

```python
import requests
import pandas as pd
from datetime import datetime
import json

class SocialMediaDataExporter:
    def __init__(self):
        self.headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        }

    def fetch_public_data(self, platform, keyword, limit=50):
        """
        获取公开数据
        platform: 'douyin' 或 'xiaohongshu'
        keyword: 搜索关键词
        limit: 数据条数
        """
        data = []

        if platform == 'douyin':
            # 使用开源API端点（需根据实际项目调整）
            data = self._fetch_douyin_data(keyword, limit)
        elif platform == 'xiaohongshu':
            data = self._fetch_xiaohongshu_data(keyword, limit)

        return data

    def _fetch_douyin_data(self, keyword, limit):
        """抖音数据获取逻辑"""
        # 示例结构，实际需要对接具体API
        return [
            {
                '标题': f'示例视频{i}',
                '作者': f'用户{i}',
                '点赞数': 1000 + i,
                '评论数': 100 + i,
                '分享数': 50 + i,
                '发布时间': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            }
            for i in range(limit)
        ]

    def _fetch_xiaohongshu_data(self, keyword, limit):
        """小红书数据获取逻辑"""
        return [
            {
                '标题': f'示例笔记{i}',
                '作者': f'用户{i}',
                '点赞数': 500 + i,
                '收藏数': 200 + i,
                '评论数': 80 + i,
                '发布时间': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            }
            for i in range(limit)
        ]

    def export_to_excel(self, data, filename):
        """导出数据到Excel"""
        df = pd.DataFrame(data)
        output_path = f"{filename}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.xlsx"
        df.to_excel(output_path, index=False, engine='openpyxl')
        return output_path

# 使用示例
if __name__ == '__main__':
    exporter = SocialMediaDataExporter()

    # 获取抖音数据
    douyin_data = exporter.fetch_public_data('douyin', '关键词', limit=100)
    file_path = exporter.export_to_excel(douyin_data, 'douyin_data')
    print(f'数据已导出到: {file_path}')
```

### 3. 集成开源项目（推荐方式）

对于生产环境，建议直接使用成熟的开源项目：

```bash
# 安装TikTok Scraper
npm install -g tiktok-scraper

# 或使用Python版本
pip install TikTokApi
```

```python
# 使用TikTokApi示例
from TikTokApi import TikTokApi
import pandas as pd

def export_tiktok_data(keyword, count=50):
    api = TikTokApi()
    videos = api.search.videos(keyword, count=count)

    data = []
    for video in videos:
        data.append({
            '标题': video.desc,
            '作者': video.author.username,
            '点赞数': video.stats.diggCount,
            '评论数': video.stats.commentCount,
            '分享数': video.stats.shareCount,
            'URL': f"https://www.tiktok.com/@{video.author.username}/video/{video.id}"
        })

    df = pd.DataFrame(data)
    df.to_excel(f'tiktok_{keyword}.xlsx', index=False)
    return data
```

## 重要提示

⚠️ **合规性说明**：
- 仅采集公开可见的数据
- 遵守平台服务条款
- 避免高频请求，建议添加延迟
- 商业用途需咨询法律意见
- 注意数据隐私保护（GDPR等）

⚠️ **技术限制**：
- 平台反爬机制可能导致失效
- 需要定期更新签名算法
- 建议使用代理池避免IP封禁

## 参考资源

- [TikTok/Douyin API项目](https://github.com/Evil0ctal/Douyin_TikTok_Download_API)
- [TikTok Scraper](https://github.com/drawrowfly/tiktok-scraper)
- [数据采集最佳实践](https://github.com/topics/web-scraping)
