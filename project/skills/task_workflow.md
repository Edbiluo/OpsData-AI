# 任务执行工作流 Skill v1.0

## 工作流程

当接到新的数据获取或功能实现需求时，按以下步骤执行：

### 1. 检查现有Skills
- 查看 `skill_registry.py` 中已注册的技能
- 尝试使用现有skill完成任务
- 如果现有skill可以满足需求，直接使用

### 2. GitHub搜索开源方案
如果现有skill无法满足需求：
- 使用WebSearch搜索GitHub相关开源项目
- 关键词：平台名 + scraper/API/crawler + 年份
- 优先选择：
  - 最近更新的项目（3-6个月内）
  - Star数较多的项目
  - 有详细文档的项目

### 3. 测试开源方案
- 克隆项目到本地
- 阅读README和核心代码
- 测试关键功能是否可用
- 验证数据获取的准确性

### 4. 封装为Skill
测试成功后：
- 在 `project/skills/` 目录创建新的skill文件
- 封装核心功能为简单易用的函数
- 添加错误处理和返回标准格式
- 在 `skill_registry.py` 中注册新skill

### 5. 导出数据
- 使用 `data_exporter.py` 导出为CSV/Excel
- 文件命名：平台_数据类型_时间戳

## 注意事项

- 遵守平台服务协议和法律法规
- 注意API限流和风控
- 敏感信息使用环境变量或配置文件
- 定期检查skill是否仍然有效

## 示例

需求：获取抖音博主作品数据
1. ✗ 现有api_request skill太基础
2. ✓ 找到 Evil0ctal/Douyin_TikTok_Download_API
3. ✓ 测试 fetch_user_post_videos 方法
4. ✓ 创建 douyin_data_fetcher.py
5. ✓ 注册到 skill_registry.py
