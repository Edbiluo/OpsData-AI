---
name: platform-data-fetcher
description: 从抖音/TikTok获取博主详细数据（粉丝数、作品数、获赞数等）并导出CSV
trigger: 当用户需要采集社交媒体博主数据用于数据看板时使用
---

# 平台数据采集器

基于开源项目 [Evil0ctal/Douyin_TikTok_Download_API](https://github.com/Evil0ctal/Douyin_TikTok_Download_API) 的标准化数据采集Skill。

## 功能特性

✓ 无需登录、无需浏览器
✓ 获取博主完整数据：昵称、抖音号、粉丝数、关注数、作品数、获赞数、个性签名
✓ 自动导出CSV格式，便于数据看板分析
✓ 基于开源API，合规可靠

## 使用方法

```python
from platform_data_fetcher import PlatformDataFetcher

fetcher = PlatformDataFetcher()
sec_uid = "MS4wLjABAAAA..."  # 从博主主页URL提取

user_data = fetcher.fetch_douyin_user(sec_uid)
fetcher.export_to_csv(user_data)
```

## 数据字段

| 字段 | 说明 | 用途 |
|------|------|------|
| 昵称 | 博主昵称 | 身份识别 |
| 抖音号 | 唯一ID | 账号标识 |
| 粉丝数 | follower_count | 影响力指标 |
| 关注数 | following_count | 活跃度指标 |
| 作品数 | aweme_count | 内容产出量 |
| 获赞数 | total_favorited | 内容质量指标 |
| 个性签名 | signature | 账号定位 |
| 获取时间 | timestamp | 数据时效性 |

## API端点

- 基础URL: `https://api.douyin.wtf`
- 用户信息: `/api/douyin/web/handler_user_profile?sec_user_id={sec_uid}`

## 数据看板应用

导出的CSV可直接用于：
- Excel数据透视表
- Power BI / Tableau 可视化
- Python pandas 数据分析
- 时间序列趋势分析

## 参考资源

- [开源项目](https://github.com/Evil0ctal/Douyin_TikTok_Download_API)
- [API文档](https://api.douyin.wtf/docs)
