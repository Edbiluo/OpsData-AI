"""SQLite数据库模块 v5.0 - 每日快照架构"""
import sqlite3
from datetime import datetime
from typing import Dict, List, Optional
import os

class SQLiteHandlerV5:
    def __init__(self, db_path: str):
        self.db_path = db_path
        os.makedirs(os.path.dirname(db_path), exist_ok=True)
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
        """初始化三级表结构"""
        self.cursor.executescript("""
        CREATE TABLE IF NOT EXISTS Authors_Table (
            Author_ID TEXT PRIMARY KEY,
            Author_Name TEXT NOT NULL,
            Fans_Count INTEGER DEFAULT 0,
            Total_Likes INTEGER DEFAULT 0,
            Total_Posts INTEGER DEFAULT 0,
            Last_Post_Time INTEGER DEFAULT 0,
            Update_Time DATETIME DEFAULT (datetime('now', 'localtime'))
        );

        CREATE TABLE IF NOT EXISTS Dim_Posts (
            Post_ID TEXT PRIMARY KEY,
            Author_ID TEXT NOT NULL,
            Publish_Time INTEGER NOT NULL,
            Duration INTEGER DEFAULT 0,
            Post_Type TEXT DEFAULT 'Video',
            Title TEXT,
            URL TEXT,
            Create_Time DATETIME DEFAULT (datetime('now', 'localtime')),
            FOREIGN KEY (Author_ID) REFERENCES Authors_Table(Author_ID)
        );

        CREATE TABLE IF NOT EXISTS Fact_Post_Daily_Snapshots (
            Snapshot_ID INTEGER PRIMARY KEY AUTOINCREMENT,
            Post_ID TEXT NOT NULL,
            Capture_Date TEXT NOT NULL,
            Likes INTEGER DEFAULT 0,
            Comments INTEGER DEFAULT 0,
            Shares INTEGER DEFAULT 0,
            Collects INTEGER DEFAULT 0,
            Views INTEGER DEFAULT 0,
            Update_Time DATETIME DEFAULT (datetime('now', 'localtime')),
            UNIQUE(Post_ID, Capture_Date),
            FOREIGN KEY (Post_ID) REFERENCES Dim_Posts(Post_ID)
        );

        CREATE TABLE IF NOT EXISTS Fact_Author_Daily_Snapshots (
            Snapshot_ID INTEGER PRIMARY KEY AUTOINCREMENT,
            Author_ID TEXT NOT NULL,
            Capture_Date TEXT NOT NULL,
            Fans_Count INTEGER DEFAULT 0,
            Total_Likes INTEGER DEFAULT 0,
            Total_Posts INTEGER DEFAULT 0,
            Update_Time DATETIME DEFAULT (datetime('now', 'localtime')),
            UNIQUE(Author_ID, Capture_Date),
            FOREIGN KEY (Author_ID) REFERENCES Authors_Table(Author_ID)
        );

        CREATE INDEX IF NOT EXISTS idx_author_update ON Authors_Table(Update_Time);
        CREATE INDEX IF NOT EXISTS idx_post_author ON Dim_Posts(Author_ID);
        CREATE INDEX IF NOT EXISTS idx_snapshot_post ON Fact_Post_Daily_Snapshots(Post_ID, Capture_Date);
        CREATE INDEX IF NOT EXISTS idx_snapshot_author ON Fact_Author_Daily_Snapshots(Author_ID, Capture_Date);
        """)
        self.conn.commit()

    def upsert_author(self, data: Dict):
        """更新博主信息（保留当日最后一次）"""
        self.cursor.execute("""
            INSERT INTO Authors_Table (Author_ID, Author_Name, Fans_Count, Total_Likes, Total_Posts, Last_Post_Time)
            VALUES (?, ?, ?, ?, ?, ?)
            ON CONFLICT(Author_ID) DO UPDATE SET
                Author_Name=excluded.Author_Name,
                Fans_Count=excluded.Fans_Count,
                Total_Likes=excluded.Total_Likes,
                Total_Posts=excluded.Total_Posts,
                Last_Post_Time=excluded.Last_Post_Time,
                Update_Time=CURRENT_TIMESTAMP
        """, (data['author_id'], data['name'], data.get('fans', 0),
              data['likes'], data['posts'], data['last_post_time']))
        self.conn.commit()

    def insert_post_static(self, data: Dict):
        """插入作品基础信息（仅首次）"""
        self.cursor.execute("""
            INSERT OR IGNORE INTO Dim_Posts (Post_ID, Author_ID, Publish_Time, Duration, Post_Type, Title, URL)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (data['post_id'], data['author_id'], data['publish_time'],
              data['duration'], data['post_type'], data['title'], data['url']))
        self.conn.commit()

    def upsert_daily_snapshot(self, post_id: str, capture_date: str, data: Dict):
        """插入/覆盖当日快照"""
        self.cursor.execute("""
            INSERT INTO Fact_Post_Daily_Snapshots (Post_ID, Capture_Date, Likes, Comments, Shares, Collects, Views)
            VALUES (?, ?, ?, ?, ?, ?, ?)
            ON CONFLICT(Post_ID, Capture_Date) DO UPDATE SET
                Likes=excluded.Likes,
                Comments=excluded.Comments,
                Shares=excluded.Shares,
                Collects=excluded.Collects,
                Views=excluded.Views,
                Update_Time=CURRENT_TIMESTAMP
        """, (post_id, capture_date, data['likes'], data['comments'],
              data['shares'], data['collects'], data['views']))
        self.conn.commit()

    def upsert_author_snapshot(self, author_id: str, capture_date: str, data: Dict):
        """插入/覆盖作者当日快照"""
        self.cursor.execute("""
            INSERT INTO Fact_Author_Daily_Snapshots (Author_ID, Capture_Date, Fans_Count, Total_Likes, Total_Posts)
            VALUES (?, ?, ?, ?, ?)
            ON CONFLICT(Author_ID, Capture_Date) DO UPDATE SET
                Fans_Count=excluded.Fans_Count,
                Total_Likes=excluded.Total_Likes,
                Total_Posts=excluded.Total_Posts,
                Update_Time=CURRENT_TIMESTAMP
        """, (author_id, capture_date, data.get('fans', 0), data['likes'], data['posts']))
        self.conn.commit()

    def get_existing_post_ids(self) -> set:
        """获取已存在的作品ID"""
        self.cursor.execute("SELECT Post_ID FROM Dim_Posts")
        return {row['Post_ID'] for row in self.cursor.fetchall()}

    def get_last_snapshot_date(self, post_id: str) -> Optional[str]:
        """获取作品最后快照日期"""
        self.cursor.execute("""
            SELECT Capture_Date FROM Fact_Post_Daily_Snapshots
            WHERE Post_ID=? ORDER BY Capture_Date DESC LIMIT 1
        """, (post_id,))
        row = self.cursor.fetchone()
        return row['Capture_Date'] if row else None

    def get_snapshot_by_date(self, post_id: str, capture_date: str) -> Optional[Dict]:
        """获取指定日期快照"""
        self.cursor.execute("""
            SELECT * FROM Fact_Post_Daily_Snapshots
            WHERE Post_ID=? AND Capture_Date=?
        """, (post_id, capture_date))
        row = self.cursor.fetchone()
        return dict(row) if row else None

    def copy_snapshot_to_today(self, post_id: str, from_date: str, to_date: str):
        """复制前一天快照到今天"""
        self.cursor.execute("""
            INSERT INTO Fact_Post_Daily_Snapshots (Post_ID, Capture_Date, Likes, Comments, Shares, Collects, Views)
            SELECT Post_ID, ?, Likes, Comments, Shares, Collects, Views
            FROM Fact_Post_Daily_Snapshots
            WHERE Post_ID=? AND Capture_Date=?
            ON CONFLICT(Post_ID, Capture_Date) DO UPDATE SET
                Likes=excluded.Likes,
                Comments=excluded.Comments,
                Shares=excluded.Shares,
                Collects=excluded.Collects,
                Views=excluded.Views,
                Update_Time=CURRENT_TIMESTAMP
        """, (to_date, post_id, from_date))
        self.conn.commit()

    def get_all_posts_with_publish_time(self) -> List[Dict]:
        """获取所有作品及发布时间"""
        self.cursor.execute("SELECT Post_ID, Publish_Time FROM Dim_Posts")
        return [dict(row) for row in self.cursor.fetchall()]

    def get_authors_summary(self) -> List[Dict]:
        """获取博主汇总数据"""
        self.cursor.execute("SELECT * FROM Authors_Table")
        return [dict(row) for row in self.cursor.fetchall()]
