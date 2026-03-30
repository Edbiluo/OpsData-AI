# OpsData-AI 项目结构

## 目录说明

```
OpsData-AI/
├── data/                    # 数据文件
│   ├── *.csv               # 导出的CSV数据
│   ├── logs/               # 日志文件
│   ├── output/             # 输出文件
│   └── temp/               # 临时文件
│
├── docs/                    # 文档
│   ├── README.md           # 项目说明
│   ├── DOUYIN_GUIDE.md     # 抖音数据获取指南
│   └── DOUYIN_SIMPLE_GUIDE.md  # 简化版指南
│
├── scripts/                 # 脚本文件
│   ├── test_*.py           # 测试脚本
│   ├── fetch_*.py          # 数据获取脚本
│   └── run_*.py            # 运行脚本
│
├── project/                 # 核心项目代码
│   ├── skills/             # 技能模块
│   │   ├── douyin_simple_fetcher.py  # 抖音数据获取
│   │   ├── data_exporter.py          # 数据导出
│   │   ├── api_client.py             # API客户端
│   │   └── skill_registry.py         # 技能注册表
│   └── main.py             # 主程序
│
├── tests/                   # 测试文件
│
├── douyin_api_tool/        # 第三方工具
│
└── requirements.txt        # 依赖列表
```

## 使用说明

### 数据获取
```bash
python scripts/run_douyin_fetch.py
```

### 数据导出
数据自动保存到 `data/` 目录

### 文档查看
所有文档位于 `docs/` 目录
