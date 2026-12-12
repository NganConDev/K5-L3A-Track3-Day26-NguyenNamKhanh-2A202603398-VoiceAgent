"""Unit & integration tests cho Bonus B: tool thứ hai `get_schedule`."""

from __future__ import annotations

from datetime import datetime, timedelta

from voice_agent.config import load_config
from voice_agent.knowledge import KnowledgeBase
from voice_agent.prompts import build_system_prompt
from voice_agent.services import build_llm
from voice_agent.tools import (
    GET_SCHEDULE,
    SEARCH_KNOWLEDGE,
    get_schedule,
    make_knowledge_handler,
    make_schedule_handler,
    schedule_tool_schema,
)


def test_get_schedule_reads_events_and_handles_missing(tmp_path):
    schedule_file = tmp_path / "schedule.json"
    today = datetime.now().date().isoformat()
    tomorrow = (datetime.now().date() + timedelta(days=1)).isoformat()
    schedule_file.write_text(
        (
            f'{{"{today}": [{{"time": "08:00", "title": "Họp đầu kỳ", "location": "A101"}}], '
            f'"{tomorrow}": [{{"time": "09:00", "title": "Mở đăng ký", "location": "Online"}}]}}'
        ),
        encoding="utf-8",
    )

    res_today = get_schedule("today", schedule_path=schedule_file)
    assert res_today["found"] is True
    assert res_today["date"] == today
    assert res_today["events"][0]["title"] == "Họp đầu kỳ"

    res_tomorrow = get_schedule("ngày mai", schedule_path=schedule_file)
    assert res_tomorrow["found"] is True
    assert res_tomorrow["date"] == tomorrow

    res_empty = get_schedule("2099-01-01", schedule_path=schedule_file)
    assert res_empty == {"found": False, "date": "2099-01-01", "events": []}


def test_get_schedule_handles_missing_or_invalid_json(tmp_path):
    missing = tmp_path / "missing.json"
    assert get_schedule("2026-12-13", schedule_path=missing)["found"] is False

    broken = tmp_path / "broken.json"
    broken.write_text("{not-json", encoding="utf-8")
    assert get_schedule("2026-12-13", schedule_path=broken)["found"] is False


async def test_both_tools_register_and_execute_with_llm(base_env, tmp_path):
    cfg = load_config(base_env)
    prompt = build_system_prompt(cfg)
    assert SEARCH_KNOWLEDGE in prompt
    assert GET_SCHEDULE in prompt

    llm = build_llm(cfg, prompt)
    kb = KnowledgeBase.from_file(cfg.knowledge_path)
    schedule_file = tmp_path / "schedule.json"
    schedule_file.write_text(
        '{"2026-12-13": [{"time": "14:00", "title": "Tư vấn tín chỉ", "location": "A102"}]}',
        encoding="utf-8",
    )

    llm.register_function(SEARCH_KNOWLEDGE, make_knowledge_handler(kb, cfg))
    llm.register_function(GET_SCHEDULE, make_schedule_handler(schedule_file))
    assert llm.has_function(SEARCH_KNOWLEDGE)
    assert llm.has_function(GET_SCHEDULE)
    assert schedule_tool_schema().name == GET_SCHEDULE

    captured = {}

    class Params:
        arguments = {"date": "2026-12-13"}

        @staticmethod
        async def result_callback(result):
            captured.update(result)

    await make_schedule_handler(schedule_file)(Params())
    assert captured["found"] is True
    assert captured["events"][0]["location"] == "A102"
