"""数据库操作模块 - v4.0时序快照架构"""
import mysql.connector
from datetime import datetime
from typing import Dict, List, Optional

class MySQLHandler:
    def __init__(self, host: str, port: int, user: str, password: str, database: str):
        self.config = {'host': host, 'port': port, 'user': user, 'password': password, 'database': database, 'charset': 'utf8mb4'}
        self.conn = None
        self.cursor = None

    def connect(self):
        self.conn = mysql.connector.connect(**self.config)
        self.cursor = self.conn.cursor(dictionary=True)

    def close(self):
        if self.cursor: self.cursor.close()
        if self.conn: self.conn.close()

    def init_tables(self, sql_file: str):
        """初始化表结构"""
        with open(sql_file, 'r', encoding='utf-8') as f:
            for cmd in f.read().split(';'):
                if cmd.strip():
                    self.cursor.execute(cmd)
        self.conn.commit()

    def get_all_authors(self) -> List[Dict]:
        self.cursor.execute("SELECT * FROM Authors_Table")
        return self.cursor.fetchall()

    def upsert_author(self, data: Dict):
        sql = """INSERT INTO Authors_Table (Author_ID, Author_Name, Fans_Count, Total_Likes, Total_Posts, Last_Post_Time)
                 VALUES (%s, %s, %s, %s, %s, %s) ON DUPLICATE KEY UPDATE
                 Author_Name=VALUES(Author_Name), Fans_Count=VALUES(Fans_Count), Total_Likes=VALUES(Total_Likes),
                 Total_Posts=VALUES(Total_Posts), Last_Post_Time=VALUES(Last_Post_Time)"""
        self.cursor.execute(sql, (data['author_id'], data['name'], data['fans'], data['likes'], data['posts'], data['last_post_time']))
        self.conn.commit()

    def insert_post_static(self, data: Dict):
        sql = """INSERT IGNORE INTO Dim_Posts (Post_ID, Author_ID, Publish_Time, Duration, Post_Type, Title, URL)
                 VALUES (%s, %s, %s, %s, %s, %s, %s)"""
        self.cursor.execute(sql, (data['post_id'], data['author_id'], data['publish_time'], data['duration'], data['post_type'], data['title'], data['url']))
        self.conn.commit()

    def insert_snapshot(self, data: Dict):
        sql = """INSERT INTO Fact_Post_Snapshots (Post_ID, Likes, Comments, Shares, Collects, Views)
                 VALUES (%s, %s, %s, %s, %s, %s)"""
        self.cursor.execute(sql, (data['post_id'], data['likes'], data['comments'], data['shares'], data['collects'], data['views']))
        self.conn.commit()

    def get_last_snapshot(self, post_id: str) -> Optional[Dict]:
        self.cursor.execute("SELECT * FROM Fact_Post_Snapshots WHERE Post_ID=%s ORDER BY Capture_Time DESC LIMIT 1", (post_id,))
        return self.cursor.fetchone()

    def insert_compare(self, data: Dict):
        sql = """INSERT INTO Fact_Post_Compare (Post_ID, Last_Snapshot_Time, Current_Snapshot_Time, Likes_Diff, Comments_Diff, Shares_Diff, Collects_Diff, Views_Diff, Growth_Rate)
                 VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)"""
        self.cursor.execute(sql, (data['post_id'], data['last_time'], data['current_time'], data['likes_diff'], data['comments_diff'], data['shares_diff'], data['collects_diff'], data['views_diff'], data['growth_rate']))
        self.conn.commit()

    def get_posts_by_author(self, author_id: str) -> List[Dict]:
        self.cursor.execute("SELECT * FROM Dim_Posts WHERE Author_ID=%s", (author_id,))
        return self.cursor.fetchall()
