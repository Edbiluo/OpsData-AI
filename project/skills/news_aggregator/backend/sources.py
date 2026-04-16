"""
新闻源配置 — 基于饺子（Scout）调研结果
25个金融新闻源，分4大类
RSS优先，无RSS的用Google News代理

每个源的采集策略字段：
  fetch_method: "rss_only" / "rss+extract" / "api" / "scrape"
  extract_method: "auto" / "trafilatura" / "newspaper" / "readability"
"""

# Google News RSS代理模板（{hours}h 由采集引擎动态替换）
GOOGLE_NEWS_PROXY_TPL = "https://news.google.com/rss/search?q=when:{hours}h+allinurl:{domain}&hl=en-US&gl=US&ceid=US:en"

# 默认采集策略
DEFAULT_FETCH_METHOD = "rss+extract"
DEFAULT_EXTRACT_METHOD = "auto"


def _gn(domain: str) -> dict:
    """标记为 Google News 代理源，采集时动态生成 rss_url"""
    return {"_google_news_proxy": True, "_domain": domain}


def _defaults(**overrides) -> dict:
    """为源配置注入默认采集策略字段"""
    base = {
        "fetch_method": DEFAULT_FETCH_METHOD,
        "extract_method": DEFAULT_EXTRACT_METHOD,
    }
    base.update(overrides)
    return base


# ==========================================
# 一、权威实时新闻与宏观解读
# ==========================================
REALTIME_NEWS = [
    {"name": "Bloomberg Markets", "url": "https://www.bloomberg.com",
     "rss_url": "https://feeds.bloomberg.com/markets/news.rss", "category_group": "权威实时新闻",
     **_defaults()},
    {"name": "Bloomberg Economics", "url": "https://www.bloomberg.com",
     "rss_url": "https://feeds.bloomberg.com/economics/news.rss", "category_group": "权威实时新闻",
     **_defaults()},
    {"name": "WSJ Markets", "url": "https://www.wsj.com",
     "rss_url": "https://feeds.a.dj.com/rss/RSSMarketsMain.xml", "category_group": "权威实时新闻",
     **_defaults()},
    {"name": "WSJ World News", "url": "https://www.wsj.com",
     "rss_url": "https://feeds.a.dj.com/rss/RSSWorldNews.xml", "category_group": "权威实时新闻",
     **_defaults()},
    {"name": "Reuters", "url": "https://www.reuters.com",
     "category_group": "权威实时新闻", **_gn("reuters.com"), **_defaults()},
    {"name": "Financial Times", "url": "https://www.ft.com",
     "category_group": "权威实时新闻", **_gn("ft.com"),
     **_defaults(fetch_method="rss_only"), "_note": "付费墙，仅摘要"},
    {"name": "CNBC Top News", "url": "https://www.cnbc.com",
     "rss_url": "https://www.cnbc.com/id/100003114/device/rss/rss.html", "category_group": "权威实时新闻",
     **_defaults()},
    {"name": "CNBC Economy", "url": "https://www.cnbc.com",
     "rss_url": "https://www.cnbc.com/id/15839135/device/rss/rss.html", "category_group": "权威实时新闻",
     **_defaults()},
    {"name": "The Kobeissi Letter", "url": "https://thekobeissiletter.com",
     "category_group": "权威实时新闻", **_gn("thekobeissiletter.com"), **_defaults()},
    {"name": "TradingView News", "url": "https://www.tradingview.com/news",
     "category_group": "权威实时新闻", **_gn("tradingview.com"), **_defaults()},
    {"name": "DailyFX", "url": "https://www.dailyfx.com",
     "category_group": "权威实时新闻", **_gn("dailyfx.com"),
     **_defaults(), "_note": "原RSS返回403，改用Google News代理"},
    {"name": "ForexLive", "url": "https://www.forexlive.com",
     "rss_url": "https://www.forexlive.com/feed/", "category_group": "权威实时新闻",
     **_defaults()},
    {"name": "StreetInsider", "url": "https://www.streetinsider.com",
     "category_group": "权威实时新闻", **_gn("streetinsider.com"), **_defaults()},
]

# ==========================================
# 二、深度复盘与投资策略
# ==========================================
DEEP_ANALYSIS = [
    {"name": "Barron's", "url": "https://www.barrons.com",
     "category_group": "深度复盘与投资策略", **_gn("barrons.com"), **_defaults()},
    {"name": "Seeking Alpha", "url": "https://seekingalpha.com",
     "rss_url": "https://seekingalpha.com/market_currents.xml", "category_group": "深度复盘与投资策略",
     **_defaults()},
    {"name": "MarketWatch", "url": "https://www.marketwatch.com",
     "rss_url": "https://www.marketwatch.com/rss/topstories", "category_group": "深度复盘与投资策略",
     **_defaults()},
    {"name": "Morningstar", "url": "https://www.morningstar.com",
     "category_group": "深度复盘与投资策略", **_gn("morningstar.com"), **_defaults()},
    {"name": "ZeroHedge", "url": "https://www.zerohedge.com",
     "category_group": "深度复盘与投资策略", **_gn("zerohedge.com"),
     **_defaults(), "_note": "直连超时，改用Google News代理"},
]

# ==========================================
# 三、技术分析、数据与工具
# ==========================================
TECHNICAL_DATA = [
    {"name": "Finviz", "url": "https://finviz.com",
     "category_group": "技术分析与数据", **_gn("finviz.com"), **_defaults()},
    {"name": "Investing.com", "url": "https://www.investing.com",
     "category_group": "技术分析与数据", **_gn("investing.com"),
     **_defaults(), "_note": "Cloudflare反爬，改用Google News代理"},
]

# ==========================================
# 四、顶级投行与独立宏观研究
# ==========================================
INSTITUTIONAL_RESEARCH = [
    {"name": "Goldman Sachs Insights", "url": "https://www.goldmansachs.com",
     "category_group": "投行与宏观研究", **_gn("goldmansachs.com"), **_defaults()},
    {"name": "J.P. Morgan Research", "url": "https://www.jpmorgan.com/insights",
     "category_group": "投行与宏观研究", **_gn("jpmorgan.com"), **_defaults()},
    {"name": "Charles Schwab", "url": "https://www.schwab.com/learn",
     "category_group": "投行与宏观研究", **_gn("schwab.com"), **_defaults()},
    {"name": "RealVision", "url": "https://www.realvision.com",
     "category_group": "投行与宏观研究", **_gn("realvision.com"), **_defaults()},
    {"name": "Wolf Street", "url": "https://wolfstreet.com",
     "rss_url": "https://wolfstreet.com/feed/", "category_group": "投行与宏观研究",
     **_defaults()},
]

ALL_SOURCES = REALTIME_NEWS + DEEP_ANALYSIS + TECHNICAL_DATA + INSTITUTIONAL_RESEARCH


def resolve_rss_url(source: dict, hours: int = 2) -> str:
    """解析实际的RSS URL。Google News代理源动态替换时间窗口"""
    if source.get("_google_news_proxy"):
        return GOOGLE_NEWS_PROXY_TPL.format(hours=hours, domain=source["_domain"])
    return source.get("rss_url", "")


def get_all_sources():
    return ALL_SOURCES


def get_sources_by_group(group_name):
    return [s for s in ALL_SOURCES if s["category_group"] == group_name]
