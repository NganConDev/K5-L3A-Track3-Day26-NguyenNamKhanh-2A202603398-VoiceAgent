"""Tool (function calling) mà LLM được phép gọi.

Logic tool viết thuần Python (``search_knowledge``) để test offline; phần adapter
cho Pipecat (``knowledge_tool_schema`` + ``make_knowledge_handler``) chỉ là lớp mỏng.
"""

from __future__ import annotations

import json
from datetime import datetime, timedelta
from pathlib import Path
from typing import Any

from loguru import logger

from .config import PROJECT_ROOT, AgentConfig
from .knowledge import KnowledgeBase

SEARCH_KNOWLEDGE = "search_knowledge"
GET_SCHEDULE = "get_schedule"
DEFAULT_SCHEDULE_PATH = PROJECT_ROOT / "knowledge" / "schedule.json"


def search_knowledge(kb: KnowledgeBase, cfg: AgentConfig, query: str) -> dict[str, Any]:
    """Kết quả trả cho LLM. Luôn có ``found``; khi found=false không có dữ liệu để bịa."""
    query = (query or "").strip()
    if not query:
        return {"found": False, "reason": "empty_query", "results": []}
    hits = kb.search(query, top_k=cfg.kb_top_k, min_score=cfg.kb_min_score)
    return {
        "found": bool(hits),
        "query": query,
        "results": [h.as_dict() for h in hits],
    }


def knowledge_tool_schema():
    from pipecat.adapters.llm.schemas.function_schema import FunctionSchema

    return FunctionSchema(
        name=SEARCH_KNOWLEDGE,
        description=(
            "Tìm câu trả lời trong tài liệu nội bộ. Gọi tool này cho mọi câu hỏi kiến thức "
            "trước khi trả lời."
        ),
        properties={
            "query": {
                "type": "string",
                "description": "Câu hỏi của người dùng, viết lại ngắn gọn, đủ từ khoá.",
            }
        },
        required=["query"],
    )


def make_knowledge_handler(kb: KnowledgeBase, cfg: AgentConfig):
    async def handler(params) -> None:
        query = str(params.arguments.get("query", ""))
        result = search_knowledge(kb, cfg, query)
        logger.info(
            "tool={} query={!r} found={} top_score={}",
            SEARCH_KNOWLEDGE,
            query,
            result["found"],
            result["results"][0]["score"] if result["results"] else None,
        )
        await params.result_callback(result)

    return handler


def _resolve_schedule_date(raw_date: str) -> str:
    cleaned = (raw_date or "").strip().lower()
    today = datetime.now().date()
    if not cleaned or cleaned in {"today", "hom nay", "hôm nay"}:
        return today.isoformat()
    if cleaned in {"tomorrow", "ngay mai", "ngày mai"}:
        return (today + timedelta(days=1)).isoformat()
    return (raw_date or "").strip()


def get_schedule(
    date: str = "today", schedule_path: Path = DEFAULT_SCHEDULE_PATH
) -> dict[str, Any]:
    """Đọc lịch học vụ theo ngày (YYYY-MM-DD, 'today', 'tomorrow') từ file JSON."""
    resolved = _resolve_schedule_date(date)
    if not schedule_path.is_file():
        return {"found": False, "date": resolved, "events": []}
    try:
        data = json.loads(schedule_path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return {"found": False, "date": resolved, "events": []}
    if not isinstance(data, dict):
        return {"found": False, "date": resolved, "events": []}
    events = data.get(resolved, [])
    if not isinstance(events, list):
        events = []
    return {"found": bool(events), "date": resolved, "events": events}


def schedule_tool_schema():
    from pipecat.adapters.llm.schemas.function_schema import FunctionSchema

    return FunctionSchema(
        name=GET_SCHEDULE,
        description=(
            "Tra cứu lịch học vụ, hạn nộp hồ sơ hoặc lịch làm việc theo ngày "
            "(định dạng YYYY-MM-DD, hoặc 'today', 'tomorrow')."
        ),
        properties={
            "date": {
                "type": "string",
                "description": "Ngày cần tra cứu: YYYY-MM-DD, 'today' hoặc 'tomorrow'.",
            }
        },
        required=["date"],
    )


def make_schedule_handler(schedule_path: Path = DEFAULT_SCHEDULE_PATH):
    async def handler(params) -> None:
        date = str(params.arguments.get("date", "today"))
        result = get_schedule(date=date, schedule_path=schedule_path)
        logger.info(
            "tool={} date={!r} resolved={} found={} count={}",
            GET_SCHEDULE,
            date,
            result["date"],
            result["found"],
            len(result["events"]),
        )
        await params.result_callback(result)

    return handler
