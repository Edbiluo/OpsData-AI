FROM python:3.11-slim

WORKDIR /app

# 仅安装requests
RUN pip install --no-cache-dir requests pandas

# 复制项目文件
COPY project/ /app/project/
COPY scripts/ /app/scripts/

# 设置环境变量
ENV PYTHONUNBUFFERED=1

# 启动命令
CMD ["python", "scripts/run_douyin_fetch.py"]
