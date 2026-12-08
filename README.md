# English Learning AI

Website học tiếng Anh độc lập cho người Việt mới bắt đầu (A1), nằm trong repository riêng `Longmmo95/English-Learning-AI`.

## URL GitHub Pages hiện có (công khai)
- Website: https://longmmo95.github.io/English-Learning-AI/
- Nhánh phát triển hiện tại: `feature/pronunciada-integration`.
- PR #1 vẫn trỏ tới `feature/interactive-flashcards`; nhánh phát triển hiện tại có các commit bổ sung so với nhánh PR; xem [GitHub Compare](https://github.com/Longmmo95/English-Learning-AI/compare/feature/interactive-flashcards...feature/pronunciada-integration) để biết chênh lệch hiện tại. Không tự rebase, đổi head PR hoặc merge.

## Trạng thái xuất bản và an toàn

- URL GitHub Pages ở trên là địa chỉ công khai, không phải bản xem riêng tư. GitHub Actions run #27 đã báo triển khai thành công từ nhánh feature ngày 18/11/2026.
- Để tránh tự động xuất bản thay đổi chưa được anh duyệt, workflow Pages hiện chỉ cho phép chạy thủ công và yêu cầu xác nhận rõ ràng trước khi deploy công khai.
- Lần cập nhật này không chạy deploy. URL công khai hiện tại giữ nguyên bản đã xuất bản trước đó cho đến khi chủ repository chủ động xác nhận một lần xuất bản mới.
- Workflow mới đóng gói manifest, icon, service worker và `audio-recording.js`; bản Pages cũ có thể chưa có đủ các tệp này.
- Workflow Pages `.github/workflows/pages-preview.yml` chỉ có trên nhánh feature; kiểm tra `main` trả 404 cho đường dẫn này. GitHub yêu cầu workflow `workflow_dispatch` phải có trên nhánh mặc định trước khi có thể chạy thủ công. Vì nguyên tắc không sửa `main`/không merge PR, lần xuất bản mới đang chờ chủ repository cho phép thêm riêng workflow triển khai tối thiểu lên `main` hoặc tự thêm file đó. Khi chạy, workflow checkout nội dung từ nhánh feature và yêu cầu xác nhận `confirm_public_publish=true`; không thay đổi mã ứng dụng trên `main`.

## CI đã xác minh mới nhất — 08/12/2026 (run #213)
- Nhánh phát triển: `feature/pronunciada-integration`, commit `7f000f7db2c2b419cf9f78c760723eff4dfa934a`.
- [Latest feature CI #213](https://github.com/Longmmo95/English-Learning-AI/actions/runs/47978118295) hoàn tất thành công **5/5 jobs**: Backend API tests, Docker build/API smoke test, Hugging Face Gradio adapter syntax, Pronunciada CPU word-level inference smoke test và Frontend syntax/integration.
- Pronunciada 1.1.7 chạy CPU Q4 qua FastAPI với tệp M4A eSpeak tổng hợp; CI xác nhận pipeline suy luận word-level hoạt động. Đây là kiểm thử tích hợp bằng giọng tổng hợp, **không** đánh giá độ chính xác trên giọng người học Việt Nam.
- Không có job thất bại trong run #213. Run #212 phát hiện một test sai kỳ vọng về chọn giọng tiếng Anh; hàm chọn giọng đã được sửa và run #213 xác nhận toàn bộ 5 jobs thành công.
- Chưa có kiểm thử end-to-end bằng micro trên iPhone thật và chưa triển khai backend HTTPS công khai.

## Tính năng hiện có
- [x] Trang tổng quan và lộ trình 12 bài học A1, gồm 114 từ vựng, 60 mẫu câu song ngữ và 12 câu hỏi ngữ pháp: chào hỏi, gia đình, công việc hằng ngày, đồ ăn & thức uống, mua sắm, địa điểm & chỉ đường, số đếm & thời gian, nhà cửa, phương tiện, thời tiết & quần áo, sở thích và sức khỏe.
- [x] Từ vựng, phiên âm IPA, mẫu câu song ngữ và đọc mẫu bằng Web Speech API.
- [x] Luyện nghe hiểu A1: nghe câu bằng giọng tiếng Anh tích hợp của trình duyệt, chọn tốc độ 0.75×/0.88×/1×, chọn nghĩa tiếng Việt, xem câu sai và luyện lại riêng các câu sai. Bộ phát chọn giọng English, theo dõi sự kiện bắt đầu/kết thúc/lỗi; không gửi âm thanh lên máy chủ hay dùng API trả phí.
- [x] Thẻ ghi nhớ: lật thẻ, lọc từ chưa nhớ, xáo trộn, đặt lại tiến độ và lưu cục bộ.
- [x] Luyện nói có chế độ dự phòng bằng nhận diện giọng nói của trình duyệt và đối chiếu văn bản (không chấm âm thanh). Khi cấu hình backend riêng, Pronunciada trả xác suất câu/từ/âm vị; giao diện có thể phát lại toàn bộ bản ghi và từng đoạn từ theo mốc thời gian engine trả về.
- [x] URL backend chỉ chấp nhận HTTPS công khai hoặc HTTP trên loopback (`localhost`, `127.0.0.1`, `[::1]`); từ chối giao thức khác, thông tin đăng nhập, query và fragment.
- [x] Bộ ghi âm chọn MIME theo khả năng trình duyệt (ưu tiên WebM/Opus, hỗ trợ MP4/M4A cho Safari và OGG), ánh xạ đúng phần mở rộng backend và từ chối MIME không nhận diện; 11 Node unit tests bao phủ lựa chọn định dạng, chọn giọng English và vòng đời phát âm thanh. Chưa kiểm thử trên iPhone thật.
- [x] Bài ôn tập từ vựng; tiến độ bài học, thời gian học và chuỗi ngày học được lưu cục bộ trên thiết bị.
- [x] Sao lưu tiến độ bằng tệp JSON và gộp tiến độ từ thiết bị khác; không cần tài khoản hoặc dịch vụ đồng bộ đám mây.
- [x] Service worker ưu tiên tải HTML/CSS/JavaScript mới từ mạng và cập nhật cache; khi mất mạng hoặc máy chủ tạm lỗi, dùng bản cache gần nhất. API không được đưa vào cache.
- [x] Mỗi bài học có một mục ngữ pháp A1, ví dụ và câu hỏi trắc nghiệm tương tác; API trả cùng dữ liệu ngữ pháp.
- [x] API FastAPI cho danh sách/chi tiết bài học và kiểm thử tự động.
- [x] Adapter API tùy chọn cho OpenPronounce 0.4.0: giữ endpoint tương thích, trả điểm tổng câu và phản hồi lỗi theo từ/âm vị.
- [x] Adapter API riêng cho Pronunciada 1.1.7: endpoint `/api/v1/pronunciation/analyze-precise` trả xác suất tổng câu, từng từ và từng âm vị; chuyển âm thanh về WAV mono 16 kHz, giới hạn file/thời lượng và không tạo điểm giả khi inference lỗi.
- [x] CI có smoke test inference CPU Q4 thật với âm thanh eSpeak tổng hợp. Test xác nhận mô hình tải và trả điểm từng từ, không thay thế kiểm định với giọng người học Việt Nam.
- [x] Phản hồi âm thanh dùng chế độ cẩn trọng; chỉ nêu âm thay thế khi confidence đạt 80%, gợi ý khẩu hình khi đạt 90%, ánh xạ các vị trí/cách cấu âm IPA phổ biến sang hướng dẫn tiếng Việt và ẩn xác suất khi engine khuyên ghi âm lại.
- [x] Giới hạn 10 yêu cầu phân tích/phút/IP trên mỗi tiến trình backend; từ chối quá giới hạn bằng HTTP 429.
- [x] Kiểm tra thời lượng media bằng `ffprobe` trước khi giải mã (timeout 5 giây, tối đa 30 giây) và kiểm tra lại waveform sau giải mã để hạn chế tệp nén dài gây tiêu thụ RAM/CPU.
- [x] Docker chạy bằng tài khoản không phải root, có health check và được build/smoke-test trong CI.
- [ ] Triển khai backend HTTPS riêng có cài Pronunciada và model weights để website công khai có thể gửi âm thanh chấm điểm.

## Giới hạn cần biết
- Phần nghe hiểu dùng Web Speech API/giọng TTS có sẵn trên thiết bị, không phải giọng ChatGPT và chất lượng phụ thuộc iOS/Safari cùng giọng English đã cài. Nếu iPhone không có tiếng, tải giọng English tại Cài đặt → Trợ năng → Nội dung được đọc → Giọng nói; chưa thể xác nhận end-to-end trên iPhone thật nếu chưa thử trực tiếp.
- Luyện nói trên trình duyệt vẫn là chế độ dự phòng, không phải chấm phát âm. API có hai engine tùy chọn: OpenPronounce 0.4.0 (điểm tổng câu) và Pronunciada 1.1.7 (xác suất câu/từ/âm vị); cần backend riêng và ffmpeg. Pronunciada dùng model ZIPA Q4 khoảng 52 MB, tải ở lần inference đầu. Các xác suất là ước lượng, cần kiểm định thêm với người học Việt Nam.
- API FastAPI chưa được triển khai lên máy chủ công khai; GitHub Pages hiện chỉ xuất bản frontend tĩnh. Có thể chạy backend miễn phí trên máy cá nhân để thử nghiệm; không giả định có dịch vụ public luôn bật miễn phí.
- Chưa có bộ ghi âm người học Việt Nam được gán nhãn độc lập; chưa thể xác nhận độ chính xác cho giọng Việt hoặc đặt ngưỡng đạt/trượt. Quy trình kiểm định dự kiến: [docs/PRONUNCIATION-VIETNAMESE-EVALUATION.md](docs/PRONUNCIATION-VIETNAMESE-EVALUATION.md).
- Giữ `openpronounce==0.4.0` (MIT) có chủ đích. PyPI phát hành 1.0.0 ngày 18/11/2026 với giấy phép AGPL-3.0 và API Python `assess()` mới; không tự nâng cấp trước khi rà soát giấy phép và chuyển đổi/kiểm thử adapter.
- Pronunciada 1.1.7 đã được nối vào API riêng, dùng `Scorer("en", precision="q4", threads=2)` trên CPU. Model ZIPA Q4 khoảng 52 MB được tải ở lần phân tích đầu tiên. Endpoint status chỉ báo package hiện diện; inference chỉ được xác nhận khi phân tích âm thanh thật thành công. CI smoke test dùng giọng eSpeak tổng hợp, không chứng minh độ chính xác trên người học Việt Nam.
- Giấy phép Pronunciada: mã nguồn Apache-2.0; gói có dữ liệu/lexicon theo các giấy phép bổ sung (CC-BY-SA-4.0, BSD-2-Clause, MIT); model ZIPA tải riêng theo CC BY 4.0. Phải giữ NOTICE/ghi công và tuân thủ giấy phép dữ liệu từ điển trước khi phân phối.
- Hugging Face ZeroGPU là tùy chọn Gradio; chỉ dùng nếu tài khoản cá nhân miễn phí đủ điều kiện và còn quota. Theo tài liệu Hugging Face hiện tại (18/11/2026), tài khoản cá nhân ở trạng thái tốt, đã xác minh email và có tuổi tài khoản trên 30 ngày có thể host tối đa 2 ZeroGPU Spaces; quota Free là 5 phút GPU/ngày. ZeroGPU chỉ hỗ trợ Gradio. Không nâng cấp PRO, không mua/nạp credits và không bật phần cứng trả phí; nếu hết quota hoặc không đủ điều kiện thì dừng, không phát sinh chi phí.
- CI kiểm tra cú pháp/tích hợp frontend, API tests, cấu hình Gradio và build/smoke-test Docker. Test backend cài thêm `httpx2` trong `requirements-dev.txt` để tránh đường tương thích cũ của Starlette TestClient.
- Rate limit trong bộ nhớ chỉ bảo vệ từng tiến trình; triển khai nhiều worker/instance cần thêm giới hạn dùng chung tại reverse proxy/API gateway. CORS không thay thế xác thực.
- Dữ liệu tiến độ đang lưu trong trình duyệt hiện tại, chưa có tài khoản hoặc đồng bộ đa thiết bị.
- Cần HTTPS và quyền micro để dùng chức năng nhận diện giọng nói. Bộ ghi âm có nhánh MP4/M4A cho trình duyệt hỗ trợ; kiểm thử đơn vị mô phỏng trình duyệt Safari, nhưng kiểm thử end-to-end trên iPhone thật vẫn còn.

## Giấy phép và ghi công

Xem [THIRD-PARTY-NOTICES.md](THIRD-PARTY-NOTICES.md) và [backend/PRONUNCIATION.md](backend/PRONUNCIATION.md) trước khi đóng gói/phân phối backend.

## Chạy backend cục bộ
```bash
cd backend
pip install -r requirements.txt
uvicorn app.main:app --reload
```

## Kiểm thử backend
```bash
cd backend
pip install -r requirements-dev.txt
python -m pytest -q
```

## Nguyên tắc phát triển
- Không chỉnh sửa website cũ `https://sansalecunglong.github.io/hoc-tieng-anh/`.
- Không triển khai dịch vụ trả phí hoặc lưu bí mật truy cập trong mã nguồn.
- Không gộp nhánh thử nghiệm vào `main` nếu chưa có xác nhận rõ ràng.
