# Phân tích và thiết kế: đối soát giao dịch VNPAY

## 1. Input / Output

| Chức năng | Dữ liệu nhập (kiểu) | Kết quả in ra khi hợp lệ | Thông báo trong các bẫy |
|---|---|---|---|
| 1 | không nhập | `Hệ thống: 5 giao dịch, tổng 4.299.000đ` / `Ngân hàng: 5 giao dịch, tổng 3.793.000đ` | — |
| 2 (2 sổ) | `1`/`2`; mã (chuỗi), số tiền (chuỗi số) | `Đã thêm VP1005 560.000đ. Sổ có 6 giao dịch.` | `Lỗi: Mã giao dịch phải gồm VP và 4 chữ số trở lên`; `Lỗi: Mã VP1001 đã có trong sổ`; `Lỗi: Số tiền phải là số nguyên dương` |
| 3 (2 giải pháp) | `1`/`2` | `Chỉ có ở hệ thống: VP1005` / `Chỉ có ở ngân hàng: VP1004` / `Lệch số tiền: VP1003 hệ thống 89.000đ, ngân hàng 98.000đ`; nhóm rỗng: `... (không có)` | `Lựa chọn không hợp lệ.` |
| 4 | không nhập | bảng `n \| giải pháp 1 (ms) \| giải pháp 2 (ms)` với n = 1.000, 2.000, 4.000 | — |
| Menu chính | `1-5` | in lại menu sau mỗi lượt | `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.` |
| 5 | `5` | `Đã lưu biên bản đối soát. Tạm biệt!` | — |

## 2. Luồng chương trình

```
system, bank = make_books()
lặp:
    in menu; đọc lựa chọn
    1: summary(system), summary(bank) -> in số giao dịch và tổng tiền
    2: chọn sổ (1/2) -> add_tx (kiểm tra mã -> trùng mã -> số tiền)
         lỗi: in "Lỗi: <thông báo>", sổ không đổi
    3: chọn giải pháp (1/2) -> reconcile_v1/v2 -> in 3 nhóm, mỗi nhóm "..." hoặc "(không có)"
    4: benchmark(1000, 2000, 4000) -> in bảng ms
    5: in "Đã lưu biên bản đối soát. Tạm biệt!"; dừng
    khác: in thông báo menu chính sai
```

Kết quả đối soát luôn được sắp tăng dần theo mã trước khi trả về, nên hai giải pháp in ra giống hệt nhau dù duyệt theo thứ tự khác nhau.

## 3. Hai giải pháp

| | Giải pháp 1 — `reconcile_v1` | Giải pháp 2 — `reconcile_v2` |
|---|---|---|
| Cách làm | với mỗi giao dịch, quét tuần tự sổ bên kia để tìm mã (`_amount_in`) | dựng `dict` mã → tiền của sổ ngân hàng và `set` mã của sổ hệ thống, tra một lần cho mỗi giao dịch |
| Thời gian | O(n × m) | O(n + m) |
| Bộ nhớ phụ | O(1) (không kể list kết quả) | O(n + m) cho bảng băm |
| 100.000 giao dịch | không khả thi trong giờ chốt sổ | dưới 2 giây (đã kiểm tra) |

Đánh đổi: giải pháp 2 đổi bộ nhớ lấy tốc độ. Với 100.000 giao dịch, vài trăm nghìn ô `dict`/`set` chỉ chiếm vài chục MB — rẻ hơn nhiều so với việc chạy quá giờ chốt sổ.

## 4. Số đo trên máy của bạn

Python 3.14.9, x86_64 (Linux), `number=1`, dữ liệu `make_big_books(n)`:

| n | Giải pháp 1 (ms) | Giải pháp 2 (ms) | Nhanh hơn |
|---|---|---|---|
| 1.000 | 150,910 | 0,955 | ~158 lần |
| 2.000 | 577,227 | 2,260 | ~255 lần |
| 4.000 | 2.560,674 | 5,683 | ~451 lần |

Nhận xét: khi n tăng gấp đôi, giải pháp 1 tăng khoảng **3,8–4,4 lần** (150,9 → 577,2 → 2.560,7), đúng dạng O(n²); giải pháp 2 chỉ tăng khoảng **2,4 lần** (0,955 → 2,260 → 5,683), đúng dạng O(n) cộng chi phí sắp xếp kết quả. Khoảng cách càng rộng khi sổ càng lớn — đây là lý do phải thay giải pháp trước mùa sale.
