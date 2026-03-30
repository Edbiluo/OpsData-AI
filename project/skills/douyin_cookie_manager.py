"""
抖音Cookie自动管理采集工具
功能：自动管理Cookie、采集公开数据、导出Excel
"""
import json
import os
import time
import webbrowser
from datetime import datetime, timedelta
from pathlib import Path

try:
    import requests
    import browser_cookie3
except ImportError:
    print("请安装依赖: pip install requests browser-cookie3")
    exit(1)

# 配置
COOKIE_FILE = Path(__file__).parent / "cookie.json"
COOKIE_VALID_MINUTES = 10
DOUYIN_LOGIN_URL = "https://www.douyin.com/"
REQUEST_INTERVAL = 2  # 请求间隔秒数

class DouyinCookieManager:
    """抖音Cookie管理器"""

    def __init__(self):
        self.cookies = None
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        })

    def load_cookie(self):
        """加载本地Cookie"""
        if not COOKIE_FILE.exists():
            return False

        try:
            with open(COOKIE_FILE, 'r', encoding='utf-8') as f:
                data = json.load(f)

            # 检查有效期
            expire_time = datetime.fromisoformat(data['expire_time'])
            if datetime.now() > expire_time:
                print("Cookie已过期")
                return False

            self.cookies = data['cookies']
            print(f"Cookie有效，剩余时间: {(expire_time - datetime.now()).seconds // 60}分钟")
            return True
        except Exception as e:
            print(f"加载Cookie失败: {e}")
            return False

    def extract_cookie_from_browser(self):
        """从Chrome浏览器提取抖音Cookie"""
        try:
            print("正在从Chrome提取Cookie...")
            cj = browser_cookie3.chrome(domain_name='.douyin.com')
            cookies_dict = {cookie.name: cookie.value for cookie in cj}

            if not cookies_dict:
                print("未找到抖音Cookie，请确保已登录")
                return False

            self.cookies = cookies_dict
            self.save_cookie()
            print("Cookie提取成功")
            return True
        except Exception as e:
            print(f"提取Cookie失败: {e}")
            return False

    def save_cookie(self):
        """保存Cookie到本地"""
        expire_time = datetime.now() + timedelta(minutes=COOKIE_VALID_MINUTES)
        data = {
            'cookies': self.cookies,
            'expire_time': expire_time.isoformat()
        }
        with open(COOKIE_FILE, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
        print(f"Cookie已保存，有效期{COOKIE_VALID_MINUTES}分钟")

    def ensure_valid_cookie(self):
        """确保有有效Cookie"""
        if self.load_cookie():
            return True

        print("需要登录抖音...")
        print(f"正在打开浏览器: {DOUYIN_LOGIN_URL}")
        webbrowser.open(DOUYIN_LOGIN_URL)

        input("\n请在浏览器中完成登录，然后按回车继续...")

        return self.extract_cookie_from_browser()

    def fetch_user_data(self, user_url):
        """采集博主公开数据"""
        if not self.ensure_valid_cookie():
            print("无法获取有效Cookie")
            return None

        try:
            self.session.cookies.update(self.cookies)
            response = self.session.get(user_url, timeout=10)

            if response.status_code != 200:
                print(f"请求失败: {response.status_code}")
                return None

            print("数据采集成功")
            return response.text
        except Exception as e:
            print(f"采集失败: {e}")
            return None

    def export_to_excel(self, data, filename="douyin_data.xlsx"):
        """导出数据到Excel"""
        try:
            from project.skills.data_exporter import export_to_excel
            export_to_excel(data, filename)
            print(f"数据已导出: {filename}")
        except ImportError:
            print("未找到data_exporter模块")
        except Exception as e:
            print(f"导出失败: {e}")


def main(user_url=None):
    """主函数"""
    manager = DouyinCookieManager()

    if not user_url:
        user_url = "https://www.douyin.com/user/MS4wLjABAAAAOqOHZoX7iRFO8rBrm5lYg6frNn8eSFu0C5YhEQGLKJo?from_tab_name=main"

    print("=== 抖音数据采集工具 ===")
    html_data = manager.fetch_user_data(user_url)

    if html_data:
        print(f"\n页面数据长度: {len(html_data)} 字符")
        # 保存原始HTML
        output_file = Path(__file__).parent / "douyin_user_page.html"
        with open(output_file, 'w', encoding='utf-8') as f:
            f.write(html_data)
        print(f"原始页面已保存: {output_file}")
        return html_data

    return None


if __name__ == "__main__":
    main()
