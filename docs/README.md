# 自进化数据采集系统
基于claude code获取抖音、小红书等平台的运营数据

## 项目特点
- 技能自生长：每次新需求自动优化或新增技能
- 技能自动匹配：Manager自动检索最合适的技能
- 零人工维护：只需对话，系统自动完善

## 目录结构
```
./
├── worker_cli/          # 执行环境
├── project/
│   ├── agents/          # Agent提示词
│   ├── skills/          # 自进化技能库
│   └── spiders/         # 任务脚本
└── data/                # 数据输出
```

## 安装依赖
```bash
cd worker_cli
pip install -r requirements.txt
```

## 使用方式
直接提需求给Manager，系统会自动：
1. 匹配最合适的技能
2. 执行任务
3. 优化或创建新技能
4. 越用越强

## 当前技能库
- excel_export: 导出Excel
- api_request: 合规API请求
- data_clean: 数据清洗格式化
