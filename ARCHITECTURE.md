# Voice Agent Architecture Record

Team cập nhật tài liệu này cùng source. Ghi quyết định kiểm chứng được (số liệu, file, lệnh),
không ghi API key. `voice-agent submission-check` fail nếu còn chữ `TODO`.

> 👀 Xem bài mẫu đã điền đầy đủ, có sơ đồ và biểu đồ: [`ARCHITECTURE.example.md`](docs/examples/ARCHITECTURE.example.md)

## 1. System overview

Mô tả luồng từ âm thanh người dùng đến âm thanh trả lời, gồm transport, VAD, STT, LLM, tool,
TTS và nơi ghi transcript. Sửa sơ đồ nếu bạn thay đổi pipeline.

```text
Mic ─► WebRTC ─► VAD ─► STT ─► LLM ◄──► search_knowledge / get_schedule
                                │
Loa ◄── WebRTC ◄──────── TTS ◄──┘   (LatencyObserver ghi latency_s vào transcript JSONL)
```

**Domain:** Hỏi đáp Sổ tay sinh viên & Quy chế học vụ (đăng ký tín chỉ, rút/đổi môn, học phí, học bổng, cảnh báo học vụ, bảo lưu, học lại/cải thiện, chuyên cần/hoãn thi/phúc khảo, thực tập, chuẩn ngoại ngữ, tốt nghiệp, thẻ sinh viên, ký túc xá, bảng điểm, điểm rèn luyện, hỗ trợ IT/LMS).
**Người dùng mục tiêu:** Sinh viên đại học cần tra cứu nhanh quy định học vụ và thủ tục hành chính bằng giọng nói.
**Phạm vi:** Chỉ trả lời 18 chủ đề trong `knowledge/faq.md`; các câu hỏi ngoài phạm vi sẽ từ chối lịch sự và gợi ý hỏi chủ đề khác.

## 2. Thành phần và cấu hình chốt

| Thành phần | Provider / model | Tham số chính | Lý do chọn |
| --- | --- | --- | --- |
| STT | OpenAI `gpt-4o-transcribe` | `AGENT_LANGUAGE=vi` | Nhận dạng tiếng Việt tự nhiên và từ khóa tiếng Anh (GPA, IELTS, LMS) khá tốt |
| LLM | OpenAI `gpt-4.1-mini` | `temperature=0.2`, `max_tokens=150` | Trả lời ngắn gọn dưới 3 câu, temperature thấp giúp bám sát tài liệu |
| TTS | OpenAI `gpt-realtime-2.1-mini` | `voice=marin`, `speed=1.1` | Giọng tiếng Việt rõ ràng; tốc độ 1.1 rút ngắn thời gian phát mà vẫn dễ nghe |
| VAD / turn-taking | Silero VAD | `stop_secs=0.6`, `confidence=0.7`, `ALLOW_INTERRUPTIONS=true` | 0.6s cân bằng giữa độ trễ và tránh cắt lời khi người dùng ngập ngừng |
| Knowledge base | `knowledge/faq.md` (18 mục, Sổ tay sinh viên) | `KB_TOP_K=3`, `KB_MIN_SCORE=0.2` | Đạt 100% (18/18) trên `voice-agent eval` |

## 3. Grounding và an toàn

- System prompt trong `src/voice_agent/prompts.py` (`build_system_prompt`) bắt buộc agent trả lời bằng tiếng Việt (`AGENT_LANGUAGE=vi`), tối đa 3 câu ngắn, không dùng markdown/emoji/bảng/danh sách dài để đọc TTS tự nhiên.
- Mọi câu hỏi về kiến thức đều phải gọi tool `search_knowledge(query)` trước khi trả lời và chỉ sử dụng nội dung từ `results`; không tự suy diễn hoặc bịa thông tin.
- Khi `search_knowledge` trả về `found=false` (không có mục nào đạt `score >= KB_MIN_SCORE`), agent trả lời theo mẫu `"Xin lỗi, mình chưa có thông tin này trong tài liệu."` và gợi ý người dùng hỏi chủ đề khác.
- Chỉ các câu chào hỏi, cảm ơn, tạm biệt mới được trả lời tự nhiên mà không cần gọi tool.
- Transcript trong `logs/transcript-*.jsonl` chỉ lưu văn bản hội thoại theo lượt (không lưu audio thô, không lưu API key); thông tin cá nhân cần được xóa trước khi trích dẫn vào báo cáo.

## 4. Thí nghiệm tuning

Đo latency = từ lúc ngừng nói đến lúc nghe tiếng đầu tiên của bot (bấm giờ hoặc đọc TTFB
trong log). Mỗi cấu hình hỏi cùng ≥ 5 câu.

| # | Thay đổi so với baseline | Latency TB (s) | Số lần bị cắt lời | Đúng / tổng | Nhận xét |
| --- | --- | ---: | ---: | ---: | --- |
| 0 | Baseline (`.env.example`, `VAD=0.2s`, `max_tokens=300`, `speed=1.0`) | 3.37 | 2 | 4/5 | Nhanh nhưng VAD 0.2s dễ bắt nhiễu nền; 1 lỗi STT ("mứt" thay vì "mất") |
| 1 | `VAD_STOP_SECS=0.6` | 3.95 | 0 | 4/5 | Không bị cắt lời; 1 câu STT nhận nhầm sang tiếng Lào nên bot từ chối an toàn |
| 2 | `VAD=0.6s`, `temperature=0.2`, `max_tokens=150`, `TTS_SPEED=1.1` | 3.81 | 0 | 5/5 | Ổn định, câu trả lời súc tích, đọc nhanh hơn 10% vẫn rõ tiếng |
| 3 | `VAD=0.8s`, `temperature=0.2`, `max_tokens=150`, `TTS_SPEED=1.0` | 4.43 | 0 | 5/5 | Chính xác 5/5 nhưng độ trễ chờ VAD + TTS tăng thêm ~0.6s |

Kết luận cấu hình chốt và trade-off: Chọn cấu hình **#2** (`VAD_STOP_SECS=0.6`, `LLM_TEMPERATURE=0.2`, `LLM_MAX_TOKENS=150`, `TTS_SPEED=1.1`). Đánh đổi +0.44s chờ VAD so với baseline (0.2s) để loại bỏ hoàn toàn hiện tượng cắt lời/bắt nhiễu, đồng thời giảm `max_tokens=150` và tăng `TTS_SPEED=1.1` giúp câu trả lời ngắn và phản hồi nhanh hơn so với cấu hình #3.

## 5. Failure policy

| Tình huống | Hành vi mong muốn | Đã kiểm tra? |
| --- | --- | --- |
| Câu hỏi ngoài tài liệu | Từ chối lịch sự, gợi ý chủ đề khác | Đã kiểm tra: hỏi giá vé máy bay -> bot từ chối và gợi ý hỏi về học vụ |
| STT nghe sai / câu mơ hồ | Hỏi lại một câu ngắn hoặc từ chối an toàn | Đã kiểm tra: khi STT nghe nhầm ("mứt", tiếng Lào) -> bot không bịa, từ chối lịch sự |
| Người dùng ngắt lời | Dừng phát âm thanh ngay và nghe câu mới (`ALLOW_INTERRUPTIONS=true`) | Đã kiểm tra trong phiên #0 (`interrupted: true` trong transcript) |
| Provider lỗi 401/429/timeout | `voice-agent check --online` báo trước khi chạy; UI báo lỗi rõ | Đã kiểm tra thực tế lỗi 401 (`key bị từ chối`) và `credit_balance_exhausted` |
| Người dùng im lặng lâu | Chờ người dùng nói, không tự bịa hội thoại | Đã kiểm tra trong các phiên thử nghiệm khi tắt mic |

## 6. Reproducibility

- Python 3.13 · `pipecat-ai` 1.18.0 (`onnxruntime` 1.23.2 trên macOS x86_64) · macOS 13.7.5 (Intel x86_64) · Chạy local qua `voice-agent run` (`http://localhost:7860/client`).

## 7. Mở rộng nâng cao (Bonus B & C)

- **Bonus C — Đo latency tự động (`src/voice_agent/latency.py`, `transcript.py`, `cli.py`, `bot.py`):**
  - `LatencyObserver(BaseObserver)` theo dõi `UserStoppedSpeakingFrame` và `BotStartedSpeakingFrame` (với `observe_every_push=False`), tính độ trễ từng lượt bằng `time.monotonic()` và ghi bản ghi `{"type": "latency", "user_stopped_ts", "bot_started_ts", "latency_s"}` vào `logs/transcript-*.jsonl`.
  - Lệnh `voice-agent latency <paths...>` đọc các file JSONL, bỏ qua dòng lỗi/thiếu dữ liệu một cách an toàn và in số lượt, giá trị trung bình (`mean`) và `p90`.
- **Bonus B — Tool thứ hai `get_schedule(date)` (`src/voice_agent/tools.py`, `knowledge/schedule.json`, `prompts.py`, `bot.py`):**
  - `get_schedule(date, schedule_path)` đọc dữ liệu lịch học vụ từ `knowledge/schedule.json`, hỗ trợ `"today"`, `"tomorrow"` và `YYYY-MM-DD`.
  - System prompt phân tách rõ: câu hỏi quy định chung gọi `search_knowledge`, câu hỏi lịch/sự kiện theo ngày gọi `get_schedule`; vẫn giữ nguyên quy tắc từ chối khi `found=false`.
