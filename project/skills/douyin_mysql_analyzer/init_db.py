"""初始化数据库"""
import mysql.connector
import os

env_path = os.path.join(os.path.dirname(__file__), '.env')
if os.path.exists(env_path):
    with open(env_path, 'r', encoding='utf-8') as f:
        for line in f:
            line = line.strip()
            if line and not line.startswith('#') and '=' in line:
                key, value = line.split('=', 1)
                os.environ[key.strip()] = value.strip()

config = {
    'host': os.getenv('MYSQL_HOST', 'localhost'),
    'port': int(os.getenv('MYSQL_PORT', 3306)),
    'user': os.getenv('MYSQL_USER', 'root'),
    'password': os.getenv('MYSQL_PASSWORD', '')
}

print("Connecting to MySQL...")
conn = mysql.connector.connect(**config)
cursor = conn.cursor()

print("Creating database...")
cursor.execute("CREATE DATABASE IF NOT EXISTS douyin_data CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci")
cursor.execute("USE douyin_data")

print("Creating tables...")
with open('database_schema.sql', 'r', encoding='utf-8') as f:
    for cmd in f.read().split(';'):
        if cmd.strip():
            cursor.execute(cmd)

conn.commit()
cursor.close()
conn.close()
print("Database initialized successfully!")
