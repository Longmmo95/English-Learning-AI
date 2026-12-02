# Quy trình kiểm định chấm phát âm với người học Việt Nam

**Trạng thái: kế hoạch, chưa thực hiện.** Repository hiện chưa có bộ ghi âm người học Việt Nam được gán nhãn độc lập. CI chỉ chứng minh pipeline kỹ thuật chạy được với giọng eSpeak tổng hợp; không dùng kết quả đó để kết luận độ chính xác với người học.

## 1. Mục tiêu

Đánh giá riêng ba phần:

1. **Căn chỉnh:** engine có tách đúng từ/âm vị và mốc thời gian không?
2. **Xác suất:** xác suất theo từ/âm vị có tương quan và được hiệu chuẩn với nhận xét của người chấm không?
3. **Coaching:** engine có chỉ đúng âm cần luyện, hay thường xuyên báo nhầm và hướng dẫn sai?

Không coi xác suất là điểm thi. Không đặt ngưỡng đạt/trượt trước khi có dữ liệu kiểm định.

## 2. Bộ mẫu thử tối thiểu cho pilot

- Mời khoảng 10 người học trưởng thành trình độ A1, tự nguyện và đồng ý rõ ràng cho mục đích kiểm thử.
- Dùng 12 câu ngắn lấy từ từ vựng/mẫu câu A1; mỗi người đọc mỗi câu hai lần, mục tiêu khoảng 240 bản ghi.
- Câu thử nên bao phủ âm cuối, cụm phụ âm, nguyên âm dễ nhầm và các âm tiếng Anh thường khó với người Việt, ví dụ /θ/, /ð/, /ʃ/, /tʃ/, /r/ và /z/.
- Ghi nhận thiết bị, trình duyệt, loại micro và điều kiện thu (yên tĩnh/ồn nhẹ); không suy diễn vùng miền hay thông tin cá nhân từ giọng nói.
- Thu thêm một số bản ghi có chủ đích: nói quá nhỏ, cắt đầu/cuối, im lặng và tiếng ồn nền để kiểm tra cơ chế từ chối/đề nghị ghi lại.

## 3. Nhãn tham chiếu của con người

- Hai người đánh giá độc lập từng bản ghi, không xem điểm của mô hình trước khi chấm.
- Với mỗi từ: đánh dấu phát âm chấp nhận được / cần luyện / không thể đánh giá.
- Với mỗi âm mục tiêu: đánh dấu đúng, thiếu, thay thế hoặc không thể kết luận; ghi IPA khi có thể.
- Chấp nhận biến thể giọng Anh hợp lệ. Không gắn nhãn sai chỉ vì người học không bắt chước một giọng bản xứ cụ thể.
- Bất đồng giữa hai người chấm phải được rà soát và ghi rõ; không tự động dùng kết quả mô hình làm trọng tài.

## 4. Chỉ số cần báo cáo

- Tỷ lệ căn chỉnh đúng từ, tỷ lệ thiếu/thừa từ và sai lệch mốc thời gian.
- Brier score và biểu đồ calibration cho xác suất từ/âm vị; so sánh xác suất với nhãn tham chiếu, không chỉ tính phần trăm trùng khớp.
- Precision, recall và false-positive rate của các cảnh báo âm sai/coaching.
- Tỷ lệ abstain: số bản ghi mà engine từ chối cho điểm do chất lượng kém hoặc độ tin cậy không đủ.
- Mức đồng thuận giữa hai người đánh giá và khoảng tin cậy theo từng nhóm âm.

Báo cáo riêng theo thiết bị/điều kiện thu và nhóm âm; không gộp mọi lỗi vào một con số trung bình duy nhất.

## 5. Quy tắc an toàn và riêng tư

- Chỉ thu âm khi người tham gia đồng ý; cho phép rút lại và xóa bản ghi.
- Ưu tiên chạy backend cục bộ hoặc máy chủ thử nghiệm riêng có HTTPS. Không đưa tệp âm thanh, tên thật, email hay dữ liệu nhận dạng vào GitHub, issue, pull request hoặc CI artifact công khai.
- Dùng mã mẫu ngẫu nhiên, lưu bảng liên kết danh tính riêng khỏi tệp âm thanh và xóa dữ liệu sau khi hoàn tất mục đích kiểm thử.
- Nếu chất lượng âm thanh không đạt, giữ hành vi đề nghị ghi lại/ẩn xác suất; không tự hạ ngưỡng để ép tạo kết quả.

## 6. Điều kiện trước khi quảng bá tính năng

Chỉ mô tả engine là đã được kiểm định cho người học Việt Nam sau khi có bộ mẫu đủ đa dạng, hai nhãn độc lập, chỉ số calibration/false-positive được báo cáo và các giới hạn được công bố. Nếu cảnh báo sai còn cao, chỉ hiển thị xác suất trung tính và cho phép người học nghe lại, không tự kết luận đúng/sai.

**Hiện tại:** Pronunciada 1.1.7 đã được chạy suy luận CPU Q4 trong CI với M4A tổng hợp. Việc kiểm định bằng giọng người học Việt Nam, hiệu chuẩn ngưỡng coaching và kiểm thử micro thực tế trên iPhone vẫn chưa thực hiện.
