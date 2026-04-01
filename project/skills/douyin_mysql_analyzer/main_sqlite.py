"""抖音数据采集系统 v4.1 - SQLite版"""
import os
import sys
import time
from datetime import datetime

# 手动加载.env
env_path = os.path.join(os.path.dirname(__file__), '.env')
if os.path.exists(env_path):
    with open(env_path, 'r', encoding='utf-8') as f:
        for line in f:
            line = line.strip()
            if line and not line.startswith('#') and '=' in line:
                key, value = line.split('=', 1)
                os.environ[key.strip()] = value.strip()

from fetcher import DouyinFetcher
from db_sqlite import SQLiteHandler
from comparator import DataComparator
from exporter import ExcelExporter

class ManagerAgent:
    def __init__(self):
        self.start_time = time.time()

    def log(self, msg):
        elapsed = int(time.time() - self.start_time)
        print(f"[{elapsed}s] {msg}")

class WorkerAgent:
    def __init__(self, manager):
        self.manager = manager
        self.db = None
        self.comparator = DataComparator()

    def execute(self, sec_uids, cookies, test_mode=True):
        try:
            self.manager.log("Initializing SQLite database...")
            self.db = SQLiteHandler('douyin_data.db')
            self.db.connect()
            self.db.init_tables()

            delay = 0.5 if test_mode else 2.0
            authors_data = []
            all_compare_data = []

            for idx, sec_uid in enumerate(sec_uids, 1):
                self.manager.log(f"[{idx}/{len(sec_uids)}] Fetching posts...")
                fetcher = DouyinFetcher(sec_uid.strip(), cookies, delay, 2)

                posts = fetcher.fetch_all_posts()
                self.manager.log(f"Fetched {len(posts)} posts")

                if posts:
                    author_id = posts[0]['author_id']
                    author_name = posts[0]['author_name']
                    total_likes = sum(p['likes'] for p in posts)
                    last_post_time = max(p['publish_time'] for p in posts)

                    author_data = {
                        'author_id': author_id,
                        'name': author_name,
                        'fans': 0,
                        'likes': total_likes,
                        'posts': len(posts),
                        'last_post_time': last_post_time
                    }
                    self.db.upsert_author(author_data)
                    authors_data.append(author_data)
                    self.manager.log(f"OK: {author_name}, Posts: {len(posts)}, Likes: {total_likes}")

                    for post in posts:
                        self.db.insert_post_static(post)
                        self.db.insert_snapshot(post)

                        last_snapshot = self.db.get_last_snapshot(post['post_id'])
                        if last_snapshot and last_snapshot['Snapshot_ID'] != self.db.cursor.lastrowid:
                            current_snapshot = {'Post_ID': post['post_id'], 'Likes': post['likes'],
                                              'Comments': post['comments'], 'Shares': post['shares'],
                                              'Collects': post['collects'], 'Views': post['views']}
                            compare_data = self.comparator.calculate_diff(last_snapshot, current_snapshot)
                            self.db.insert_compare(compare_data)
                            all_compare_data.append(compare_data)

            self.manager.log("Exporting Excel report...")
            output_dir = '../../data/output'
            os.makedirs(output_dir, exist_ok=True)
            exporter = ExcelExporter(output_dir)
            report_file = exporter.export_compare_report(all_compare_data if all_compare_data else self.db.get_all_compare_data(), authors_data)

            return True, report_file, len(authors_data), sum(a['posts'] for a in authors_data)

        except Exception as e:
            return False, str(e), 0, 0
        finally:
            if self.db: self.db.close()

print("=" * 60)
print("Douyin Data Collector v4.1 - SQLite Edition")
print("=" * 60)

sec_uids = os.getenv('DOUYIN_SEC_UIDS', '').split(',')
cookies = os.getenv('DOUYIN_COOKIES', '')

if not sec_uids or sec_uids == ['']:
    print("Error: DOUYIN_SEC_UIDS not configured")
    sys.exit(1)

manager = ManagerAgent()
worker = WorkerAgent(manager)
success, result, authors, posts = worker.execute(sec_uids, cookies, test_mode=True)

print("=" * 60)
if success:
    print(f"[SUCCESS] {authors} authors, {posts} posts")
    print(f"[REPORT] {result}")
else:
    print(f"[FAILED] {result}")
    sys.exit(1)
print("=" * 60)
