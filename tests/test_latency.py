"""Unit & integration tests cho Bonus C: LatencyObserver và `voice-agent latency`."""

from __future__ import annotations

import asyncio
import json
import subprocess
import sys

from pipecat.frames.frames import BotStartedSpeakingFrame, UserStoppedSpeakingFrame
from pipecat.observers.base_observer import FramePushed

from voice_agent.latency import LatencyObserver, summarize_latency_files
from voice_agent.transcript import TranscriptLogger, read_transcript

from .conftest import ROOT


async def test_latency_observer_records_turn_and_ignores_extra_bot_frames(tmp_path):
    transcript = TranscriptLogger("test01", log_dir=tmp_path)
    observer = LatencyObserver(transcript)
    assert observer.observe_every_push is False

    def push(frame):
        return FramePushed(
            source=None, destination=None, frame=frame, direction=None, timestamp=0
        )

    # BotStartedSpeakingFrame trước khi user nói xong -> bỏ qua.
    await observer.on_push_frame(push(BotStartedSpeakingFrame()))
    assert not transcript.path.exists()

    # Lượt hợp lệ: UserStoppedSpeakingFrame -> chờ ngắn -> BotStartedSpeakingFrame.
    await observer.on_push_frame(push(UserStoppedSpeakingFrame()))
    await asyncio.sleep(0.05)
    await observer.on_push_frame(push(BotStartedSpeakingFrame()))
    # BotStartedSpeakingFrame thứ hai liên tiếp không được ghi trùng.
    await observer.on_push_frame(push(BotStartedSpeakingFrame()))

    records = read_transcript(transcript.path)
    assert len(records) == 1
    assert records[0]["type"] == "latency"
    assert records[0]["latency_s"] >= 0.04


def test_summarize_latency_files_handles_valid_and_invalid_data(tmp_path):
    valid = tmp_path / "transcript-ok.jsonl"
    valid.write_text(
        "\n".join(
            [
                json.dumps({"role": "user", "text": "xin chao"}),
                json.dumps({"type": "latency", "latency_s": 1.0}),
                json.dumps({"type": "latency", "latency_s": 2.0}),
                json.dumps({"type": "latency", "latency_s": 3.0}),
                json.dumps({"type": "latency", "latency_s": 10.0}),
                "{not-json",
                json.dumps({"type": "latency", "latency_s": -1.0}),
                json.dumps({"type": "latency", "latency_s": True}),
                json.dumps({"type": "latency", "latency_s": "bad"}),
            ]
        )
        + "\n",
        encoding="utf-8",
    )
    empty = tmp_path / "empty.jsonl"
    empty.write_text("", encoding="utf-8")
    missing = tmp_path / "does-not-exist.jsonl"

    summary = summarize_latency_files([valid, empty, missing])
    assert summary.files_read == 2
    assert summary.missing_files == [str(missing)]
    assert summary.invalid_lines == 4
    assert summary.count == 4
    assert summary.mean_s == 4.0
    assert summary.p90_s == 10.0


def test_cli_latency_command_valid_and_empty(tmp_path):
    log_file = tmp_path / "transcript-cli.jsonl"
    log_file.write_text(
        "\n".join(
            [
                json.dumps({"type": "latency", "latency_s": 1.5}),
                json.dumps({"type": "latency", "latency_s": 2.5}),
            ]
        )
        + "\n",
        encoding="utf-8",
    )
    ok_proc = subprocess.run(
        [sys.executable, "-m", "voice_agent.cli", "latency", str(log_file)],
        cwd=ROOT,
        capture_output=True,
        text=True,
    )
    assert ok_proc.returncode == 0
    assert "Trung bình: 2.000s" in ok_proc.stdout
    assert "p90: 2.500s" in ok_proc.stdout

    missing_proc = subprocess.run(
        [sys.executable, "-m", "voice_agent.cli", "latency", str(tmp_path / "missing.jsonl")],
        cwd=ROOT,
        capture_output=True,
        text=True,
    )
    assert missing_proc.returncode == 1
