import csv
from datetime import datetime

def get_douyin_user_info(user_url):
    """提取抖音博主基础信息"""
    sec_uid = user_url.split('user/')[1].split('?')[0]
    vid = user_url.split('vid=')[1].split('&')[0] if 'vid=' in user_url else ''

    user_data = {
        'SEC_UID': sec_uid,
        'VID': vid,
        '主页链接': user_url,
        '采集时间': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
        '说明': '基础信息已提取，详细数据需使用开源API'
    }

    print(f"[OK] 已提取用户标识")
    print(f"  SEC_UID: {sec_uid}")
    if vid:
        print(f"  VID: {vid}")

    return user_data

def export_to_csv(data, filename='douyin_user_info'):
    """导出到CSV"""
    output_file = f"{filename}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
    with open(output_file, 'w', newline='', encoding='utf-8-sig') as f:
        writer = csv.DictWriter(f, fieldnames=data.keys())
        writer.writeheader()
        writer.writerow(data)
    print(f"\n[OK] 数据已导出: {output_file}")
    return output_file

if __name__ == '__main__':
    url = "https://www.douyin.com/user/MS4wLjABAAAADzjlxfC2qYq59zZrhoVtQiKKVncEDVW-62oDtwugPgs4T77it447EX7sWB_8QoCa?from_tab_name=main&vid=7599638774682799410"

    user_info = get_douyin_user_info(url)
    export_to_csv(user_info)
