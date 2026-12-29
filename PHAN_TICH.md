# BÀI 4 – VINASUN FARE CLI

## 1. Dữ liệu và yêu cầu

- Quãng đường biểu diễn bằng số nguyên theo đơn vị 0,1 km: 12.5 km = 125.
- Ngưỡng `LIMITS = [10, 100, 300]` tương ứng 1, 10, 30 km.
- `RATES[4] = [12000, 15800, 13600, 11000]` (đồng/km), đúng đề.
- `RATES[7] = [13000, 16800, 14600, 12000]` (đồng/km), là dữ liệu giả định
  để hoàn thiện bài tập vì đề không cung cấp đơn giá xe 7 chỗ. Không phải
  bảng giá thực tế được xác minh. Khi có bảng gốc, chỉ cần thay RATES[7].
- Xe mặc định là 4 chỗ. Chỉ main.py đọc input và in output.
- Không có file khởi đầu/bộ test gốc nên chữ ký hàm không nêu trong đề
  được tự thiết kế. Hàm tier_of nhận quãng đường theo đơn vị 0,1 km,
  trả số bậc từ 1.

## 2. Input/Output và trường hợp bất thường

| Chức năng | Input | Output |
|---|---|---|
| Xem bảng cước | Loại xe đang chọn | In từng bậc, ngưỡng và đơn giá đồng/km. |
| Chọn loại xe | 4 hoặc 7 | Đang tính cho xe 4 chỗ hoặc Đang tính cho xe 7 chỗ. Giá trị khác báo lỗi, giữ loại xe cũ. |
| Một chuyến | Chuỗi km nguyên hoặc có đúng một số lẻ | Quãng đường dạng x.y km, bậc, số tiền định dạng dấu chấm. Dữ liệu sai báo lỗi, không tính. |
| Nhiều chuyến | Các chuỗi km ngăn bằng dấu chấm phẩy | In từng chuyến hợp lệ, sau cùng Tổng n chuyến: cước. Nếu một chuyến sai, báo thứ tự, không in dòng cước hoặc tổng. |
| Thoát | Lựa chọn 5 | Kết thúc chương trình. |

Quãng đường phải trong [0.1, 999.9], dùng dấu chấm thập phân và tối đa
một chữ số sau dấu chấm. Ví dụ 10, 10.0, 0.1 hợp lệ;
0, 1000, 12.55, 1,5, 5., chữ không hợp lệ.
Chuỗi danh sách rỗng hoặc toàn dấu cách báo Chưa nhập chuyến nào.
Một phần tử rỗng giữa các dấu chấm phẩy là một chuyến sai.

Mọi lỗi tại menu được in với tiền tố `Lỗi:`. Chuỗi lỗi quãng đường,
loại xe, thứ tự chuyến và danh sách rỗng theo đúng đề.
Lựa chọn menu chính sai in `Lỗi: Lựa chọn phải từ 1 đến 5`
(do đề không quy định riêng thông báo này).

## 3. Chọn bisect_left hay bisect_right

`bisect_left(LIMITS, distance)` trả chỉ số đầu tiên có ngưỡng >=
quãng đường. Cộng 1 để chuyển từ chỉ số 0 sang số bậc 1.
Ngược lại, bisect_right tìm ngưỡng đầu tiên lớn hơn quãng đường,
nên chuyến đúng ngưỡng bị đưa sang bậc tiếp theo.

| km | Đơn vị 0,1 km | bisect_left (index) | Bậc left | bisect_right (index) | Bậc right |
|---:|---:|---:|---:|---:|---:|
| 1.0 | 10 | 0 | 1 | 1 | 2 |
| 1.1 | 11 | 1 | 2 | 1 | 2 |
| 10.0 | 100 | 1 | 2 | 2 | 3 |
| 10.1 | 101 | 2 | 3 | 2 | 3 |
| 30.0 | 300 | 2 | 3 | 3 | 4 |
| 30.1 | 301 | 3 | 4 | 3 | 4 |

Chọn bisect_left vì đề quy định “đến” bao gồm đúng ngưỡng.
Hàm tier_of chỉ có một lệnh return, không dùng if, for hoặc while.

## 4. Giải thuật tính cước lũy tiến

1. Kiểm tra quãng đường và loại xe.
2. Xác định bậc cuối bằng tier_of.
3. Khởi tạo previous_limit = 0, total = 0.
4. Với mỗi bậc từ đầu đến bậc cuối:
   - end là ngưỡng của bậc (hoặc quãng đường nếu là bậc cuối không có ngưỡng).
   - segment = min(distance, end) - previous_limit.
   - Cộng segment * đơn giá của bậc vào total.
   - Cập nhật previous_limit = end.
5. Chia total cho 10 để đổi về đồng. Đơn giá đều là bội của 10 nên
   phép chia nguyên không mất phần lẻ.

### Chạy tay chuyến xe 4 chỗ 12.5 km

| Bậc | Đoạn (đơn vị 0,1 km) | Quãng đường | Đơn giá | Thành tiền |
|---|---:|---:|---:|---:|
| 1 | 10 | 1.0 km | 12.000 | 12.000 |
| 2 | 100 - 10 = 90 | 9.0 km | 15.800 | 142.200 |
| 3 | 125 - 100 = 25 | 2.5 km | 13.600 | 34.000 |
| Tổng | 125 | 12.5 km | | 188.200 |

Kết quả: **12.5 km | bậc 3 | 188.200đ**.
Không tính 12.5 * 13.600 vì đó là đơn giá chỉ áp dụng cho phần bậc 3.

Biểu diễn bằng số nguyên tránh sai số nhị phân float khi chuyển đổi
quãng đường, so sánh đúng ngưỡng và tính tiền. Chuyển chuỗi sang số
nguyên bằng phần nguyên * 10 cộng chữ số thập phân, không nhập qua float.

## 5. Các bẫy

| Bẫy | Input (xe 4 chỗ) | Output |
|---|---|---|
| Đúng ngưỡng | 1, 10, 30 | Bậc 1: 12.000đ; bậc 2: 154.200đ; bậc 3: 426.200đ |
| Ngay sau ngưỡng | 1.1, 10.1, 30.1 | Bậc 2: 13.580đ; bậc 3: 155.560đ; bậc 4: 427.300đ |
| Sai dữ liệu | 0, 1000, 12.55, 1,5, 5., abc | Lỗi quãng đường; không tính |
| Lũy tiến | 12.5 | 188.200đ, chỉ phần cuối áp dụng mức 13.600đ/km |
| Danh sách sai | 12.5; 0; 31 | Lỗi: Chuyến thứ 2: Quãng đường phải từ 0.1 đến 999.9 km, tối đa một chữ số thập phân |
| Danh sách rỗng | Chuỗi rỗng | Lỗi: Chưa nhập chuyến nào |
| Danh sách đúng | 12.5; 0.8; 31 | 3 dòng cước; Tổng 3 chuyến: 635.000đ |
| Hiệu năng | 100.000 chuyến | tier_of tìm bằng bisect, không có vòng lặp hay điều kiện |

## 6. Luồng chương trình

1. Khởi tạo loại xe = 4.
2. In menu chính theo loại xe hiện tại, đọc lựa chọn.
3. Chọn 1: in bảng cước từ LIMITS và RATES.
4. Chọn 2: in menu phụ, kiểm tra và cập nhật loại xe.
5. Chọn 3: parse_distance, calculate_trip rồi in kết quả.
6. Chọn 4: tách chuỗi bằng dấu chấm phẩy và kiểm tra tất cả phần tử.
   Nếu sai, phát sinh ValueError kèm số thứ tự; nếu đúng, mới tính và
   trả toàn bộ kết quả để main in rồi in tổng.
7. Chọn 5: kết thúc. Nếu lựa chọn/dữ liệu sai, bắt ValueError,
   in lỗi, quay về menu chính.

## 7. Thêm bậc và độ phức tạp

Khi thêm bậc mới, cập nhật LIMITS theo thứ tự tăng dần và thêm đơn giá
tương ứng cho cả hai loại xe. Số đơn giá luôn bằng số ngưỡng + 1.
Các hàm tier_of, calculate_fare và hiển thị bảng cước không cần
thêm điều kiện riêng cho từng bậc. Với chuỗi if/elif, phải thêm/sửa
điều kiện và có nguy cơ xử lý sai điểm biên.

Gọi m là số ngưỡng và n là số chuyến:

- Tra bậc: O(log(m + 1)) thời gian, O(1) bộ nhớ phụ.
- Tính một chuyến: O(log(m + 1) + m) thời gian xấu nhất, O(1) bộ nhớ phụ.
  Với bảng 4 bậc cố định, coi là O(1).
- Tính n chuyến: O(n * (log(m + 1) + m)) thời gian, O(n) bộ nhớ
  để lưu kết quả; cộng chi phí duyệt độ dài chuỗi đầu vào.
- In bảng cước: O(m + 1).

Chạy `python kiem_tra.py` để kiểm thử bốn nhóm tự xây dựng theo đề:
quãng đường/tra bậc, tính cước, nhiều chuyến/hiệu năng, CLI.
