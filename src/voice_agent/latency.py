"""Observer đo độ trễ tự động (UserStoppedSpeakingFrame -> BotStartedSpeakingFrame) và thống kê."""

from __future__ import annotations

import json
import math
import time
from dataclasses import dataclass
from pathlib import Path

from pipecat.frames.frames import BotStartedSpeakingFrame, UserStoppedSpeakingFrame
from pipecat.observers.base_observer import BaseObserver, FramePushed

from .transcript import TranscriptLogger


@dataclass(frozen=True)
class LatencySummary:
    files_read: int
    missing_files: list[str]
    invalid_lines: int
    samples: list[float]

    @property
    def count(self) -> int:
        return len(self.samples)

    @property
    def mean_s(self) -> float:
        return sum(self.samples) / len(self.samples)

    @property
    def p90_s(self) -> float:
        ordered = sorted(self.samples)
        idx = min(len(ordered) - 1, max(0, math.ceil(0.9 * len(ordered)) - 1))
        return ordered[idx]


def summarize_latency_files(paths: list[Path]) -> LatencySummary:
    """Đọc các file transcript JSONL, bỏ qua dòng lỗi và trích xuất ``latency_s`` hợp lệ."""
    samples: list[float] = []
    missing: list[str] = []
    files_read = 0
    invalid_lines = 0

    for path in paths:
        if not path.is_file():
            missing.append(str(path))
            continue
        files_read += 1
        for raw in path.read_text(encoding="utf-8", errors="replace").splitlines():
            line = raw.strip()
            if not line:
                continue
            try:
                record = json.loads(line)
            except json.JSONDecodeError:
                invalid_lines += 1
                continue
            if not isinstance(record, dict):
                invalid_lines += 1
                continue
            if record.get("type") != "latency" and "latency_s" not in record:
                continue
            val = record.get("latency_s")
            if isinstance(val, bool) or not isinstance(val, (int, float)):
                invalid_lines += 1
                continue
            if not math.isfinite(val) or val < 0:
                invalid_lines += 1
                continue
            samples.append(float(val))

    return LatencySummary(
        files_read=files_read,
        missing_files=missing,
        invalid_lines=invalid_lines,
        samples=samples,
    )


class LatencyObserver(BaseObserver):
    """Ghi latency từ lúc người dùng ngừng nói đến lúc bot bắt đầu phát tiếng."""

    def __init__(self, transcript: TranscriptLogger, **kwargs):
        super().__init__(observe_every_push=False, **kwargs)
        self._transcript = transcript
        self._user_stopped_mono: float | None = None
        self._user_stopped_wall: float | None = None

    async def on_push_frame(self, data: FramePushed) -> None:
        frame = data.frame
        if isinstance(frame, UserStoppedSpeakingFrame):
            self._user_stopped_mono = time.monotonic()
            self._user_stopped_wall = time.time()
        elif isinstance(frame, BotStartedSpeakingFrame) and self._user_stopped_mono is not None:
            now_mono = time.monotonic()
            now_wall = time.time()
            latency_s = round(max(0.0, now_mono - self._user_stopped_mono), 3)
            user_ts = round(self._user_stopped_wall or now_wall, 3)
            self._transcript.write_latency(
                latency_s=latency_s,
                user_stopped_ts=user_ts,
                bot_started_ts=round(now_wall, 3),
            )
            self._user_stopped_mono = None
            self._user_stopped_wall = None
