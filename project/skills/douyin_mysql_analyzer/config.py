"""配置模块"""
import os

# 手动加载.env
env_path = os.path.join(os.path.dirname(__file__), '.env')
if os.path.exists(env_path):
    with open(env_path, 'r', encoding='utf-8') as f:
        for line in f:
            line = line.strip()
            if line and not line.startswith('#') and '=' in line:
                key, value = line.split('=', 1)
                os.environ[key.strip()] = value.strip()

DB_CONFIG = {
    'host': os.getenv('MYSQL_HOST', 'localhost'),
    'port': int(os.getenv('MYSQL_PORT', 3306)),
    'user': os.getenv('MYSQL_USER', 'root'),
    'password': os.getenv('MYSQL_PASSWORD', ''),
    'database': os.getenv('MYSQL_DATABASE', 'douyin_data')
}

DOUYIN_COOKIES = os.getenv('DOUYIN_COOKIES', '')

ANTI_CRAWL = {'base_delay': 0.5, 'batch_size': 5, 'max_retry': 2, 'timeout': 10}

UPDATE_RULES = {30: 1, 60: 2, 90: 7, 999999: 30}

OUTPUT_DIR = '../../data/output'
LOG_DIR = '../../data/logs'
