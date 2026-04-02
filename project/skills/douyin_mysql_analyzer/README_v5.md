# 抖音数据采集系统 v5.0 使用说明

## 快速开始

### 1. 配置文件
编辑根目录 `douyin_config.json`：
```json
{
  "cookies": "你的抖音cookies",
  "authors": [
    {
      "name": "博主名称",
      "sec_uid": "博主的sec_uid"
    }
  ]
}
```

### 2. 运行采集
```bash
cd project/skills/douyin_mysql_analyzer
python main_v5.py
```

## 核心特性

### 三级表架构
- **Authors_Table**: 博主基础信息（每日更新最后一次）
- **Dim_Posts**: 作品不变信息（仅首次插入）
- **Fact_Post_Daily_Snapshots**: 每日快照（按天存储，当日覆盖）

### 智能更新策略
- 发布≤30天：每日更新
- 30-60天：每2天更新
- 60-90天：每周更新
- >90天：每月更新

### 数据存储
- 数据库：`data/db/douyin_data.db`
- 报表：`data/report/douyin_snapshot_YYYYMMDD_*.xlsx`
- 日志：`data/log/`

## 注意事项
- 当日多次执行仅保留最后一次数据
- 新增作品自动识别并入库
- 无需更新作品自动复制前日数据
- **API限制**：粉丝数和播放数字段已被抖音限制，均为0
