"""
新闻采集引擎 — 插件化架构
RSS发现文章 + 全文提取补充 + 图片下载 + 时间窗口过滤 + 内容Hash去重

采集策略(fetch_method):
  - rss_only: 仅RSS，不做全文提取
  - rss+extract: RSS发现 + 全文提取补充content
  - api: 预留，后续扩展
  - scrape: 预留，后续扩展
"""
import feedparser
import requests
import os
import re
import hashlib
import time
from datetime import datetime, timedelta, timezone
from urllib.parse import urlparse
from html import unescape

from extractors import extract_full_text, extract_batch

IMAGE_DIR = os.path.join(os.path.dirname(__file__), "data", "images")
os.makedirs(IMAGE_DIR, exist_ok=True)

NO_PROXY = {"http": None, "https": None}
HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
                  "(KHTML, like Gecko) Chrome/125.0.0.0 Safari/537.36"
}
REQUEST_TIMEOUT = 30


def fetch_rss(rss_url: str, hours: int = 2) -> dict:
    """解析RSS源，按时间窗口过滤，返回 {articles, rss_total, filtered, error}"""
    try:
        resp = requests.get(rss_url, headers=HEADERS, proxies=NO_PROXY, timeout=REQUEST_TIMEOUT)
        resp.raise_for_status()
        feed = feedparser.parse(resp.content)
    except Exception as e:
        return {"articles": [], "rss_total": 0, "filtered": 0, "error": str(e)}

    rss_total = len(feed.entries)
    cutoff = datetime.now(timezone.utc) - timedelta(hours=hours)
    articles = []
    filtered = 0
    for entry in feed.entries:
        article = parse_entry(entry)
        if not article:
            continue
        pub_dt = parse_datetime_utc(entry)
        if pub_dt and pub_dt < cutoff:
            filtered += 1
            continue
        articles.append(article)
    return {"articles": articles, "rss_total": rss_total, "filtered": filtered, "error": None}


def parse_datetime_utc(entry) -> datetime | None:
    """解析 entry 的发布时间为 UTC datetime"""
    for field in ("published_parsed", "updated_parsed"):
        parsed = getattr(entry, field, None)
        if parsed:
            try:
                dt = datetime(*parsed[:6])
                # feedparser 的 parsed 时间已经是 UTC
                return dt.replace(tzinfo=timezone.utc)
            except Exception:
                pass
    return None


def parse_entry(entry) -> dict | None:
    """解析单条RSS entry为文章字典"""
    title = entry.get("title", "").strip()
    link = entry.get("link", "").strip()
    if not title or not link:
        return None

    content = ""
    if hasattr(entry, "content") and entry.content:
        content = entry.content[0].get("value", "")
    summary = entry.get("summary", "") or entry.get("description", "")

    content_text = strip_html(content) if content else ""
    summary_text = strip_html(summary) if summary else ""
    if not content_text and summary_text:
        content_text = summary_text

    image_url = extract_image(entry, content or summary)
    publish_time = parse_publish_time(entry)
    author = entry.get("author", "") or ""

    return {
        "title": unescape(title),
        "url": link,
        "content": content_text,
        "summary": summary_text[:500] if summary_text else content_text[:500],
        "author": author,
        "image_url": image_url,
        "publish_time": publish_time,
    }


def extract_image(entry, html_content: str) -> str:
    if hasattr(entry, "media_content") and entry.media_content:
        for media in entry.media_content:
            url = media.get("url", "")
            if url and is_image_url(url):
                return url
    if hasattr(entry, "media_thumbnail") and entry.media_thumbnail:
        for thumb in entry.media_thumbnail:
            url = thumb.get("url", "")
            if url:
                return url
    if hasattr(entry, "enclosures") and entry.enclosures:
        for enc in entry.enclosures:
            url = enc.get("href", "") or enc.get("url", "")
            if url and is_image_url(url):
                return url
    if html_content:
        match = re.search(r'<img[^>]+src=["\']([^"\']+)["\']', html_content)
        if match:
            return match.group(1)
    return ""


def is_image_url(url: str) -> bool:
    image_exts = ('.jpg', '.jpeg', '.png', '.gif', '.webp', '.bmp', '.svg')
    parsed = urlparse(url)
    path_lower = parsed.path.lower()
    return any(path_lower.endswith(ext) for ext in image_exts) or "image" in parsed.path.lower()


def download_image(image_url: str) -> str:
    if not image_url:
        return ""
    try:
        url_hash = hashlib.md5(image_url.encode()).hexdigest()[:12]
        ext = os.path.splitext(urlparse(image_url).path)[1] or ".jpg"
        if ext not in ('.jpg', '.jpeg', '.png', '.gif', '.webp', '.bmp'):
            ext = ".jpg"
        filename = f"{url_hash}{ext}"
        filepath = os.path.join(IMAGE_DIR, filename)
        if os.path.exists(filepath):
            return f"images/{filename}"
        resp = requests.get(image_url, headers=HEADERS, proxies=NO_PROXY, timeout=REQUEST_TIMEOUT, stream=True)
        resp.raise_for_status()
        with open(filepath, "wb") as f:
            for chunk in resp.iter_content(8192):
                f.write(chunk)
        return f"images/{filename}"
    except Exception as e:
        print(f"[Fetcher] 图片下载失败 {image_url}: {e}")
        return ""


def parse_publish_time(entry) -> str:
    for field in ("published_parsed", "updated_parsed"):
        parsed = getattr(entry, field, None)
        if parsed:
            try:
                return datetime(*parsed[:6]).strftime("%Y-%m-%d %H:%M:%S")
            except Exception:
                pass
    for field in ("published", "updated"):
        raw = entry.get(field, "")
        if raw:
            return raw[:19]
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")


def strip_html(html: str) -> str:
    text = re.sub(r'<script[^>]*>.*?</script>', '', html, flags=re.DOTALL)
    text = re.sub(r'<style[^>]*>.*?</style>', '', text, flags=re.DOTALL)
    text = re.sub(r'<[^>]+>', ' ', text)
    text = re.sub(r'\s+', ' ', text).strip()
    return unescape(text)


def generate_hash(url: str) -> str:
    """对文章URL生成MD5 hash，用于去重"""
    normalized = url.strip().rstrip("/").lower()
    # 去掉常见的跟踪参数
    for sep in ("?utm_", "&utm_", "#"):
        idx = normalized.find(sep)
        if idx > 0:
            normalized = normalized[:idx]
    return hashlib.md5(normalized.encode()).hexdigest()


def fetch_source(source: dict, rss_url: str, hours: int = 2) -> dict:
    """
    采集单个源，返回 {articles, rss_total, filtered, extracted, error}

    插件化策略：
    - rss_only: 仅RSS摘要
    - rss+extract: RSS发现文章 → 全文提取补充content
    - 其他策略预留
    """
    if not rss_url:
        return {"articles": [], "rss_total": 0, "filtered": 0, "extracted": 0, "error": "无RSS地址"}

    # Step 1: RSS拿文章列表
    result = fetch_rss(rss_url, hours=hours)
    if result["error"]:
        return result

    result["extracted"] = 0

    # Step 2: 根据采集策略决定是否全文提取
    fetch_method = source.get("fetch_method", "rss+extract")
    extract_method = source.get("extract_method", "auto")

    if fetch_method == "rss+extract" and result["articles"]:
        extracted_count = 0
        # 批量提取全文
        extract_results = extract_batch(
            result["articles"], method=extract_method, max_workers=3
        )
        for art, ext in zip(result["articles"], extract_results):
            if ext.get("success") and ext.get("content"):
                # 全文提取成功 → 用全文替换RSS摘要
                rss_content = art.get("content", "")
                full_content = ext["content"]

                # 只有当全文明显比RSS内容长时才替换
                if len(full_content) > len(rss_content) * 1.2:
                    art["content"] = full_content
                    # 补充摘要（取全文前500字）
                    if not art.get("summary") or len(art["summary"]) < 100:
                        art["summary"] = full_content[:500]

                # 补充其他字段（如果RSS没给的话）
                if not art.get("image_url") and ext.get("image_url"):
                    art["image_url"] = ext["image_url"]
                if not art.get("author") and ext.get("author"):
                    art["author"] = ext["author"]

                art["extract_method"] = ext.get("extract_method", "")
                extracted_count += 1
            else:
                # 提取失败 → 保留RSS给的摘要（降级）
                art["extract_method"] = "rss_fallback"

        result["extracted"] = extracted_count
        print(f"[Fetcher] {source.get('name', '?')}: "
              f"{len(result['articles'])}篇文章, {extracted_count}篇全文提取成功")

    # Step 3: 生成hash + 下载图片
    for art in result["articles"]:
        art["content_hash"] = generate_hash(art["url"])
        if art.get("image_url"):
            art["local_image"] = download_image(art["image_url"])
        else:
            art["local_image"] = ""

    time.sleep(0.5)
    return result
