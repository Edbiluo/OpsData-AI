# API请求技能 v1.0
import requests
import time

def safe_request(url, method="GET", headers=None, params=None, data=None, timeout=10):
    """合规的API请求"""
    try:
        response = requests.request(
            method=method,
            url=url,
            headers=headers,
            params=params,
            json=data,
            timeout=timeout
        )
        response.raise_for_status()
        return {"success": True, "data": response.json()}
    except Exception as e:
        return {"success": False, "error": str(e)}
