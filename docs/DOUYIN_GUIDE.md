# 抖音数据获取完整指南

## 任务完成情况

✓ 按照工作流程找到了GitHub开源项目：Evil0ctal/Douyin_TikTok_Download_API
✓ 分析了核心代码，找到了获取博主作品的API方法
✓ 创建了skill并注册到skill_registry.py
✓ 创建了task_workflow.md记录工作方法

## 项目信息

- GitHub: https://github.com/Evil0ctal/Douyin_TikTok_Download_API
- 本地路径: douyin_api_tool/
- 核心方法: DouyinWebCrawler.fetch_user_post_videos()

## 使用步骤

### 1. 安装依赖（需要Rust环境）

由于项目依赖pydantic_core需要编译，建议：
- 方案A: 安装预编译版本的pydantic
- 方案B: 使用项目提供的Docker部署

### 2. 配置Cookie

编辑 `douyin_api_tool/crawlers/douyin/web/config.yaml`
在浏览器登录抖音后，复制Cookie填入配置文件

### 3. 运行脚本

```bash
python fetch_douyin_data.py
```

## 获取的数据字段

- 标题
- 播放数
- 点赞数
- 评论数
- 分享数
- 收藏数
- 视频ID
- 创建时间

## 导出格式

CSV文件，文件名：douyin_videos_时间戳.csv

## 注意事项

1. 需要有效的抖音Cookie
2. 注意API限流
3. 遵守平台服务协议
