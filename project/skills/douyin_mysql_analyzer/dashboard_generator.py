"""数据看板生成器 v1.0"""
import sqlite3
from datetime import datetime, timedelta

class DashboardGenerator:
    def __init__(self, db_path):
        self.db_path = db_path
        self.conn = sqlite3.connect(db_path)
        self.conn.row_factory = sqlite3.Row
        self.cursor = self.conn.cursor()

    def get_authors_summary(self):
        """获取博主汇总数据"""
        self.cursor.execute("SELECT * FROM Authors_Table")
        return [dict(row) for row in self.cursor.fetchall()]

    def get_snapshot_dates(self):
        """获取所有快照日期"""
        self.cursor.execute("SELECT DISTINCT Capture_Date FROM Fact_Post_Daily_Snapshots ORDER BY Capture_Date DESC")
        return [row[0] for row in self.cursor.fetchall()]

    def get_daily_stats(self, capture_date):
        """获取指定日期的统计数据"""
        self.cursor.execute("""
            SELECT
                COUNT(*) as total_posts,
                SUM(Likes) as total_likes,
                SUM(Comments) as total_comments,
                SUM(Shares) as total_shares,
                SUM(Views) as total_views
            FROM Fact_Post_Daily_Snapshots
            WHERE Capture_Date = ?
        """, (capture_date,))
        return dict(self.cursor.fetchone())

    def get_growth_rate(self, today, yesterday):
        """计算增长率"""
        today_stats = self.get_daily_stats(today)
        yesterday_stats = self.get_daily_stats(yesterday)

        growth = {}
        for key in ['total_likes', 'total_comments', 'total_shares', 'total_views']:
            if yesterday_stats[key] and yesterday_stats[key] > 0:
                rate = ((today_stats[key] - yesterday_stats[key]) / yesterday_stats[key]) * 100
                growth[key] = round(rate, 2)
            else:
                growth[key] = 0
        return growth

    def get_new_posts_today(self, today):
        """获取今日新增作品"""
        self.cursor.execute("""
            SELECT
                p.Post_ID,
                p.Title,
                p.Author_ID,
                a.Author_Name,
                p.Post_Type,
                p.Duration,
                s.Likes,
                s.Comments,
                s.Views
            FROM Dim_Posts p
            JOIN Authors_Table a ON p.Author_ID = a.Author_ID
            JOIN Fact_Post_Daily_Snapshots s ON p.Post_ID = s.Post_ID
            WHERE DATE(p.Create_Time) = DATE(?) AND s.Capture_Date = ?
        """, (today, today))
        return [dict(row) for row in self.cursor.fetchall()]

    def get_post_growth_rate(self, today, yesterday):
        """计算作品增长率"""
        self.cursor.execute("""
            SELECT
                t.Post_ID,
                p.Title,
                p.Post_Type,
                a.Author_Name,
                t.Likes as today_likes,
                y.Likes as yesterday_likes,
                t.Comments as today_comments,
                y.Comments as yesterday_comments,
                t.Views as today_views,
                y.Views as yesterday_views,
                CAST((t.Likes - y.Likes) AS FLOAT) / NULLIF(y.Likes, 0) * 100 as likes_growth,
                CAST((t.Comments - y.Comments) AS FLOAT) / NULLIF(y.Comments, 0) * 100 as comments_growth
            FROM Fact_Post_Daily_Snapshots t
            JOIN Fact_Post_Daily_Snapshots y ON t.Post_ID = y.Post_ID
            JOIN Dim_Posts p ON t.Post_ID = p.Post_ID
            JOIN Authors_Table a ON p.Author_ID = a.Author_ID
            WHERE t.Capture_Date = ? AND y.Capture_Date = ?
            AND (t.Likes > y.Likes OR t.Comments > y.Comments)
            ORDER BY likes_growth DESC
            LIMIT 10
        """, (today, yesterday))
        return [dict(row) for row in self.cursor.fetchall()]

    def get_author_growth_rate(self, today, yesterday):
        """计算作者粉丝增长率"""
        self.cursor.execute("""
            SELECT
                a.Author_Name,
                t.Fans_Count as today_fans,
                y.Fans_Count as yesterday_fans,
                t.Total_Posts,
                CAST((t.Fans_Count - y.Fans_Count) AS FLOAT) / NULLIF(y.Fans_Count, 0) * 100 as fans_growth
            FROM Fact_Author_Daily_Snapshots t
            JOIN Fact_Author_Daily_Snapshots y ON t.Author_ID = y.Author_ID
            JOIN Authors_Table a ON t.Author_ID = a.Author_ID
            WHERE t.Capture_Date = ? AND y.Capture_Date = ?
            ORDER BY fans_growth DESC
        """, (today, yesterday))
        return [dict(row) for row in self.cursor.fetchall()]

    def close(self):
        self.conn.close()
