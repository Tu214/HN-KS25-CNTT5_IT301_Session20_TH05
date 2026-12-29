# Phân tích và thiết kế: sao kê BIDV

## 1. Input / Output

| Chức năng | Dữ liệu nhập | Kết quả khi hợp lệ | Bẫy và xử lý |
|---|---|---|---|
| 1. Xem sao kê | Không có | In toàn bộ giao dịch theo ngày | Sổ rỗng: không có dòng giao dịch |
| 2. Thêm giao dịch | Ngày, số tiền nguyên khác 0 trong [-500.000.000, 500.000.000], nội dung 1-30 ký tự | Thêm tuple và ngày song song; in mã mới và vị trí từ 0 | Ngày sai: Ngày phải có dạng YYYY-MM-DD; số tiền sai: Số tiền phải là số nguyên khác 0, từ -500000000 đến 500000000; nội dung sai: Nội dung phải có từ 1 đến 30 ký tự. Không thêm và không tăng mã |
| 3. Tra khoảng ngày | Ngày bắt đầu, ngày kết thúc | In các giao dịch trong khoảng đóng và tổng số, tiền vào, tiền ra | Ngày ngược: Khoảng ngày không hợp lệ: <từ> - <đến>; khoảng trống hoặc sổ rỗng: Có 0 giao dịch, tiền vào 0đ, tiền ra 0đ |
| 4. Đo so sánh | Không có; tạo n = 20.000, 40.000, 80.000 và 200 khoảng | In thời gian duyệt cả sổ và bisect theo ms | Hai cách dùng cùng khoảng ngày để so sánh công bằng |
| 5. Thoát | Chọn 5 | In số giao dịch và lời chào | Lựa chọn khác 1-5: báo lựa chọn không hợp lệ, tiếp tục menu |

## 2. Luồng chương trình

1. Khởi tạo sổ mẫu; tạo list dates song song từ ngày trong rows.
2. Hiện menu và đọc lựa chọn trong vòng lặp.
3. Chức năng 1 in toàn bộ rows.
4. Chức năng 2 đọc ba trường; kiểm tra toàn bộ trước khi sửa dữ liệu. Dùng bisect_right tìm vị trí, chèn vào cả rows và dates, sau đó mới tăng mã.
5. Chức năng 3 kiểm tra hai ngày và thứ tự; tìm hai mốc, lấy lát cắt, tính tổng tiền vào và tiền ra.
6. Chức năng 4 tạo dữ liệu giả và 200 khoảng; đo lần lượt hai cách.
7. Chức năng 5 kết thúc. Lỗi dữ liệu được in sau tiền tố Lỗi: và menu tiếp tục.

## 3. Chọn bisect_left / bisect_right; bảng hai mốc

- Mốc trái: bisect_left(dates, start), tìm phần tử đầu tiên có ngày >= ngày bắt đầu.
- Mốc phải: bisect_right(dates, end), tìm phần tử đầu tiên có ngày > ngày kết thúc, nhờ đó lấy đủ ngày cuối.
- Vị trí thêm: bisect_right(dates, date), chèn sau các giao dịch cùng ngày.

| Khoảng | Mốc trái | Mốc phải | Số giao dịch |
|---|---:|---:|---:|
| 2026-12-01 đến 2026-12-05 | 0 | 6 | 6 |
| 2026-12-05 đến 2026-12-05 | 3 | 6 | 3 |
| 2026-12-06 đến 2026-12-07 | 6 | 6 | 0 |
| 2026-11-01 đến 2026-11-30 | 0 | 0 | 0 |

## 4. Vì sao cần dates riêng

Tìm nhị phân cần list khóa ngày có thể so sánh trực tiếp. Nếu tìm trên rows, mỗi phần tử là tuple gồm ngày, mã, số tiền, nội dung; tuple được so sánh theo nhiều trường. List dates chỉ chứa ngày nên bisect xác định đúng ranh giới theo ngày trong O(log n).

Đổi lại, khi thêm giao dịch phải chèn tuple vào rows và ngày vào dates tại cùng vị trí. Chèn list có thể phải dịch chuyển các phần tử phía sau nên mất O(n). Chỉ thực hiện hai lần chèn sau khi đã kiểm tra hợp lệ để tránh lệch hai list khi có lỗi.

## 5. Số đo và Big-O

Phiên bản Python: ghi phiên bản Python thực tế trên máy chạy. Máy đo: ghi CPU, RAM và hệ điều hành thực tế.

| n | duyệt cả sổ (ms) | bisect (ms) |
|---:|---:|---:|
| 20.000 | điền từ kết quả chạy | điền từ kết quả chạy |
| 40.000 | điền từ kết quả chạy | điền từ kết quả chạy |
| 80.000 | điền từ kết quả chạy | điền từ kết quả chạy |

- period_scan: O(n) cho mỗi khoảng vì phải kiểm tra mọi giao dịch.
- bounds: O(log n) để tìm hai mốc, không dùng for hoặc while. Lấy lát cắt có thêm O(k), k là số giao dịch được trả về.
- Khi n gấp đôi, thời gian duyệt cả sổ xấp xỉ gấp đôi nếu số khoảng giữ nguyên. Thời gian tìm hai mốc chỉ tăng rất ít vì log₂(2n) = log₂(n) + 1. Nếu khoảng chứa nhiều giao dịch, thời gian tạo lát cắt còn phụ thuộc k.

Chạy python kiem_tra.py để kiểm tra và thay bảng số đo bằng kết quả thực tế của máy nộp bài.
