"""主程序 v4.0 - 时序快照+智能增量+高并发反爬"""
import os
import sys
import time
from datetime import datetime
from dotenv import load_dotenv

load_dotenv()

from fetcher import DouyinFetcher
from database import MySQLHandler
from update_engine import UpdateEngine
from comparator import DataComparator
from exporter import ExcelExporter
from config import DB_CONFIG, DOUYIN_COOKIES, OUTPUT_DIR, ANTI_CRAWL

class ManagerAgent:
    """Manager Agent - 任务调度与规则判断"""
    def __init__(self):
        self.tasks = []

    def plan_tasks(self, author_count: int, estimated_posts: int):
        """任务规划"""
        print(f"\n🧠 Manager: 规划任务 - {author_count}个作者, 预计{estimated_posts}个作品")
        self.tasks = ['初始化数据库', '更新作者信息', '智能增量更新作品', '计算快照差值', '导出Excel报表']
        return self.tasks

    def report_progress(self, task: str, status: str):
        """进度报告"""
        print(f"📊 Manager: {task} - {status}")

class WorkerAgent:
    """Worker Agent - 数据采集与处理执行"""
    def __init__(self, manager: ManagerAgent):
        self.manager = manager
        self.db = None
        self.engine = UpdateEngine()
        self.comparator = DataComparator()
        self.exporter = ExcelExporter(OUTPUT_DIR)

    def execute(self, sec_uids: list):
        """执行采集任务"""
        try:
            # 任务1: 初始化数据库
            self.manager.report_progress('初始化数据库', '执行中')
            self.db = MySQLHandler(**DB_CONFIG)
            self.db.connect()
            schema_path = os.path.join(os.path.dirname(__file__), 'database_schema.sql')
            if os.path.exists(schema_path):
                self.db.init_tables(schema_path)
            self.manager.report_progress('初始化数据库', '完成')

            # 任务2: 更新作者信息
            self.manager.report_progress('更新作者信息', '执行中')
            authors_data = []
            for sec_uid in sec_uids:
                fetcher = DouyinFetcher(sec_uid, DOUYIN_COOKIES, ANTI_CRAWL['base_delay'], ANTI_CRAWL['max_retry'])
                author = fetcher.fetch_author_info()
                if author:
                    self.db.upsert_author(author)
                    authors_data.append(author)
            self.manager.report_progress('更新作者信息', f'完成 - {len(authors_data)}个作者')

            # 任务3: 智能增量更新作品
            self.manager.report_progress('智能增量更新作品', '执行中')
            all_compare_data = []
            for author in authors_data:
                fetcher = DouyinFetcher(author.get('sec_uid', sec_uids[0]), DOUYIN_COOKIES, ANTI_CRAWL['base_delay'], ANTI_CRAWL['max_retry'])
                posts = fetcher.fetch_all_posts()
                posts_to_update = self.engine.filter_posts_to_update(posts)

                for post in posts_to_update:
                    self.db.insert_post_static(post)
                    self.db.insert_snapshot(post)

                    last_snapshot = self.db.get_last_snapshot(post['post_id'])
                    if last_snapshot:
                        current_snapshot = {'Post_ID': post['post_id'], 'Likes': post['likes'], 'Comments': post['comments'], 'Shares': post['shares'], 'Collects': post['collects'], 'Views': post['views']}
                        compare_data = self.comparator.calculate_diff(last_snapshot, current_snapshot)
                        self.db.insert_compare(compare_data)
                        all_compare_data.append(compare_data)

            self.manager.report_progress('智能增量更新作品', f'完成 - {len(all_compare_data)}个作品')

            # 任务4: 导出Excel报表
            self.manager.report_progress('导出Excel报表', '执行中')
            report_file = self.exporter.export_compare_report(all_compare_data, authors_data)
            self.manager.report_progress('导出Excel报表', f'完成 - {report_file}')

            return True, report_file

        except Exception as e:
            print(f"🔴 Worker上报Manager: 执行失败 - {e}")
            return False, str(e)
        finally:
            if self.db:
                self.db.close()

def main():
    """主入口"""
    print("=" * 60)
    print("抖音数据采集系统 v4.0 - 时序快照架构")
    print("=" * 60)

    sec_uids = os.getenv('DOUYIN_SEC_UIDS', '').split(',')
    if not sec_uids or sec_uids == ['']:
        print("错误: 未配置DOUYIN_SEC_UIDS")
        sys.exit(1)

    manager = ManagerAgent()
    manager.plan_tasks(len(sec_uids), len(sec_uids) * 50)

    worker = WorkerAgent(manager)
    success, result = worker.execute(sec_uids)

    print("=" * 60)
    if success:
        print(f"✅ 执行成功\n📄 报表: {result}")
    else:
        print(f"❌ 执行失败: {result}")
        sys.exit(1)

if __name__ == '__main__':
    main()
