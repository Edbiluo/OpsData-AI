# 抖音数据采集系统 v4.0 - 时序快照架构

## 核心特性
- MySQL时序快照架构（4表设计，仅INSERT）
- 智能增量更新（按发布时间自动调整频率）
- 高并发反爬（动态限流+自适应延时+重试机制）
- 数据对比与增长率计算
- Excel报表自动导出

## 快速开始

### 1. 安装依赖
```bash
pip install -r requirements.txt
```

### 2. 配置环境
复制 `.env.example` 为 `.env`，填写：
```
MYSQL_HOST=localhost
MYSQL_PORT=3306
MYSQL_USER=root
MYSQL_PASSWORD=your_password
MYSQL_DATABASE=douyin_data
DOUYIN_SEC_UIDS=MS4wLjABAAAA_xxx,MS4wLjABAAAA_yyy
DOUYIN_COOKIES=your_cookies
```

### 3. 初始化数据库
```bash
mysql -u root -p < database_schema.sql
```

### 4. 运行采集
```bash
python main.py
# 或 Windows计划任务
run.bat
```

## 数据库表结构
- `Authors_Table`: 作者基础信息
- `Dim_Posts`: 作品静态信息（不变数据）
- `Fact_Post_Snapshots`: 作品动态快照（每次新增）
- `Fact_Post_Compare`: 快照差值对比

## 智能增量规则
- ≤30天: 每次更新
- 30-60天: 每2次更新1次
- 60-90天: 每周更新1次
- >90天: 每月更新1次
