"""
新闻聚合系统 — 后端API (FastAPI + WebSocket)
v2.1
"""
import asyncio
import json
import os
import threading
from contextlib import asynccontextmanager
from datetime import datetime
from typing import Optional

from fastapi import FastAPI, Query, HTTPException, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from database import (init_db, get_conn, insert_article, get_articles, get_article_by_id,
                       get_all_sources as db_get_sources, insert_source, insert_fetch_log,
                       update_fetch_log, update_article_category, update_article_review,
                       get_fetch_logs, clear_all_data, get_articles_by_tag, get_all_tags)
from sources import ALL_SOURCES, resolve_rss_url
from fetcher import fetch_source
from extractors import supplement_full_text
from reviewer import Reviewer, get_available_models, get_categories
from agent_status import log_task, get_agent_status, get_task_history


# ========== WebSocket 连接管理 ==========
class ConnectionManager:
    def __init__(self):
        self.connections: list[WebSocket] = []

    async def connect(self, ws: WebSocket):
        await ws.accept()
        self.connections.append(ws)

    def disconnect(self, ws: WebSocket):
        if ws in self.connections:
            self.connections.remove(ws)

    async def broadcast(self, data: dict):
        msg = json.dumps(data, ensure_ascii=False)
        dead = []
        for ws in self.connections:
            try:
                await ws.send_text(msg)
            except Exception:
                dead.append(ws)
        for ws in dead:
            self.connections.remove(ws)


ws_manager = ConnectionManager()
# asyncio loop ref for thread -> async bridge
_loop: Optional[asyncio.AbstractEventLoop] = None


def ws_send(data: dict):
    """从同步线程安全地发送 WebSocket 消息"""
    if _loop and ws_manager.connections:
        asyncio.run_coroutine_threadsafe(ws_manager.broadcast(data), _loop)


# ========== 全局状态 ==========
fetch_status = {
    "running": False,
    "progress": 0,
    "total": 0,
    "current_source": "",
    "results": [],
    "errors": [],
    "started_at": None,
    "finished_at": None,
    "total_articles": 0,
}

ai_config = {"api_url": "", "api_key": "", "model": ""}


@asynccontextmanager
async def lifespan(app: FastAPI):
    global _loop
    _loop = asyncio.get_running_loop()
    init_db()
    _seed_sources()
    yield


app = FastAPI(title="OpsData News Aggregator", version="2.1", lifespan=lifespan)
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])

IMAGE_DIR = os.path.join(os.path.dirname(__file__), "data", "images")
os.makedirs(IMAGE_DIR, exist_ok=True)
app.mount("/images", StaticFiles(directory=IMAGE_DIR), name="images")


def _seed_sources():
    for s in ALL_SOURCES:
        rss_url = s.get("rss_url", "") or resolve_rss_url(s, hours=2)
        insert_source(s["name"], s["url"], rss_url, s["category_group"])


# ========== WebSocket ==========
@app.websocket("/ws")
async def websocket_endpoint(ws: WebSocket):
    await ws_manager.connect(ws)
    # 连接后立即推送当前状态
    await ws.send_text(json.dumps({"type": "status", **fetch_status}, ensure_ascii=False))
    try:
        while True:
            await ws.receive_text()  # keep alive
    except WebSocketDisconnect:
        ws_manager.disconnect(ws)


# ========== AI 配置 ==========
@app.get("/api/ai/config")
def get_ai_config():
    return {"api_url": ai_config["api_url"], "api_key": "***" if ai_config["api_key"] else "", "model": ai_config["model"]}


@app.post("/api/ai/config")
def set_ai_config(data: dict):
    ai_config["api_url"] = data.get("api_url", "").strip()
    ai_config["api_key"] = data.get("api_key", "").strip()
    ai_config["model"] = data.get("model", "").strip()
    return {"status": "ok"}


@app.get("/api/ai/models")
def list_models():
    if not ai_config["api_url"] or not ai_config["api_key"]:
        return {"models": [], "error": "请先配置API URL和Key"}
    return {"models": get_available_models(ai_config["api_url"], ai_config["api_key"])}


@app.get("/api/ai/categories")
def list_categories():
    return {"categories": get_categories()}


# ========== 源管理 ==========
@app.get("/api/sources")
def list_sources():
    return {"sources": db_get_sources(enabled_only=False)}


@app.post("/api/sources/{source_id}/toggle")
def toggle_source(source_id: int):
    conn = get_conn()
    row = conn.execute("SELECT enabled FROM sources WHERE id=?", (source_id,)).fetchone()
    if not row:
        conn.close()
        raise HTTPException(404, "源不存在")
    new_val = 0 if row["enabled"] else 1
    conn.execute("UPDATE sources SET enabled=? WHERE id=?", (new_val, source_id))
    conn.commit()
    conn.close()
    return {"status": "ok", "enabled": bool(new_val)}


# ========== 采集控制 ==========
@app.post("/api/fetch/start")
def start_fetch(data: dict = None):
    if fetch_status["running"]:
        return {"status": "error", "message": "采集正在进行中"}
    hours = 2
    if data:
        hours = data.get("hours", 2)
    thread = threading.Thread(target=_run_fetch, args=(hours,), daemon=True)
    thread.start()
    return {"status": "ok", "message": f"采集已启动（最近{hours}小时）"}


@app.get("/api/fetch/status")
def get_fetch_status():
    return fetch_status


def _run_fetch(hours: int = 2):
    sources = db_get_sources(enabled_only=True)

    fetch_status.update({
        "running": True, "progress": 0, "total": len(sources),
        "current_source": "", "results": [], "errors": [],
        "started_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "finished_at": None, "total_articles": 0,
    })
    ws_send({"type": "status", **fetch_status})

    log_task("builder", f"采集{len(sources)}源({hours}h窗口)", "running")
    ws_send({"type": "agent_update", "agent": "builder", "status": "running", "task": f"采集{len(sources)}源({hours}h窗口)"})

    total_saved = 0

    try:
        for i, source in enumerate(sources):
            source_name = source["name"]
            fetch_status["current_source"] = source_name
            fetch_status["progress"] = i
            ws_send({"type": "progress", "index": i, "total": len(sources), "source": source_name})

            log_id = insert_fetch_log(source["id"], source_name)

            src_cfg = next((s for s in ALL_SOURCES if s["name"] == source_name), None)
            if src_cfg:
                rss_url = resolve_rss_url(src_cfg, hours=hours)
            else:
                rss_url = source.get("rss_url", "")

            try:
                if src_cfg:
                    source_with_strategy = {**source, **{
                        k: src_cfg[k] for k in ("fetch_method", "extract_method")
                        if k in src_cfg
                    }}
                else:
                    source_with_strategy = source

                fetch_result = fetch_source(source_with_strategy, rss_url, hours=hours)
                rss_total = fetch_result["rss_total"]
                filtered = fetch_result["filtered"]
                articles = fetch_result["articles"]
                fetch_err = fetch_result["error"]

                if fetch_err:
                    update_fetch_log(log_id, "error", 0, fetch_err)
                    result = {"source": source_name, "count": 0, "status": "error",
                              "error": fetch_err, "rss_total": 0, "filtered": 0}
                    fetch_status["results"].append(result)
                    fetch_status["errors"].append({"source": source_name, "error": fetch_err})
                    ws_send({"type": "source_done", **result})
                    continue

                # 先入库（不做全文补全，保证速度），标记 has_full_text
                saved = 0
                skipped = 0
                filtered_junk = 0
                for art in articles:
                    content = art.get("content", "")
                    title = art.get("title", "")

                    # 过滤垃圾数据：内容只有标题或比标题还短的不入库
                    if not content or len(content.strip()) <= len(title.strip()) + 20:
                        filtered_junk += 1
                        continue

                    has_full_text = 1 if len(content) >= 200 else 0
                    art_data = {
                        "source_id": source["id"], "title": art["title"], "url": art["url"],
                        "content_hash": art["content_hash"],
                        "content": content, "summary": art.get("summary", ""),
                        "author": art.get("author", ""), "image_url": art.get("image_url", ""),
                        "local_image": art.get("local_image", ""), "likes": 0,
                        "publish_time": art.get("publish_time", ""),
                        "source_category": source["category_group"],
                        "ai_category": "", "ai_reviewed": 0,
                        "ai_tags": None, "ai_summary": None, "has_full_text": has_full_text,
                    }
                    if insert_article(art_data):
                        saved += 1
                    else:
                        skipped += 1

                total_saved += saved
                update_fetch_log(log_id, "success", saved)
                result = {"source": source_name, "count": saved, "skipped": skipped,
                           "rss_total": rss_total, "filtered": filtered,
                           "fetched": len(articles), "status": "success"}
                fetch_status["results"].append(result)
                ws_send({"type": "source_done", **result})

            except Exception as e:
                err = str(e)
                update_fetch_log(log_id, "error", 0, err)
                result = {"source": source_name, "count": 0, "status": "error", "error": err}
                fetch_status["results"].append(result)
                fetch_status["errors"].append({"source": source_name, "error": err})
                ws_send({"type": "source_done", **result})

    finally:
        # 无论如何都重置状态，防止线程崩溃后永远卡在 running
        fetch_status.update({
            "progress": len(sources), "current_source": "采集完成",
            "running": False, "total_articles": total_saved,
            "finished_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        })
        ws_send({"type": "done", **fetch_status})
        log_task("builder", f"采集{len(sources)}源({hours}h窗口)", "done", f"新增{total_saved}篇")
        ws_send({"type": "agent_update", "agent": "builder", "status": "idle", "task": ""})

    # 采集完成后：异步补全全文（不阻塞）
    thread = threading.Thread(target=_run_supplement, daemon=True)
    thread.start()

    # 如果配置了AI，自动审核（等补全完再审核）
    # 审核改为由 supplement 完成后触发，或手动触发


def _run_review():
    fetch_status["current_source"] = "烧麦审核中..."
    fetch_status["running"] = True
    ws_send({"type": "review_start"})

    log_task("reviewer", "AI审核文章", "running")
    ws_send({"type": "agent_update", "agent": "reviewer", "status": "running", "task": "AI审核文章"})
    try:
        reviewer = Reviewer(ai_config["api_url"], ai_config["api_key"], ai_config["model"])
        conn = get_conn()
        rows = conn.execute(
            "SELECT id, title, summary, content FROM articles WHERE ai_reviewed=0 ORDER BY id DESC LIMIT 200"
        ).fetchall()
        conn.close()

        total = len(rows)
        if total == 0:
            ws_send({"type": "review_done", "count": 0})
            log_task("reviewer", "AI审核", "done", "无需审核")
            ws_send({"type": "agent_update", "agent": "reviewer", "status": "idle", "task": ""})
            return

        for i, row in enumerate(rows):
            title = row["title"]
            content = row["content"] or row["summary"] or ""
            result = reviewer.review_article(title, content)
            if result and result.get("category"):
                ai_tags_json = json.dumps(result.get("tags", []), ensure_ascii=False) if result.get("tags") else None
                update_article_review(
                    row["id"],
                    ai_category=result["category"],
                    ai_tags_json=ai_tags_json,
                    ai_summary=result.get("summary", ""),
                )
                tags_preview = ", ".join(result.get("tags", [])[:3])
                ws_send({"type": "review_progress", "index": i + 1, "total": total,
                          "title": title[:40], "category": result["category"], "tags": tags_preview})
            else:
                ws_send({"type": "review_progress", "index": i + 1, "total": total,
                          "title": title[:40], "category": "失败"})

        fetch_status["current_source"] = f"烧麦审核完成 ({total}篇)"
        ws_send({"type": "review_done", "count": total})
        log_task("reviewer", f"审核{total}篇文章", "done")
        ws_send({"type": "agent_update", "agent": "reviewer", "status": "idle", "task": ""})
    except Exception as e:
        error_msg = str(e)
        print(f"[烧麦] 审核异常: {error_msg}")
        ws_send({"type": "review_error", "error": error_msg})
        log_task("reviewer", "AI审核文章", "error", error_msg)
        ws_send({"type": "agent_update", "agent": "reviewer", "status": "error", "task": error_msg})
    finally:
        fetch_status["running"] = False


def _run_supplement():
    """采集后异步补全全文（不阻塞主采集流程）"""
    log_task("scout", "全文补全（Google News）", "running")
    ws_send({"type": "agent_update", "agent": "scout", "status": "running", "task": "全文补全中..."})

    conn = get_conn()
    rows = conn.execute(
        "SELECT id, title, content, url FROM articles WHERE has_full_text=0 ORDER BY id DESC LIMIT 100"
    ).fetchall()
    conn.close()

    if not rows:
        log_task("scout", "全文补全", "done", "无需补全")
        ws_send({"type": "agent_update", "agent": "scout", "status": "idle", "task": ""})
        return

    supplemented = 0
    for i, row in enumerate(rows):
        try:
            ws_send({"type": "agent_update", "agent": "scout", "status": "running",
                      "task": f"补全 {i+1}/{len(rows)}: {row['title'][:30]}..."})
            result = supplement_full_text(row["title"], row["content"] or "", row["url"])
            if result and result.get("content"):
                conn2 = get_conn()
                conn2.execute(
                    "UPDATE articles SET content=?, has_full_text=1 WHERE id=?",
                    (result["content"], row["id"])
                )
                conn2.commit()
                conn2.close()
                supplemented += 1
        except Exception as e:
            print(f"[Supplement] 补全失败 article#{row['id']}: {e}")

    log_task("scout", "全文补全", "done", f"补全{supplemented}/{len(rows)}篇")
    ws_send({"type": "agent_update", "agent": "scout", "status": "idle", "task": ""})

    # 补全完成后，如果配置了AI，自动触发审核
    if ai_config["api_url"] and ai_config["api_key"] and ai_config["model"]:
        _run_review()


# ========== 文章 ==========
@app.get("/api/articles/by-tag")
def list_articles_by_tag(
    tag: str = Query(...), page: int = Query(1, ge=1), per_page: int = Query(20, ge=1, le=100),
):
    """按标签查询文章"""
    return get_articles_by_tag(tag, page, per_page)


@app.get("/api/tags")
def list_tags():
    """返回所有已有标签及文章数"""
    return {"tags": get_all_tags()}


@app.get("/api/articles")
def list_articles(
    page: int = Query(1, ge=1), per_page: int = Query(20, ge=1, le=100),
    source_id: int = Query(None), category: str = Query(None), keyword: str = Query(None),
):
    return get_articles(page, per_page, source_id, category, keyword)


@app.get("/api/articles/{article_id}")
def get_article(article_id: int):
    article = get_article_by_id(article_id)
    if not article:
        raise HTTPException(404, "文章不存在")
    return article


@app.post("/api/articles/{article_id}/classify")
def manual_classify(article_id: int, data: dict):
    if data.get("category"):
        update_article_category(article_id, data["category"])
    return {"status": "ok"}


@app.post("/api/articles/review")
def review_articles():
    if not ai_config["api_url"] or not ai_config["api_key"] or not ai_config["model"]:
        raise HTTPException(400, "请先配置烧麦的API")
    if fetch_status["running"]:
        return {"status": "error", "message": "有任务正在执行"}
    thread = threading.Thread(target=_run_review, daemon=True)
    thread.start()
    return {"status": "ok"}


# ========== 统计 ==========
@app.get("/api/stats")
def get_stats():
    conn = get_conn()
    total = conn.execute("SELECT COUNT(*) FROM articles").fetchone()[0]
    reviewed = conn.execute("SELECT COUNT(*) FROM articles WHERE ai_reviewed=1").fetchone()[0]
    sources_count = conn.execute("SELECT COUNT(*) FROM sources WHERE enabled=1").fetchone()[0]
    cat_rows = conn.execute(
        "SELECT ai_category, COUNT(*) as cnt FROM articles WHERE ai_category!='' GROUP BY ai_category ORDER BY cnt DESC"
    ).fetchall()
    src_rows = conn.execute(
        "SELECT s.name, COUNT(a.id) as cnt FROM articles a JOIN sources s ON a.source_id=s.id GROUP BY s.name ORDER BY cnt DESC"
    ).fetchall()
    conn.close()
    return {
        "total_articles": total, "reviewed_articles": reviewed, "active_sources": sources_count,
        "by_category": [dict(r) for r in cat_rows], "by_source": [dict(r) for r in src_rows],
    }


# ========== Agent 调度中心 ==========
@app.get("/api/agents")
def list_agents():
    """返回所有Agent定义和当前状态"""
    return {"agents": get_agent_status()}


@app.get("/api/agents/history")
def agent_history(limit: int = Query(50, ge=1, le=200)):
    """返回任务历史日志"""
    return {"history": get_task_history(limit)}


@app.post("/api/clear")
def clear_data():
    """清空所有文章、图片、采集日志（保留源配置和AI配置）"""
    if fetch_status["running"]:
        raise HTTPException(400, "有任务正在执行，无法清空")
    clear_all_data()
    return {"status": "ok", "message": "数据已清空"}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
