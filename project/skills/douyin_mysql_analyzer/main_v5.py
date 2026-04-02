"""抖音数据采集系统 v5.0 - 每日快照架构"""
import os
import sys
import time
from datetime import datetime

from fetcher import DouyinFetcher
from db_v5 import SQLiteHandlerV5
from update_strategy import UpdateStrategy
from exporter import ExcelExporter
from config_loader import load_config

class ManagerAgent:
    def __init__(self):
        self.start_time = time.time()

    def log(self, msg):
        elapsed = int(time.time() - self.start_time)
        print(f"[{elapsed}s] Manager: {msg}")

class WorkerAgent:
    def __init__(self, manager):
        self.manager = manager
        self.db = None

    def execute(self, sec_uids, cookies, db_path, output_dir):
        try:
            today = datetime.now().strftime('%Y%m%d')

            self.manager.log("初始化数据库...")
            self.db = SQLiteHandlerV5(db_path)
            self.db.connect()
            self.db.init_tables()

            authors_data = []
            total_new = 0
            total_update = 0
            total_skip = 0

            for idx, sec_uid in enumerate(sec_uids, 1):
                self.manager.log(f"[{idx}/{len(sec_uids)}] 采集博主主页...")
                fetcher = DouyinFetcher(sec_uid.strip(), cookies, 0.5, 2)

                author = fetcher.fetch_author_info()
                if not author:
                    continue

                posts = fetcher.fetch_all_posts()
                self.manager.log(f"获取 {len(posts)} 个作品")

                if posts:
                    author['likes'] = sum(p['likes'] for p in posts)
                    author['posts'] = len(posts)
                    author['last_post_time'] = max(p['publish_time'] for p in posts)

                self.db.upsert_author(author)
                self.db.upsert_author_snapshot(author['author_id'], today, author)
                authors_data.append(author)

                # 分类作品
                existing_ids = self.db.get_existing_post_ids()
                db_posts = self.db.get_all_posts_with_publish_time()
                last_snapshots = {p['Post_ID']: self.db.get_last_snapshot_date(p['Post_ID'])
                                 for p in db_posts}

                classified = UpdateStrategy.classify_posts(
                    posts, existing_ids, db_posts, last_snapshots, today
                )

                # 处理新增作品
                for post in classified['new']:
                    self.db.insert_post_static(post)
                    self.db.upsert_daily_snapshot(post['post_id'], today, post)
                    total_new += 1

                # 处理需更新作品
                for post in classified['update']:
                    self.db.upsert_daily_snapshot(post['post_id'], today, post)
                    total_update += 1

                # 处理无需更新作品（复制前日数据）
                for post_id in classified['skip']:
                    last_date = last_snapshots.get(post_id)
                    if last_date and last_date != today:
                        self.db.copy_snapshot_to_today(post_id, last_date, today)
                        total_skip += 1

                self.manager.log(f"[OK] {author['name']}: New:{len(classified['new'])} Update:{len(classified['update'])} Skip:{len(classified['skip'])}")

            self.manager.log("导出Excel报表...")
            os.makedirs(output_dir, exist_ok=True)
            exporter = ExcelExporter(output_dir)
            report_file = exporter.export_v5_report(self.db.get_authors_summary(), today)

            return True, report_file, len(authors_data), total_new, total_update, total_skip

        except Exception as e:
            self.manager.log(f"[ERROR] Execution failed: {e}")
            return False, str(e), 0, 0, 0, 0
        finally:
            if self.db: self.db.close()

# 路径规范
ROOT_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), '../../..'))
DB_PATH = os.path.join(ROOT_DIR, 'data', 'db', 'douyin_data.db')
OUTPUT_DIR = os.path.join(ROOT_DIR, 'data', 'report')

print("=" * 60)
print("抖音数据采集系统 v5.0 - 每日快照架构")
print("=" * 60)

try:
    cookies, sec_uids = load_config()
    print(f"[OK] Config loaded: {len(sec_uids)} authors")
except Exception as e:
    print(f"[ERROR] Config load failed: {e}")
    sys.exit(1)

manager = ManagerAgent()
worker = WorkerAgent(manager)
success, result, authors, new, update, skip = worker.execute(sec_uids, cookies, DB_PATH, OUTPUT_DIR)

print("=" * 60)
if success:
    print(f"[SUCCESS] {authors} authors | New:{new} Update:{update} Skip:{skip}")
    print(f"[REPORT] {result}")
else:
    print(f"[FAILED] {result}")
    sys.exit(1)
print("=" * 60)
