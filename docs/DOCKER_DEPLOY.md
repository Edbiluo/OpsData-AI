# Docker 部署指南

## 快速开始

### 1. 配置Cookie

编辑 `scripts/run_douyin_fetch.py`，在第9行填入你的Cookie

### 2. 构建并启动

```bash
docker-compose up --build
```

### 3. 查看数据

导出的CSV文件会自动保存到 `data/` 目录

## 命令说明

```bash
# 构建镜像
docker-compose build

# 启动容器
docker-compose up

# 后台运行
docker-compose up -d

# 停止容器
docker-compose down

# 查看日志
docker-compose logs -f
```

## 目录挂载

- `./data` → `/app/data` (数据导出目录)
- `./scripts` → `/app/scripts` (脚本目录)

## 特性

- ✓ 纯Python环境
- ✓ 仅依赖requests
- ✓ 数据自动保存到宿主机
- ✓ 无需Rust编译环境
