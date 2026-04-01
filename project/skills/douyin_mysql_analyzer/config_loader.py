"""配置加载器 v5.0"""
import json
import os

def load_config(config_path: str = None):
    """加载配置文件"""
    if not config_path:
        root_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), '../../..'))
        config_path = os.path.join(root_dir, 'douyin_config.json')

    if not os.path.exists(config_path):
        raise FileNotFoundError(f"配置文件不存在: {config_path}")

    with open(config_path, 'r', encoding='utf-8') as f:
        config = json.load(f)

    cookies = config.get('cookies', '')
    sec_uids = [author['sec_uid'] for author in config.get('authors', [])]

    return cookies, sec_uids
