"""
新闻聚合系统 - 数据库模块
SQLite存储：sources / articles / fetch_logs
"""
import sqlite3
import os
import json
from datetime import datetime

DB_DIR = os.path.join(os.path.dirname(__file__), "data", "db")
DB_PATH = os.path.join(DB_DIR, "news.db")


def get_conn():
    os.makedirs(DB_DIR, exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA journal_mode=WAL")
    conn.execute("PRAGMA foreign_keys=ON")
    return conn


def init_db():
    conn = get_conn()
    conn.executescript("""
    CREATE TABLE IF NOT EXISTS sources (
        id              INTEGER PRIMARY KEY AUTOINCREMENT,
        name            TEXT NOT NULL,
        url             TEXT NOT NULL,
        rss_url         TEXT,
        category_group  TEXT NOT NULL,
        enabled         INTEGER DEFAULT 1,
        created_at      TEXT DEFAULT (datetime('now','localtime'))
    );

    CREATE TABLE IF NOT EXISTS articles (
        id              INTEGER PRIMARY KEY AUTOINCREMENT,
        source_id       INTEGER NOT NULL,
        title           TEXT NOT NULL,
        url             TEXT NOT NULL,
        content_hash    TEXT NOT NULL,
        content         TEXT,
        summary         TEXT,
        author          TEXT,
        image_url       TEXT,
        local_image     TEXT,
        likes           INTEGER DEFAULT 0,
        publish_time    TEXT,
        source_category TEXT,
        ai_category     TEXT,
        ai_reviewed     INTEGER DEFAULT 0,
        created_at      TEXT DEFAULT (datetime('now','localtime')),
        FOREIGN KEY (source_id) REFERENCES sources(id)
    );

    CREATE UNIQUE INDEX IF NOT EXISTS idx_articles_hash ON articles(content_hash);

    CREATE TABLE IF NOT EXISTS fetch_logs (
        id              INTEGER PRIMARY KEY AUTOINCREMENT,
        source_id       INTEGER,
        source_name     TEXT,
        started_at      TEXT,
        finished_at     TEXT,
        status          TEXT DEFAULT 'running',
        article_count   INTEGER DEFAULT 0,
        error_msg       TEXT,
        FOREIGN KEY (source_id) REFERENCES sources(id)
    );

    CREATE INDEX IF NOT EXISTS idx_articles_source ON articles(source_id);
    CREATE INDEX IF NOT EXISTS idx_articles_publish ON articles(publish_time);
    CREATE INDEX IF NOT EXISTS idx_articles_category ON articles(ai_category);
    """)

    # v2.1 迁移：新增多维标签字段（ALTER TABLE 安全迁移，已存在则跳过）
    migrations = [
        "ALTER TABLE articles ADD COLUMN ai_tags TEXT",
        "ALTER TABLE articles ADD COLUMN ai_summary TEXT",
        "ALTER TABLE articles ADD COLUMN has_full_text INTEGER DEFAULT 0",
    ]
    for sql in migrations:
        try:
            conn.execute(sql)
        except sqlite3.OperationalError:
            pass  # 列已存在，跳过

    conn.commit()
    conn.close()


def insert_source(name, url, rss_url, category_group):
    conn = get_conn()
    # 按name去重，已存在则更新rss_url
    existing = conn.execute("SELECT id FROM sources WHERE name=?", (name,)).fetchone()
    if existing:
        conn.execute(
            "UPDATE sources SET url=?, rss_url=?, category_group=? WHERE name=?",
            (url, rss_url, category_group, name)
        )
    else:
        conn.execute(
            "INSERT INTO sources (name, url, rss_url, category_group) VALUES (?,?,?,?)",
            (name, url, rss_url, category_group)
        )
    conn.commit()
    conn.close()


def get_all_sources(enabled_only=True):
    conn = get_conn()
    sql = "SELECT * FROM sources"
    if enabled_only:
        sql += " WHERE enabled=1"
    rows = conn.execute(sql).fetchall()
    conn.close()
    return [dict(r) for r in rows]


def insert_article(data: dict) -> bool:
    """插入文章，通过 content_hash 去重。返回 True=新增, False=重复跳过"""
    conn = get_conn()
    try:
        # 先查hash是否已存在（比 INSERT OR IGNORE 更明确）
        existing = conn.execute(
            "SELECT id FROM articles WHERE content_hash=?", (data["content_hash"],)
        ).fetchone()
        if existing:
            return False

        conn.execute("""
            INSERT INTO articles
            (source_id, title, url, content_hash, content, summary, author, image_url, local_image,
             likes, publish_time, source_category, ai_category, ai_reviewed,
             ai_tags, ai_summary, has_full_text)
            VALUES (:source_id, :title, :url, :content_hash, :content, :summary, :author, :image_url,
                    :local_image, :likes, :publish_time, :source_category, :ai_category, :ai_reviewed,
                    :ai_tags, :ai_summary, :has_full_text)
        """, data)
        conn.commit()
        return True
    except sqlite3.IntegrityError:
        # hash冲突（并发场景兜底）
        return False
    finally:
        conn.close()


def get_articles(page=1, per_page=20, source_id=None, category=None, keyword=None):
    conn = get_conn()
    conditions = []
    params = []

    if source_id:
        conditions.append("a.source_id = ?")
        params.append(source_id)
    if category:
        conditions.append("(a.ai_category = ? OR a.source_category = ?)")
        params.extend([category, category])
    if keyword:
        conditions.append("(a.title LIKE ? OR a.content LIKE ?)")
        params.extend([f"%{keyword}%", f"%{keyword}%"])

    where = " AND ".join(conditions)
    if where:
        where = "WHERE " + where

    count_sql = f"SELECT COUNT(*) FROM articles a {where}"
    total = conn.execute(count_sql, params).fetchone()[0]

    sql = f"""
        SELECT a.*, s.name as source_name, s.category_group
        FROM articles a
        LEFT JOIN sources s ON a.source_id = s.id
        {where}
        ORDER BY a.publish_time DESC
        LIMIT ? OFFSET ?
    """
    params.extend([per_page, (page - 1) * per_page])
    rows = conn.execute(sql, params).fetchall()
    conn.close()
    return {"total": total, "page": page, "per_page": per_page, "items": [dict(r) for r in rows]}


def get_article_by_id(article_id):
    conn = get_conn()
    row = conn.execute("""
        SELECT a.*, s.name as source_name, s.category_group
        FROM articles a
        LEFT JOIN sources s ON a.source_id = s.id
        WHERE a.id = ?
    """, (article_id,)).fetchone()
    conn.close()
    return dict(row) if row else None


def update_article_category(article_id, ai_category):
    conn = get_conn()
    conn.execute(
        "UPDATE articles SET ai_category=?, ai_reviewed=1 WHERE id=?",
        (ai_category, article_id)
    )
    conn.commit()
    conn.close()


def update_article_review(article_id, ai_category, ai_tags_json=None, ai_summary=None):
    """更新文章的AI审核结果（分类+多维标签+摘要）"""
    conn = get_conn()
    conn.execute(
        "UPDATE articles SET ai_category=?, ai_tags=?, ai_summary=?, ai_reviewed=1 WHERE id=?",
        (ai_category, ai_tags_json, ai_summary, article_id)
    )
    conn.commit()
    conn.close()


def get_articles_by_tag(tag, page=1, per_page=20):
    """按标签查询文章（模糊匹配JSON数组中的标签）"""
    conn = get_conn()
    like_pattern = f'%"{tag}"%'
    count_sql = "SELECT COUNT(*) FROM articles WHERE ai_tags LIKE ?"
    total = conn.execute(count_sql, (like_pattern,)).fetchone()[0]

    sql = """
        SELECT a.*, s.name as source_name, s.category_group
        FROM articles a
        LEFT JOIN sources s ON a.source_id = s.id
        WHERE a.ai_tags LIKE ?
        ORDER BY a.publish_time DESC
        LIMIT ? OFFSET ?
    """
    rows = conn.execute(sql, (like_pattern, per_page, (page - 1) * per_page)).fetchall()
    conn.close()
    return {"total": total, "page": page, "per_page": per_page, "items": [dict(r) for r in rows]}


def get_all_tags():
    """返回所有已有标签及文章数"""
    conn = get_conn()
    rows = conn.execute("SELECT ai_tags FROM articles WHERE ai_tags IS NOT NULL AND ai_tags != ''").fetchall()
    conn.close()

    tag_count = {}
    for row in rows:
        try:
            tags = json.loads(row["ai_tags"])
            for t in tags:
                tag_count[t] = tag_count.get(t, 0) + 1
        except (json.JSONDecodeError, TypeError):
            pass
    # 按文章数降序
    sorted_tags = sorted(tag_count.items(), key=lambda x: x[1], reverse=True)
    return [{"tag": t, "count": c} for t, c in sorted_tags]


def insert_fetch_log(source_id, source_name):
    conn = get_conn()
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    cur = conn.execute(
        "INSERT INTO fetch_logs (source_id, source_name, started_at, status) VALUES (?,?,?,?)",
        (source_id, source_name, now, "running")
    )
    conn.commit()
    log_id = cur.lastrowid
    conn.close()
    return log_id


def update_fetch_log(log_id, status, article_count=0, error_msg=None):
    conn = get_conn()
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    conn.execute(
        "UPDATE fetch_logs SET finished_at=?, status=?, article_count=?, error_msg=? WHERE id=?",
        (now, status, article_count, error_msg, log_id)
    )
    conn.commit()
    conn.close()


def get_fetch_logs(limit=50):
    conn = get_conn()
    rows = conn.execute(
        "SELECT * FROM fetch_logs ORDER BY id DESC LIMIT ?", (limit,)
    ).fetchall()
    conn.close()
    return [dict(r) for r in rows]


def clear_all_data():
    """清空所有文章、图片、采集日志（保留源配置）"""
    import shutil
    conn = get_conn()
    conn.execute("DELETE FROM articles")
    conn.execute("DELETE FROM fetch_logs")
    conn.commit()
    conn.close()
    # 清空图片
    img_dir = os.path.join(os.path.dirname(__file__), "data", "images")
    if os.path.exists(img_dir):
        shutil.rmtree(img_dir)
        os.makedirs(img_dir)


if __name__ == "__main__":
    init_db()
    print(f"Database initialized at {DB_PATH}")
