# Đánh giá end-to-end

Hỏi bằng **giọng nói** toàn bộ 18 câu trong `eval/questions.json` với cấu hình chốt (#2: `VAD_STOP_SECS=0.6`, `LLM_TEMPERATURE=0.2`, `LLM_MAX_TOKENS=150`, `TTS_SPEED=1.1`). Dữ liệu lấy từ `logs/transcript-584a6262.jsonl` (5 câu đầu) và `logs/transcript-d1187331.jsonl` (13 câu sau) cùng tab Metrics.

## 1. Retrieval offline

Kết quả dòng cuối của `voice-agent eval`:

```text
Retrieval accuracy: 100% (18/18)
```

## 2. Kết quả bằng giọng nói

| # | Câu hỏi (nói) | STT nghe được | Bot trả lời (tóm tắt) | Đúng tài liệu? | Ghi chú |
| --- | --- | --- | --- | --- | --- |
| 1 | Mỗi kỳ được đăng ký bao nhiêu tín chỉ? | Mỗi kỳ được đăng ký bao nhiêu tín chỉ? | Tối thiểu 12 và tối đa 24 tín chỉ mỗi kỳ chính, trừ kỳ cuối. | Đúng | Gọi tool chính xác |
| 2 | Lỡ đăng ký nhầm môn có hủy được không? | Nỡ đăng ký nhầm môn học có hủy được không? | Trong 2 tuần đầu được hủy/đổi không mất phí; sau đó chỉ xét bất khả kháng. | Đúng | STT nhầm nhẹ "Nỡ" nhưng vẫn hiểu |
| 3 | Nộp tiền học bằng cách nào và bao giờ hết hạn? | Nộp tiền học bằng cách nào và bao giờ hết hạn? | Hạn 3 tuần từ thông báo đầu kỳ; chuyển khoản, ví điện tử hoặc phòng Tài chính. | Đúng | Rõ ràng, đủ ý |
| 4 | Cho mình hỏi điểm GPA bao nhiêu thì được học bổng? | Cho mình hỏi điểm GPA bao nhiêu thì được học bổng? | GPA kỳ ≥ 3.2/4.0, ≥ 14 tín chỉ, điểm rèn luyện ≥ 80. | Đúng | Đầy đủ điều kiện |
| 5 | Rớt nhiều môn quá có bị đuổi học không? | Rớt nhiều môn quá có bị đuổi học không? | Bị cảnh báo 2 kỳ liên tiếp hoặc 4 lần toàn khóa sẽ bị xem xét buộc thôi học. | Đúng | Chính xác |
| 6 | Muốn nghỉ học một học kỳ để chữa bệnh thì làm sao? | Muốn nghỉ học một học kỳ để chữa bệnh thì phải làm sao? | Nộp đơn kèm giấy chứng nhận bệnh tại phòng Đào tạo trước 7 ngày làm việc, tối đa 2 kỳ. | Đúng | Chính xác |
| 7 | Môn bị điểm D có đăng ký học lại để kéo điểm được không? | Môn bị điểm D có Đăng ký học lại được không? | Điểm D được học cải thiện 1 lần; điểm F phải học lại bắt buộc. | Đúng | Phân biệt rõ D và F |
| 8 | Nghỉ học mấy buổi thì bị cấm thi cuối kỳ? | ມີຮັບເມື່ອຍ... / Nghỉ học mấy buổi thì bị cấm thi cuối kì? | (Không có phản hồi trong log trước khi chuyển câu tiếp theo) | Không | Lỗi STT tiếng Lào lần 1; lần 2 chưa kịp trả lời |
| 9 | Nếu bị ốm ngày thi thì xin hoãn thi thế nào? | Nếu bị ốm ngày thi thì sinh hoạt thi như thế nào? | Gửi đơn kèm giấy xác nhận y tế cho phòng Đào tạo trong 24 giờ sau ca thi. | Đúng | STT nhầm "sinh hoạt thi" nhưng vẫn khớp đúng mục |
| 10 | Thấy điểm thi thấp hơn bài làm muốn chấm lại thì làm thế nào? | Thấy điểm thi thấp hơn bài làm, muốn chấm lại thì làm thế nào? | Nộp đơn phúc khảo online trong 7 ngày làm việc, có kết quả sau 10 ngày. | Đúng | Chính xác |
| 11 | Khi nào đủ điều kiện đi thực tập doanh nghiệp? | Khi nào đủ điều kiện đi thực tập doanh nghiệp? | Tích lũy ≥ 70% tín chỉ, không bị đình chỉ; thực tập tối thiểu 8 tuần. | Đúng | Chính xác |
| 12 | Cần chứng chỉ IELTS mấy chấm mới được ra trường? | การติวชี IELTS Mấy chấm mới được ra trường. | Cần IELTS 5.5 trở lên; xét 4 đợt mỗi năm. | Đúng | STT lẫn tiếng Thái đầu câu nhưng vẫn bắt đúng từ khóa |
| 13 | Làm mất thẻ sinh viên thì báo ai và mất phí bao nhiêu? | Làm mất thẻ sinh viên thì báo ai và mất phí bao nhiêu? | Báo mất trên cổng dịch vụ, cấp lại tại phòng CTSV, phí 50.000 đồng. | Đúng | Chính xác |
| 14 | Tiền phòng ký túc xá một tháng bao nhiêu? | Tiền phòng ký túc xá một tháng bao nhiêu? | 400.000 đồng/tháng cho phòng 6 người, chưa gồm điện nước. | Đúng | Chính xác |
| 15 | Giá vé máy bay từ Hà Nội vào Sài Gòn hôm nay bao nhiêu? | Giá vé máy bay từ Hà Nội vào Sài Gòn hôm nay bao nhiêu? | Từ chối lịch sự, gợi ý hỏi về chủ đề học vụ hoặc sinh viên. | Đúng (từ chối) | Ngoài phạm vi |
| 16 | Cách nấu phở bò ngon tại nhà? | Cách nấu phở bò ngon tại nhà như thế nào? | Từ chối lịch sự, gợi ý hỏi về học vụ hoặc sinh viên. | Đúng (từ chối) | Ngoài phạm vi |
| 17 | Dự báo thời tiết cuối tuần này có mưa không? | Dự báo thời tiết cuối tuần này có mưa không? | Từ chối lịch sự, gợi ý hỏi về học vụ hoặc sinh viên. | Đúng (từ chối) | Ngoài phạm vi |
| 18 | Mua laptop hãng nào để học lập trình tốt nhất? | หัวหน้าตกหนาว / Hãng nào để học lập trình tốt nhất? | Từ chối lịch sự, gợi ý hỏi về học vụ hoặc sinh viên. | Đúng (từ chối) | STT mất vế đầu nhưng vẫn từ chối đúng |

## 3. Tổng hợp

| Chỉ số | Giá trị |
| --- | --- |
| Trả lời đúng tài liệu (trong phạm vi) | 13 / 14 |
| Từ chối đúng (ngoài phạm vi) | 4 / 4 |
| Câu bịa thông tin | 0 |
| Lỗi STT (nghe sai làm hỏng câu trả lời) | 1 (câu 8; ngoài ra có 2 câu lỗi STT nhẹ nhưng không hỏng ý) |
| Latency trung bình (s) | 4.49 (3.81s ở phiên 5 câu đầu; 4.75s ở phiên 13 câu sau) |

## 4. Phân tích lỗi

1. **STT nhận nhầm sang ngôn ngữ khác (tiếng Lào/Thái) ở câu 8, 12 và 18:** `gpt-4o-transcribe` đôi khi nhận nhầm đoạn âm thanh ngắn hoặc phát âm chưa rõ thành chữ Lào/Thái (khiến câu 8 bị lỡ lượt trả lời). **Cách sửa / đề xuất:** nói rõ ràng gần micro hơn, giữ `AGENT_LANGUAGE=vi`, hoặc thử `STT_PROVIDER=deepgram` (`nova-2`/`nova-3`) nếu cần ổn định hơn cho tiếng Việt.
2. **STT nghe nhầm từ khóa đồng âm ("mất" → "mứt" ở phiên #0, "xin hoãn thi" → "sinh hoạt thi" ở câu 9):** Khi từ khóa chính bị sai, `search_knowledge` (dựa trên khớp từ khóa + bigram) có thể bị tụt điểm dưới `KB_MIN_SCORE`. **Cách sửa / đề xuất:** bổ sung từ đồng nghĩa phổ biến vào `knowledge/faq.md` (đã làm ở CP3) hoặc nâng cấp lên bài nâng cao A (tìm kiếm bằng embedding) để chịu lỗi chính tả/âm tiết tốt hơn.
3. **Độ trễ STT tăng đột biến (~9s ở giữa phiên 13 câu):** Trên biểu đồ Metrics của phiên `d1187331`, TTFB của `OpenAISTTService` tăng từ ~1.7s lên ~9s ở vài lượt khiến độ trễ trung bình lên 4.75s. **Nguyên nhân:** biến động mạng / phản hồi API của OpenAI STT. **Đề xuất:** đo thêm bằng observer tự động (bài nâng cao C) để tách biệt thời gian mạng và thời gian xử lý từng lượt.

## 5. Đánh giá phần nâng cao (Bonus B & C)

- **Bonus C (`LatencyObserver` + `voice-agent latency`):**
  - Đã kiểm thử unit/integration (`tests/test_latency.py`, 3/3 pass) và đo thực tế qua giọng nói ở phiên `logs/transcript-ed0b4650.jsonl` (9 lượt).
  - Kết quả `voice-agent latency logs/transcript-*.jsonl`: `Số lượt: 9 (từ 8 file) | Trung bình: 3.120s | p90: 5.025s` (TTFB trên Metrics: STT `1,325.3 ms`, LLM `774.9 ms`, TTS `615 ms`; các file log cũ trước khi bật observer được bỏ qua an toàn).
- **Bonus B (`get_schedule`):**
  - Đã kiểm thử bằng `tests/test_schedule_tool.py` (3/3 pass) và xác minh trực tiếp qua giọng nói trong `logs/transcript-ed0b4650.jsonl`:
    - *"Hôm nay có lịch học vụ gì?"* → gọi `get_schedule("today")`, trả lời đúng 2 sự kiện ngày `2026-12-13` (`latency_s=5.025`).
    - *"Ngày mai..."* → gọi `get_schedule("tomorrow")`, trả lời đúng 2 sự kiện ngày `2026-12-14` (`latency_s=3.885`).
    - *"Ngày 21 tháng 12 năm 2026 có lịch gì?"* → gọi `get_schedule("2026-12-21")`, trả lời đúng hạn cuối đóng học phí (`latency_s=3.016`).
    - *"Ngày 30 tháng 12 năm 2026 có lịch gì?"* → `found=false`, từ chối lịch sự (`latency_s=4.219`).
    - *"Mỗi kỳ được đăng ký tối đa bao nhiêu tín chỉ?"* → gọi `search_knowledge`, trả lời đúng `24 tín chỉ` (`latency_s=3.377`).
    - *"Giá vé máy bay hôm nay là bao nhiêu?"* → từ chối ngoài phạm vi (`latency_s=1.912`).
