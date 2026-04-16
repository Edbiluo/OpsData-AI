"""
烧麦（Reviewer）— AI审核多维打标模块 v2.1
通过用户配置的LLM API对文章进行多维标签打标 + AI摘要
支持 OpenAI 兼容接口（OpenAI / Claude / DeepSeek / 本地模型等）
"""
import requests
import json

NO_PROXY = {"http": None, "https": None}

# 兼容老版本的单分类列表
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
    """烧麦 — AI审核员（v2.1 多维打标）"""

    def __init__(self, api_url: str, api_key: str, model: str):
        self.api_url = api_url.rstrip("/")
        self.api_key = api_key
        self.model = model

    def review_article(self, title: str, content: str) -> dict:
        """
        对文章进行多维打标 + 生成AI摘要。

        Args:
            title: 文章标题
            content: 文章全文或摘要

        Returns:
            {
                "tags": ["新能源", "光伏", "TSLA", "看多"],
                "summary": "100-200字AI摘要",
                "sentiment": "bullish/bearish/neutral",
                "category": "单分类（兼容老版本）"
            }
        """
        # 内容截断，避免超token
        text = content[:3000] if content else ""

        prompt = f"""你是一个专业的金融新闻分析师（代号：烧麦）。请仔细阅读以下新闻，完成两项任务：

## 任务1：多维标签打标
请为这篇文章打上多个标签，标签数量不限，但要准确、有信息量。
标签维度指引（不限于此，自由判断）：
- **行业**：如 新能源、半导体、金融、医药、消费、房地产、汽车、互联网...
- **涉及标的**：如 TSLA、AAPL、NVDA、BTC、黄金、原油、美元、人民币...
- **事件类型**：如 财报、政策、并购、央行决议、IPO、裁员、产品发布、数据公布...
- **情绪倾向**：看多、看空、中性
- **深度标签**：如 深度分析、快讯、评论、数据报告...

## 任务2：AI摘要
用中文写一段100-200字的摘要，提炼核心要点，不要简单复述标题。

## 新闻标题
{title}

## 新闻内容
{text}

## 输出格式（严格JSON）
请直接返回JSON，不要加markdown代码块标记：
{{"tags": ["标签1", "标签2", "标签3", ...], "summary": "100-200字中文摘要", "sentiment": "bullish/bearish/neutral", "category": "从以下选一个最匹配的主分类：宏观经济/股票市场/外汇市场/大宗商品/加密货币/债券与利率/投资策略/公司动态/地缘政治/科技与创新/监管与合规/行业分析/其他"}}"""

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
                    "temperature": 0.3,
                    "max_tokens": 800,
                },
                proxies=NO_PROXY,
                timeout=60,
            )
            resp.raise_for_status()
            data = resp.json()
            raw = data["choices"][0]["message"]["content"].strip()

            # 尝试提取JSON（处理LLM可能加的markdown代码块）
            result = self._parse_json(raw)
            if result:
                # 验证并规范化
                tags = result.get("tags", [])
                if not isinstance(tags, list):
                    tags = []
                summary = result.get("summary", "")
                sentiment = result.get("sentiment", "neutral")
                if sentiment not in ("bullish", "bearish", "neutral"):
                    sentiment = "neutral"
                category = result.get("category", "其他")
                # 验证category是否在列表中
                if category not in CATEGORIES:
                    # 模糊匹配
                    for cat in CATEGORIES:
                        if cat in category or category in cat:
                            category = cat
                            break
                    else:
                        category = "其他"

                return {
                    "tags": tags,
                    "summary": summary,
                    "sentiment": sentiment,
                    "category": category,
                }

            # JSON解析失败，降级为老版本单分类
            print(f"[烧麦] JSON解析失败，降级为单分类: {raw[:100]}")
            return self._fallback_classify(title, content)

        except Exception as e:
            print(f"[烧麦] 审核失败: {e}")
            return {"tags": [], "summary": "", "sentiment": "neutral", "category": ""}

    def _parse_json(self, raw: str) -> dict | None:
        """尝试从LLM返回中提取JSON"""
        # 直接解析
        try:
            return json.loads(raw)
        except json.JSONDecodeError:
            pass

        # 去掉markdown代码块
        import re
        match = re.search(r'```(?:json)?\s*\n?(.*?)\n?```', raw, re.DOTALL)
        if match:
            try:
                return json.loads(match.group(1).strip())
            except json.JSONDecodeError:
                pass

        # 提取第一个 { ... } 块
        match = re.search(r'\{.*\}', raw, re.DOTALL)
        if match:
            try:
                return json.loads(match.group(0))
            except json.JSONDecodeError:
                pass

        return None

    def _fallback_classify(self, title: str, content: str) -> dict:
        """降级方案：使用老版本的单分类逻辑"""
        category = self.classify(title, content[:300] if content else "")
        return {"tags": [], "summary": "", "sentiment": "neutral", "category": category}

    def classify(self, title: str, summary: str) -> str:
        """对文章进行分类，返回分类名（兼容老版本接口）"""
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

    def batch_review(self, articles: list[dict]) -> list[dict]:
        """批量多维打标（v2.1新版）"""
        for i, art in enumerate(articles):
            if art.get("ai_reviewed") or art.get("ai_category"):
                continue
            title = art.get("title", "")
            content = art.get("content", "") or art.get("summary", "")
            result = self.review_article(title, content)
            if result:
                art["ai_category"] = result.get("category", "")
                art["ai_tags"] = json.dumps(result.get("tags", []), ensure_ascii=False)
                art["ai_summary"] = result.get("summary", "")
                art["ai_reviewed"] = 1
                tags_str = ", ".join(result.get("tags", [])[:5])
                print(f"[烧麦] [{i+1}/{len(articles)}] {title[:40]}... -> [{tags_str}] ({result.get('category', '')})")
        return articles

    def batch_classify(self, articles: list[dict]) -> list[dict]:
        """批量分类文章（兼容老版本接口）"""
        for i, art in enumerate(articles):
            if art.get("ai_reviewed") or art.get("ai_category"):
                continue
            title = art.get("title", "")
            summary = art.get("summary", "") or art.get("content", "")[:300]
            category = self.classify(title, summary)
            if category:
                art["ai_category"] = category
                art["ai_reviewed"] = 1
                print(f"[烧麦] [{i+1}/{len(articles)}] {title[:40]}... -> {category}")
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
