"""
全文提取模块 — 插件化架构
支持 trafilatura / newspaper4k / readability 三种提取方式
auto 模式按优先级依次尝试
v2.1: 新增 Google News RSS 全文补全层
"""
import requests
import re
import time
import xml.etree.ElementTree as ET
from concurrent.futures import ThreadPoolExecutor, as_completed
from typing import Optional
from urllib.parse import quote_plus

NO_PROXY = {"http": None, "https": None}
HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
                  "(KHTML, like Gecko) Chrome/125.0.0.0 Safari/537.36"
}
EXTRACT_TIMEOUT = 15  # 单篇全文提取超时(秒)
MAX_WORKERS = 3       # 并发提取线程数（避免被封IP）


def _fetch_html(url: str) -> Optional[str]:
    """下载网页HTML"""
    try:
        resp = requests.get(
            url, headers=HEADERS, proxies=NO_PROXY,
            timeout=EXTRACT_TIMEOUT, allow_redirects=True
        )
        resp.raise_for_status()
        resp.encoding = resp.apparent_encoding or "utf-8"
        return resp.text
    except Exception as e:
        print(f"[Extractor] HTML下载失败 {url}: {e}")
        return None


def _extract_trafilatura(url: str, html: str) -> Optional[dict]:
    """使用 trafilatura 提取全文"""
    try:
        import trafilatura
        result = trafilatura.extract(
            html, url=url, include_comments=False,
            include_tables=False, favor_recall=True,
            output_format="txt"
        )
        if not result or len(result.strip()) < 50:
            return None

        metadata = trafilatura.extract(
            html, url=url, include_comments=False,
            output_format="xmltei", with_metadata=True
        )
        # 从 metadata 提取额外信息
        meta_info = trafilatura.metadata.extract_metadata(html, url)

        title = ""
        author = ""
        image_url = ""
        publish_time = ""
        if meta_info:
            title = meta_info.title or ""
            author = meta_info.author or ""
            image_url = meta_info.image or ""
            publish_time = str(meta_info.date) if meta_info.date else ""

        return {
            "title": title,
            "content": result.strip(),
            "image_url": image_url,
            "author": author,
            "publish_time": publish_time,
        }
    except Exception as e:
        print(f"[Extractor] trafilatura失败 {url}: {e}")
        return None


def _extract_newspaper(url: str, html: str) -> Optional[dict]:
    """使用 newspaper4k 提取全文"""
    try:
        from newspaper import Article

        article = Article(url)
        article.download(input_html=html)
        article.parse()

        content = article.text
        if not content or len(content.strip()) < 50:
            return None

        publish_time = ""
        if article.publish_date:
            publish_time = article.publish_date.strftime("%Y-%m-%d %H:%M:%S")

        return {
            "title": article.title or "",
            "content": content.strip(),
            "image_url": article.top_image or "",
            "author": ", ".join(article.authors) if article.authors else "",
            "publish_time": publish_time,
        }
    except Exception as e:
        print(f"[Extractor] newspaper失败 {url}: {e}")
        return None


def _extract_readability(url: str, html: str) -> Optional[dict]:
    """使用 readability-lxml 提取全文"""
    try:
        from readability import Document
        import re

        doc = Document(html, url=url)
        title = doc.title() or ""
        content_html = doc.summary()

        # 简单去HTML标签
        content = re.sub(r'<[^>]+>', ' ', content_html)
        content = re.sub(r'\s+', ' ', content).strip()

        if not content or len(content) < 50:
            return None

        return {
            "title": title,
            "content": content,
            "image_url": "",
            "author": "",
            "publish_time": "",
        }
    except Exception as e:
        print(f"[Extractor] readability失败 {url}: {e}")
        return None


# 方法映射表
EXTRACTORS = {
    "trafilatura": _extract_trafilatura,
    "newspaper": _extract_newspaper,
    "readability": _extract_readability,
}

# auto 模式的尝试顺序
AUTO_ORDER = ["trafilatura", "newspaper", "readability"]


def extract_full_text(url: str, method: str = "auto") -> dict:
    """
    从URL提取全文。

    Args:
        url: 文章URL
        method: "trafilatura" / "newspaper" / "readability" / "auto"(自动尝试)

    Returns:
        {"title": str, "content": str, "image_url": str, "author": str,
         "publish_time": str, "extract_method": str, "success": bool}
    """
    empty = {
        "title": "", "content": "", "image_url": "", "author": "",
        "publish_time": "", "extract_method": "none", "success": False,
    }

    html = _fetch_html(url)
    if not html:
        return empty

    if method == "auto":
        # 依次尝试每种方法
        for m in AUTO_ORDER:
            extractor = EXTRACTORS[m]
            result = extractor(url, html)
            if result and result.get("content"):
                result["extract_method"] = m
                result["success"] = True
                return result
        return empty
    else:
        extractor = EXTRACTORS.get(method)
        if not extractor:
            print(f"[Extractor] 未知方法: {method}")
            return empty
        result = extractor(url, html)
        if result and result.get("content"):
            result["extract_method"] = method
            result["success"] = True
            return result
        return empty


MIN_FULL_TEXT_LEN = 200  # 低于此字数认为全文提取失败


def _title_keywords(title: str, max_words: int = 10) -> str:
    """从标题提取搜索关键词：去掉特殊字符，取前N个词"""
    # 去掉特殊字符
    cleaned = re.sub(r'[^\w\s\'-]', ' ', title)
    words = cleaned.split()[:max_words]
    return " ".join(words)


def _title_similarity(title_a: str, title_b: str) -> float:
    """简单标题相似度：共有词比例"""
    words_a = set(title_a.lower().split())
    words_b = set(title_b.lower().split())
    if not words_a or not words_b:
        return 0.0
    common = words_a & words_b
    return len(common) / min(len(words_a), len(words_b))


def _decode_google_news_url(google_url: str) -> str:
    """解码 Google News 重定向URL，获取真实文章URL。
    Google News RSS返回的链接形如 https://news.google.com/rss/articles/CBMi...
    需要跟踪重定向才能拿到真实URL。"""
    if "news.google.com" not in google_url:
        return google_url  # 已经是真实URL
    try:
        resp = requests.head(
            google_url, headers=HEADERS, proxies=NO_PROXY,
            timeout=10, allow_redirects=True
        )
        final_url = resp.url
        if "news.google.com" not in final_url:
            return final_url
        # head 没跟到，试 get
        resp = requests.get(
            google_url, headers=HEADERS, proxies=NO_PROXY,
            timeout=10, allow_redirects=True
        )
        return resp.url
    except Exception:
        return google_url  # 解码失败，返回原URL


def search_google_news_rss(title: str) -> list[dict]:
    """
    用标题关键词搜索 Google News RSS，返回搜索结果列表。
    每项: {"title": str, "url": str}（url已解码为真实链接）
    """
    keywords = _title_keywords(title)
    if not keywords:
        return []
    search_url = f"https://news.google.com/rss/search?q={quote_plus(keywords)}&hl=en-US&gl=US&ceid=US:en"
    try:
        resp = requests.get(search_url, headers=HEADERS, proxies=NO_PROXY, timeout=15)
        resp.raise_for_status()
        root = ET.fromstring(resp.content)
        results = []
        for item in root.iter("item"):
            item_title = item.findtext("title", "")
            item_link = item.findtext("link", "")
            if item_title and item_link:
                # 解码 Google News 重定向URL为真实URL
                real_url = _decode_google_news_url(item_link)
                results.append({"title": item_title, "url": real_url})
                time.sleep(0.3)  # URL解码频率控制
        return results
    except Exception as e:
        print(f"[Extractor] Google News RSS搜索失败: {e}")
        return []


def supplement_full_text(title: str, original_content: str, original_url: str) -> dict | None:
    """
    全文补全层：当原始全文太短（<200字），尝试通过Google News搜索替代URL获取全文。

    Returns:
        成功: {"content": str, "source_url": str}
        失败: None
    """
    if original_content and len(original_content) >= MIN_FULL_TEXT_LEN:
        return None  # 不需要补全

    print(f"[Extractor] 全文补全：内容过短({len(original_content or '')}字)，尝试Google News搜索...")

    # 频率控制
    time.sleep(1.5)

    results = search_google_news_rss(title)
    if not results:
        print("[Extractor] 全文补全：Google News无搜索结果")
        return None

    # 找标题最相似的文章（排除原URL自身）
    best_match = None
    best_score = 0.0
    for item in results[:10]:  # 最多检查前10条
        if item["url"] == original_url:
            continue
        score = _title_similarity(title, item["title"])
        if score > best_score:
            best_score = score
            best_match = item

    if not best_match or best_score < 0.3:
        print(f"[Extractor] 全文补全：未找到相似文章 (最高相似度: {best_score:.2f})")
        return None

    print(f"[Extractor] 全文补全：找到相似文章 (相似度{best_score:.2f}): {best_match['title'][:50]}")

    # 用 trafilatura 抓取替代URL的全文
    ext_result = extract_full_text(best_match["url"], method="auto")
    if ext_result.get("success") and ext_result.get("content") and len(ext_result["content"]) >= MIN_FULL_TEXT_LEN:
        print(f"[Extractor] 全文补全成功：{len(ext_result['content'])}字")
        return {
            "content": ext_result["content"],
            "source_url": best_match["url"],
        }

    print("[Extractor] 全文补全：替代URL全文提取也失败")
    return None


def extract_batch(articles: list, method: str = "auto", max_workers: int = MAX_WORKERS) -> list:
    """
    批量提取全文，带并发控制。

    Args:
        articles: [{"url": str, ...}, ...]  每篇文章至少要有 url 字段
        method: 提取方法
        max_workers: 并发线程数

    Returns:
        与输入同长度的列表，每项为 extract_full_text 的返回值
    """
    results = [None] * len(articles)

    def _do_extract(idx, url):
        return idx, extract_full_text(url, method=method)

    with ThreadPoolExecutor(max_workers=max_workers) as executor:
        futures = []
        for i, art in enumerate(articles):
            url = art.get("url", "")
            if url:
                futures.append(executor.submit(_do_extract, i, url))
            else:
                results[i] = {
                    "title": "", "content": "", "image_url": "", "author": "",
                    "publish_time": "", "extract_method": "none", "success": False,
                }

        for future in as_completed(futures):
            try:
                idx, result = future.result(timeout=EXTRACT_TIMEOUT + 10)
                results[idx] = result
            except Exception as e:
                # 超时或其他异常，留空
                print(f"[Extractor] 批量提取异常: {e}")

    # 填充未完成的
    for i in range(len(results)):
        if results[i] is None:
            results[i] = {
                "title": "", "content": "", "image_url": "", "author": "",
                "publish_time": "", "extract_method": "none", "success": False,
            }

    return results
