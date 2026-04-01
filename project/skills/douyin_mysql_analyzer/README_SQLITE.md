# 抖音数据采集系统 v4.1 - SQLite版

## 核心特性
- SQLite文件型数据库（零配置，无需安装MySQL）
- 时序快照架构（4表设计，仅INSERT）
- 智能增量更新（按发布时间自动调整频率）
- 高并发反爬（动态限流+自适应延时）
- Excel报表自动导出

## 快速开始

### 1. 安装依赖
```bash
pip install -r requirements_sqlite.txt
```

### 2. 配置环境
编辑 `.env` 文件，填写：
```
DOUYIN_SEC_UIDS=博主1的sec_uid,博主2的sec_uid
DOUYIN_COOKIES=你的完整Cookie
```

**获取方法：**
- sec_uid: 从博主主页URL中提取（MS4wLjABAAAA开头）
- Cookie: 浏览器F12 → Network → 复制完整Cookie

### 3. 运行采集
```bash
python main_sqlite.py
```

## 数据存储
- SQLite数据库：`douyin_data.db`
- Excel报表：`../../data/output/douyin_report_*.xlsx`

## 注意事项
- Cookie有效期约24小时，失效后需重新获取
- 测试模式：0.5秒延时，3分钟内完成
- 生产模式：修改 `test_mode=False` 启用2秒延时
