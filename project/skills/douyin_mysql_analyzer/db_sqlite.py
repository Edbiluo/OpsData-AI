"""SQLite数据库模块 v4.1"""
import sqlite3
from datetime import datetime
from typing import Dict, List, Optional
import os

class SQLiteHandler:
    def __init__(self, db_path: str = 'douyin_data.db'):
        self.db_path = db_path
        self.conn = None
        self.cursor = None

    def connect(self):
        self.conn = sqlite3.connect(self.db_path)
        self.conn.row_factory = sqlite3.Row
        self.cursor = self.conn.cursor()

    def close(self):
        if self.cursor: self.cursor.close()
        if self.conn: self.conn.close()

    def init_tables(self):
        """初始化表结构"""
        self.cursor.executescript("""
        CREATE TABLE IF NOT EXISTS Authors_Table (
            Author_ID TEXT PRIMARY KEY,
            Author_Name TEXT NOT NULL,
            Fans_Count INTEGER DEFAULT 0,
            Total_Likes INTEGER DEFAULT 0,
            Total_Posts INTEGER DEFAULT 0,
            Last_Post_Time INTEGER DEFAULT 0,
            Create_Time DATETIME DEFAULT CURRENT_TIMESTAMP,
            Update_Time DATETIME DEFAULT CURRENT_TIMESTAMP
        );

        CREATE TABLE IF NOT EXISTS Dim_Posts (
            Post_ID TEXT PRIMARY KEY,
            Author_ID TEXT NOT NULL,
            Publish_Time INTEGER NOT NULL,
            Duration INTEGER DEFAULT 0,
            Post_Type TEXT DEFAULT 'Video',
            Title TEXT,
            URL TEXT,
            Create_Time DATETIME DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (Author_ID) REFERENCES Authors_Table(Author_ID)
        );

        CREATE TABLE IF NOT EXISTS Fact_Post_Snapshots (
            Snapshot_ID INTEGER PRIMARY KEY AUTOINCREMENT,
            Post_ID TEXT NOT NULL,
            Capture_Time DATETIME DEFAULT CURRENT_TIMESTAMP,
            Likes INTEGER DEFAULT 0,
            Comments INTEGER DEFAULT 0,
            Shares INTEGER DEFAULT 0,
            Collects INTEGER DEFAULT 0,
            Views INTEGER DEFAULT 0,
            FOREIGN KEY (Post_ID) REFERENCES Dim_Posts(Post_ID)
        );

        CREATE TABLE IF NOT EXISTS Fact_Post_Compare (
            Compare_ID INTEGER PRIMARY KEY AUTOINCREMENT,
            Post_ID TEXT NOT NULL,
            Last_Snapshot_Time DATETIME,
            Current_Snapshot_Time DATETIME NOT NULL,
            Likes_Diff INTEGER DEFAULT 0,
            Comments_Diff INTEGER DEFAULT 0,
            Shares_Diff INTEGER DEFAULT 0,
            Collects_Diff INTEGER DEFAULT 0,
            Views_Diff INTEGER DEFAULT 0,
            Growth_Rate REAL DEFAULT 0.0,
            Create_Time DATETIME DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (Post_ID) REFERENCES Dim_Posts(Post_ID)
        );

        CREATE INDEX IF NOT EXISTS idx_author_update ON Authors_Table(Update_Time);
        CREATE INDEX IF NOT EXISTS idx_post_author ON Dim_Posts(Author_ID);
        CREATE INDEX IF NOT EXISTS idx_snapshot_post ON Fact_Post_Snapshots(Post_ID, Capture_Time);
        CREATE INDEX IF NOT EXISTS idx_compare_post ON Fact_Post_Compare(Post_ID, Current_Snapshot_Time);
        """)
        self.conn.commit()

    def get_all_authors(self) -> List[Dict]:
        self.cursor.execute("SELECT * FROM Authors_Table")
        return [dict(row) for row in self.cursor.fetchall()]

    def upsert_author(self, data: Dict):
        self.cursor.execute("""INSERT INTO Authors_Table (Author_ID, Author_Name, Fans_Count, Total_Likes, Total_Posts, Last_Post_Time)
                 VALUES (?, ?, ?, ?, ?, ?) ON CONFLICT(Author_ID) DO UPDATE SET
                 Author_Name=excluded.Author_Name, Fans_Count=excluded.Fans_Count, Total_Likes=excluded.Total_Likes,
                 Total_Posts=excluded.Total_Posts, Last_Post_Time=excluded.Last_Post_Time, Update_Time=CURRENT_TIMESTAMP""",
                 (data['author_id'], data['name'], data['fans'], data['likes'], data['posts'], data['last_post_time']))
        self.conn.commit()

    def insert_post_static(self, data: Dict):
        self.cursor.execute("""INSERT OR IGNORE INTO Dim_Posts (Post_ID, Author_ID, Publish_Time, Duration, Post_Type, Title, URL)
                 VALUES (?, ?, ?, ?, ?, ?, ?)""",
                 (data['post_id'], data['author_id'], data['publish_time'], data['duration'], data['post_type'], data['title'], data['url']))
        self.conn.commit()

    def insert_snapshot(self, data: Dict):
        self.cursor.execute("""INSERT INTO Fact_Post_Snapshots (Post_ID, Likes, Comments, Shares, Collects, Views)
                 VALUES (?, ?, ?, ?, ?, ?)""",
                 (data['post_id'], data['likes'], data['comments'], data['shares'], data['collects'], data['views']))
        self.conn.commit()

    def get_last_snapshot(self, post_id: str) -> Optional[Dict]:
        self.cursor.execute("SELECT * FROM Fact_Post_Snapshots WHERE Post_ID=? ORDER BY Capture_Time DESC LIMIT 1", (post_id,))
        row = self.cursor.fetchone()
        return dict(row) if row else None

    def insert_compare(self, data: Dict):
        self.cursor.execute("""INSERT INTO Fact_Post_Compare (Post_ID, Last_Snapshot_Time, Current_Snapshot_Time, Likes_Diff, Comments_Diff, Shares_Diff, Collects_Diff, Views_Diff, Growth_Rate)
                 VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)""",
                 (data['post_id'], data['last_time'], data['current_time'], data['likes_diff'], data['comments_diff'], data['shares_diff'], data['collects_diff'], data['views_diff'], data['growth_rate']))
        self.conn.commit()

    def get_posts_by_author(self, author_id: str) -> List[Dict]:
        self.cursor.execute("SELECT * FROM Dim_Posts WHERE Author_ID=?", (author_id,))
        return [dict(row) for row in self.cursor.fetchall()]

    def get_all_compare_data(self) -> List[Dict]:
        self.cursor.execute("SELECT * FROM Fact_Post_Compare ORDER BY Create_Time DESC LIMIT 1000")
        return [dict(row) for row in self.cursor.fetchall()]

