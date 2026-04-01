# 抖音数据采集系统架构文档 v5.0

## 一、数据库三级表结构

```
┌─────────────────────────────────────────────────────────────────┐
│                     Authors_Table (博主基础表)                    │
├─────────────────────────────────────────────────────────────────┤
│ Author_ID (PK)          │ 博主唯一ID                             │
│ Author_Name             │ 博主名称                               │
│ Fans_Count              │ 粉丝数（API限制，标记为0）              │
│ Total_Likes             │ 总获赞数                               │
│ Total_Posts             │ 作品总数                               │
│ Last_Post_Time          │ 最后发布时间                           │
│ Update_Time             │ 更新时间（每日保留最后一次）            │
└─────────────────────────────────────────────────────────────────┘
                                  │
                                  │ 1:N
                                  ▼
┌─────────────────────────────────────────────────────────────────┐
│                  Dim_Posts (作品维度表 - 不变信息)                │
├─────────────────────────────────────────────────────────────────┤
│ Post_ID (PK)            │ 作品唯一ID                             │
│ Author_ID (FK)          │ 博主ID                                 │
│ Publish_Time            │ 发布时间戳                             │
│ Duration                │ 时长（秒）                             │
│ Post_Type               │ 类型（Video/Image）                    │
│ Title                   │ 标题                                   │
│ URL                     │ 链接                                   │
│ Create_Time             │ 入库时间（仅首次插入，永不修改）        │
└─────────────────────────────────────────────────────────────────┘
                                  │
                                  │ 1:N
                                  ▼
┌─────────────────────────────────────────────────────────────────┐
│          Fact_Post_Daily_Snapshots (每日快照表 - 动态数据)        │
├─────────────────────────────────────────────────────────────────┤
│ Snapshot_ID (PK)        │ 快照自增ID                             │
│ Post_ID (FK)            │ 作品ID                                 │
│ Capture_Date            │ 快照日期（YYYYMMDD）                   │
│ Likes                   │ 点赞数                                 │
│ Comments                │ 评论数                                 │
│ Shares                  │ 分享数                                 │
│ Collects                │ 收藏数                                 │
│ Views                   │ 播放数                                 │
│ Update_Time             │ 更新时间                               │
│ UNIQUE(Post_ID, Capture_Date) │ 唯一约束：每天每作品仅一条        │
└─────────────────────────────────────────────────────────────────┘
```

## 二、智能分级更新策略

```
作品发布时间判断
    │
    ├─ ≤30天  ────→ 每日更新（高频监控）
    │
    ├─ 30-60天 ───→ 每2天更新（中频监控）
    │
    ├─ 60-90天 ───→ 每周更新（低频监控）
    │
    └─ >90天  ────→ 每月更新（归档监控）
```

## 三、每日执行工作流程

```
开始执行
    │
    ▼
1. 加载配置（douyin_config.json）
    │
    ▼
2. 更新博主主页数据
    │── 采集博主信息（粉丝、获赞、作品数）
    └── UPSERT到Authors_Table（保留当日最后一次）
    │
    ▼
3. 采集所有作品数据
    │── 分页获取作品列表
    └── 获取作品动态数据（点赞、评论、分享等）
    │
    ▼
4. 作品分类处理
    │
    ├─ 新增作品（Post_ID不在Dim_Posts）
    │   │── INSERT到Dim_Posts（基础信息）
    │   └── UPSERT到Fact_Post_Daily_Snapshots（今日快照）
    │
    ├─ 需更新作品（按分级策略判断）
    │   └── UPSERT到Fact_Post_Daily_Snapshots（今日快照覆盖）
    │
    └─ 无需更新作品
        └── 复制前日快照到今日（避免重复请求）
    │
    ▼
5. 导出Excel报表
    │── 生成douyin_snapshot_YYYYMMDD_*.xlsx
    └── 保存到data/report/
    │
    ▼
执行完成
```

## 四、核心规则

### 4.1 当日快照覆盖规则
- **唯一约束**: `UNIQUE(Post_ID, Capture_Date)`
- **覆盖策略**: `ON CONFLICT DO UPDATE`
- **效果**: 同一天多次执行，仅保留最后一次数据

### 4.2 新增作品识别算法
```python
existing_ids = db.get_existing_post_ids()  # 从Dim_Posts获取已有ID
for post in posts:
    if post['post_id'] not in existing_ids:
        # 新增作品：插入Dim_Posts + 当日快照
        db.insert_post_static(post)
        db.upsert_daily_snapshot(post['post_id'], today, post)
```

### 4.3 反爬策略
- 基础延时: 0.5秒/请求
- 随机抖动: +0-1秒
- 重试机制: 最多2次
- 代理绕过: `proxies={"http":None,"https":None}`

## 五、文件路径规范

```
OpsData-AI/
├── douyin_config.json          # 配置文件（cookies + 博主列表）
├── data/
│   ├── db/
│   │   └── douyin_data.db      # SQLite数据库
│   ├── report/
│   │   └── douyin_snapshot_*.xlsx  # Excel报表
│   └── log/                    # 日志文件（预留）
└── project/skills/douyin_mysql_analyzer/
    ├── main_v5.py              # 主程序入口
    ├── db_v5.py                # 数据库操作
    ├── update_strategy.py      # 智能更新策略
    ├── fetcher.py              # 数据采集器
    ├── config_loader.py        # 配置加载器
    └── exporter.py             # Excel导出器
```

## 六、使用示例

### 配置文件示例
```json
{
  "cookies": "你的抖音cookies",
  "authors": [
    {
      "name": "博主名称",
      "sec_uid": "MS4wLjABAAAA..."
    }
  ]
}
```

### 执行命令
```bash
cd project/skills/douyin_mysql_analyzer
python main_v5.py
```

### 输出示例
```
[0s] Manager: 初始化数据库...
[0s] Manager: [1/2] 采集博主主页...
[13s] Manager: 获取 92 个作品
[29s] Manager: [OK] 博主1: New:92 Update:0 Skip:0
[SUCCESS] 2 authors | New:265 Update:0 Skip:0
[REPORT] D:\project\OpsData-AI\data\report/douyin_snapshot_20260401_*.xlsx
```
