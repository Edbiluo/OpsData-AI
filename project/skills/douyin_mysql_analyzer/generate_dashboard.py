"""HTML看板模板生成器 v2.0 - 聚焦作品增长"""
from dashboard_generator import DashboardGenerator
import os

def format_number(num):
    """格式化数字"""
    if num >= 10000:
        return f"{num/10000:.1f}万"
    return str(num)

def format_duration(seconds):
    """格式化时长"""
    if seconds == 0:
        return "-"
    minutes = seconds // 60
    secs = seconds % 60
    if minutes > 0:
        return f"{minutes}分{secs}秒"
    return f"{secs}秒"

def generate_html_dashboard(db_path, output_path):
    """生成HTML数据看板"""
    gen = DashboardGenerator(db_path)
    dates = gen.get_snapshot_dates()

    if len(dates) < 1:
        print("数据不足，需要至少1天的快照数据")
        gen.close()
        return None

    today = dates[0]
    yesterday = dates[1] if len(dates) > 1 else None

    new_posts = gen.get_new_posts_today(today)
    growth_posts = gen.get_post_growth_rate(today, yesterday) if yesterday else []
    author_growth = gen.get_author_growth_rate(today, yesterday) if yesterday else []
    authors = gen.get_authors_summary()
    gen.close()

    compare_text = f"对比日期: {yesterday}" if yesterday else "首次采集"

    # HTML头部
    html = f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>抖音数据看板 - {today}</title>
    <style>
        * {{ margin: 0; padding: 0; box-sizing: border-box; }}
        body {{ font-family: 'Microsoft YaHei', Arial, sans-serif; background: #f5f7fa; padding: 20px; }}
        .container {{ max-width: 1400px; margin: 0 auto; }}
        .header {{ background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); color: white; padding: 30px; border-radius: 10px; margin-bottom: 20px; }}
        .header h1 {{ font-size: 32px; margin-bottom: 10px; }}
        .header p {{ opacity: 0.9; }}
        .grid {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(250px, 1fr)); gap: 20px; margin-bottom: 20px; }}
        .card {{ background: white; padding: 25px; border-radius: 10px; box-shadow: 0 2px 8px rgba(0,0,0,0.1); }}
        .card-title {{ font-size: 14px; color: #666; margin-bottom: 10px; }}
        .card-value {{ font-size: 32px; font-weight: bold; color: #333; margin-bottom: 5px; }}
        .card-growth {{ font-size: 14px; }}
        .growth-up {{ color: #52c41a; }}
        .table-card {{ background: white; padding: 25px; border-radius: 10px; box-shadow: 0 2px 8px rgba(0,0,0,0.1); margin-bottom: 20px; }}
        table {{ width: 100%; border-collapse: collapse; }}
        th {{ background: #fafafa; padding: 12px; text-align: left; font-weight: 600; color: #333; border-bottom: 2px solid #e8e8e8; }}
        td {{ padding: 12px; border-bottom: 1px solid #f0f0f0; }}
        tr:hover {{ background: #fafafa; }}
        .badge {{ display: inline-block; padding: 4px 12px; border-radius: 12px; font-size: 12px; }}
        .badge-video {{ background: #e6f7ff; color: #1890ff; }}
        .badge-image {{ background: #fff7e6; color: #fa8c16; }}
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>抖音数据看板</h1>
            <p>数据日期: {today} | {compare_text}</p>
        </div>
"""

    # 关键指标卡片
    active_authors = len(set([p['Author_Name'] for p in new_posts])) if new_posts else 0
    html += f"""
        <div class="grid">
            <div class="card">
                <div class="card-title">今日新增作品</div>
                <div class="card-value">{len(new_posts)}</div>
                <div class="card-growth">{'有更新' if len(new_posts) > 0 else '无更新'}</div>
            </div>
            <div class="card">
                <div class="card-title">活跃博主</div>
                <div class="card-value">{active_authors}</div>
                <div class="card-growth">{active_authors}位博主发布</div>
            </div>
            <div class="card">
                <div class="card-title">增长作品数</div>
                <div class="card-value">{len(growth_posts)}</div>
                <div class="card-growth">{'有数据对比' if yesterday else '首次采集'}</div>
            </div>
        </div>
"""

    return html, new_posts, growth_posts, author_growth, authors, yesterday

# 主执行
ROOT_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), '../../..'))
DB_PATH = os.path.join(ROOT_DIR, 'data', 'db', 'douyin_data.db')
OUTPUT_PATH = os.path.join(ROOT_DIR, 'data', 'report', 'dashboard.html')

result = generate_html_dashboard(DB_PATH, OUTPUT_PATH)
if not result:
    exit(1)

html, new_posts, growth_posts, author_growth, authors, yesterday = result

# 新增作品表
if new_posts:
    html += """
        <div class="table-card">
            <h2 style="margin-bottom: 20px;">今日新增作品</h2>
            <table>
                <thead>
                    <tr>
                        <th>博主</th>
                        <th>作品标题</th>
                        <th>类型</th>
                        <th>时长</th>
                        <th>点赞</th>
                        <th>评论</th>
                    </tr>
                </thead>
                <tbody>
"""
    for post in new_posts:
        badge_class = "badge-video" if post['Post_Type'] == 'Video' else "badge-image"
        title = post['Title'][:40] + "..." if len(post['Title']) > 40 else post['Title']
        html += f"""
                    <tr>
                        <td><strong>{post['Author_Name']}</strong></td>
                        <td>{title}</td>
                        <td><span class="badge {badge_class}">{post['Post_Type']}</span></td>
                        <td>{format_duration(post['Duration'])}</td>
                        <td>{format_number(post['Likes'])}</td>
                        <td>{format_number(post['Comments'])}</td>
                    </tr>
"""
    html += """
                </tbody>
            </table>
        </div>
"""

# 增长率排行表
if growth_posts:
    html += """
        <div class="table-card">
            <h2 style="margin-bottom: 20px;">作品增长率 TOP 10</h2>
            <table>
                <thead>
                    <tr>
                        <th>博主</th>
                        <th>作品标题</th>
                        <th>点赞增长率</th>
                        <th>评论增长率</th>
                        <th>当前点赞</th>
                    </tr>
                </thead>
                <tbody>
"""
    for post in growth_posts:
        title = post['Title'][:40] + "..." if len(post['Title']) > 40 else post['Title']
        likes_rate = post['likes_growth'] or 0
        comments_rate = post['comments_growth'] or 0
        html += f"""
                    <tr>
                        <td><strong>{post['Author_Name']}</strong></td>
                        <td>{title}</td>
                        <td class="growth-up">↑ {likes_rate:.1f}%</td>
                        <td class="growth-up">↑ {comments_rate:.1f}%</td>
                        <td>{format_number(post['today_likes'])}</td>
                    </tr>
"""
    html += """
                </tbody>
            </table>
        </div>
"""




# 博主统计表
html += """
        <div class="table-card">
            <h2 style="margin-bottom: 20px;">博主统计</h2>
            <table>
                <thead>
                    <tr>
                        <th>博主名称</th>
                        <th>粉丝数</th>
                        <th>粉丝增长率</th>
                        <th>作品数</th>
                        <th>总获赞</th>
                        <th>最后更新</th>
                    </tr>
                </thead>
                <tbody>
"""

# 构建增长率字典
growth_dict = {g['Author_Name']: g['fans_growth'] for g in author_growth} if author_growth else {}

for author in authors:
    fans_growth = growth_dict.get(author['Author_Name'], None)
    growth_text = f"<td class='growth-up'>↑ {fans_growth:.1f}%</td>" if fans_growth and fans_growth > 0 else "<td>-</td>"

    html += f"""
                    <tr>
                        <td><strong>{author['Author_Name']}</strong></td>
                        <td>{format_number(author['Fans_Count'])}</td>
                        {growth_text}
                        <td>{author['Total_Posts']}</td>
                        <td>{format_number(author['Total_Likes'])}</td>
                        <td>{author['Update_Time']}</td>
                    </tr>
"""

html += """
                </tbody>
            </table>
        </div>
    </div>
</body>
</html>
"""

# 写入文件
os.makedirs(os.path.dirname(OUTPUT_PATH), exist_ok=True)
with open(OUTPUT_PATH, 'w', encoding='utf-8') as f:
    f.write(html)

print(f"Dashboard generated: {OUTPUT_PATH}")
