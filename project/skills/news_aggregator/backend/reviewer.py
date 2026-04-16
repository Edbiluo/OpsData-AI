"""
🏷️ 烧麦（Reviewer）— AI审核分类模块
通过用户配置的LLM API对文章进行智能分类
支持 OpenAI 兼容接口（OpenAI / Claude / DeepSeek / 本地模型等）
"""
import requests
import json

NO_PROXY = {"http": None, "https": None}

# 金融新闻分类体系
CATEGORIES = [
    "宏观经济",       # 央行政策、GDP、通胀、就业
    "股票市场",       # 个股、指数、IPO、财报
    "外汇市场",       # 汇率、外汇交易、货币政策
    "大宗商品",       # 黄金、原油、农产品
    "加密货币",       # BTC、ETH、Web3
    "债券与利率",     # 国债、收益率、信用
    "投资策略",       # 投资建议、资产配置
    "公司动态",       # 并购、裁员、管理层变动
    "地缘政治",       # 战争、制裁、贸易摩擦
    "科技与创新",     # AI、芯片、科技公司
    "监管与合规",     # SEC、法规、反垄断
    "行业分析",       # 特定行业深度分析
    "其他",
]


class Reviewer:
    """烧麦 — AI审核员"""

    def __init__(self, api_url: str, api_key: str, model: str):
        self.api_url = api_url.rstrip("/")
        self.api_key = api_key
        self.model = model

    def classify(self, title: str, summary: str) -> str:
        """对文章进行分类，返回分类名"""
        prompt = f"""你是一个专业的金融新闻分类审核员（代号：烧麦）。
请根据以下新闻标题和摘要，从给定分类中选择最合适的一个。

【分类列表】
{json.dumps(CATEGORIES, ensure_ascii=False)}

【新闻标题】{title}
【新闻摘要】{summary[:300]}

请直接返回分类名称，不要返回其他内容。只返回一个分类名。"""

        try:
            resp = requests.post(
                f"{self.api_url}/chat/completions",
                headers={
                    "Authorization": f"Bearer {self.api_key}",
                    "Content-Type": "application/json",
                },
                json={
                    "model": self.model,
                    "messages": [{"role": "user", "content": prompt}],
                    "temperature": 0.1,
                    "max_tokens": 50,
                },
                proxies=NO_PROXY,
                timeout=30,
            )
            resp.raise_for_status()
            data = resp.json()
            result = data["choices"][0]["message"]["content"].strip()

            # 验证返回的分类是否在列表中
            for cat in CATEGORIES:
                if cat in result:
                    return cat
            return "其他"

        except Exception as e:
            print(f"[烧麦] 分类失败: {e}")
            return ""

    def batch_classify(self, articles: list[dict]) -> list[dict]:
        """批量分类文章"""
        for i, art in enumerate(articles):
            if art.get("ai_reviewed") or art.get("ai_category"):
                continue
            title = art.get("title", "")
            summary = art.get("summary", "") or art.get("content", "")[:300]
            category = self.classify(title, summary)
            if category:
                art["ai_category"] = category
                art["ai_reviewed"] = 1
                print(f"[烧麦] [{i+1}/{len(articles)}] {title[:40]}... → {category}")
        return articles


def get_available_models(api_url: str, api_key: str) -> list[str]:
    """获取API可用模型列表"""
    try:
        resp = requests.get(
            f"{api_url.rstrip('/')}/models",
            headers={"Authorization": f"Bearer {api_key}"},
            proxies=NO_PROXY,
            timeout=15,
        )
        resp.raise_for_status()
        data = resp.json()
        models = data.get("data", [])
        return [m["id"] for m in models]
    except Exception as e:
        print(f"[烧麦] 获取模型列表失败: {e}")
        return []


def get_categories():
    """返回分类列表"""
    return CATEGORIES
