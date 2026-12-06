# Phân tích và thiết kế: lịch sử ví ZaloPay

## 1. Input / Output

| Chức năng | Dữ liệu nhập (kiểu) | Kết quả in ra khi hợp lệ | Thông báo trong các bẫy |
|---|---|---|---|
| **Tính số dư (`net_rec` / `net_loop` / `balance`)** | `txs`: `list` các giao dịch (`[mã: str, loại: str, tiền: int]`) | Trả về số dư (`int`) hoặc bộ `(số dư: int, phương_pháp: str)` | Không có (xử lý danh sách rỗng trả về `0`) |
| **Tìm khoản CHI lớn nhất (`largest_spend`)** | `txs`: `list` các giao dịch, `i`: `int` (mặc định `0`) | Trả về giao dịch `CHI` có số tiền lớn nhất (`list`) hoặc `None` nếu không có giao dịch `CHI` | Không có |
| **Thêm giao dịch mới (`add_tx`)** | `txs`: `list`, `kind_text`: `str`, `amount_text`: `str` | Thêm giao dịch `[mã_mới, loại, tiền]` vào cuối `txs` và trả về giao dịch đó (`list`) | - `"Loại phải là NAP hoặc CHI"` (khi loại khác NAP/CHI)<br>- `"Số tiền phải là số nguyên dương"` (khi chuỗi tiền không phải số nguyên dương)<br>- `"Số dư không đủ: còn <tiền>"` (khi `CHI` vượt quá số dư hiện tại) |
| **Đo hiệu năng (`benchmark`)** | `sizes`: `list[int]`, `number`: `int` (mặc định `20`) | Trả về `list` các bộ `(n, ms_đệ_quy, ms_vòng_lặp)` | Không có |
| **Kiểm tra tràn ngăn xếp (`recursion_fails`)** | `n`: `int` (số lượng giao dịch giả lập) | Trả về `True` nếu `net_rec` gây lỗi `RecursionError`, ngược lại `False` | Bắt ngoại lệ `RecursionError` nội bộ để trả về `True` |

## 2. Luồng chương trình
1. **Khởi tạo dữ liệu:** Tạo danh sách giao dịch ban đầu từ dữ liệu mẫu (`make_txs()`) hoặc dữ liệu giả lập kích thước lớn (`make_big_txs(n)`).
2. **Kiểm tra & Ghi nhận giao dịch (`add_tx`):**
   - Chuẩn hóa dữ liệu đầu vào (`kind_text.strip().upper()`, kiểm tra `amount_text`).
   - Kiểm tra tính hợp lệ (loại giao dịch, định dạng số tiền dương, và kiểm tra số dư khả dụng thông qua `balance(txs)` nếu là giao dịch `CHI`). Nếu vi phạm, ném ngoại lệ `ValueError` và giữ nguyên lịch sử cũ.
   - Nếu hợp lệ, tự động sinh mã giao dịch tiếp theo (`ZPxxx`) và thêm vào cuối danh sách `txs`.
3. **Truy vấn & Thống kê:**
   - **Tính số dư (`balance`):** Tự động điều hướng thuật toán dựa trên ngưỡng an toàn `RECURSION_SAFE = 500`. Nếu `len(txs) <= 500`, gọi hàm đệ quy `net_rec`; ngược lại gọi hàm vòng lặp `net_loop` để tránh tràn bộ nhớ ngăn xếp.
   - **Tìm chi tiêu lớn nhất (`largest_spend`):** Duyệt đệ quy qua từng chỉ số `i` từ đầu đến cuối danh sách để tìm giao dịch `"CHI"` có giá trị cao nhất (ưu tiên giao dịch xuất hiện trước nếu bằng nhau).
   - **Định dạng hiển thị (`money`):** Chuyển đổi số nguyên thành chuỗi tiền tệ ngăn cách hàng nghìn bằng dấu chấm kèm hậu tố `"đ"`.
4. **Đánh giá hiệu năng (`benchmark` & `recursion_fails`):** Chạy thử nghiệm so sánh thời gian thực thi giữa đệ quy và vòng lặp trên các tập dữ liệu lớn và xác định ngưỡng gây lỗi `RecursionError`.
## 3. Call stack của net_rec

Hình call stack với 3 giao dịch:
net_rec(txs, i=3)  --> Đạt điều kiện dừng (i >= 3), trả về 0
├── net_rec(txs, i=2)  --> Đợi net_rec(txs, 3), nhận 0  -> tính +/- tx2[2] + 0, trả về kết quả
├── net_rec(txs, i=1)  --> Đợi net_rec(txs, 2), nhận kq -> tính +/- tx1[2] + kq, trả về kết quả
└── net_rec(txs, i=0)  --> Đợi net_rec(txs, 1), nhận kq -> tính +/- tx0[2] + kq, trả về tổng cuối cùng
Số khung cùng lúc với n giao dịch, bộ nhớ phụ:
Số khung (stack frames) tối đa cùng lúc: $n + 1$ khung (từ i = 0 đến i = n).Độ phức tạp bộ nhớ phụ (Auxiliary Space): $O(n)$, vì mỗi lần gọi đệ quy phải cấp phát một stack frame mới để lưu trạng thái biến cục bộ (i, total) và địa chỉ trả về cho đến khi chạm điều kiện dừng. (Tham số txs truyền tham chiếu nên không nhân bản dữ liệu).
sys.getrecursionlimit() trên máy của bạn:
1000
## 4. Đệ quy và vòng lặp

Phiên bản Python, máy đo:
3.11, Windows 10
| n | Đệ quy (ms) | Vòng lặp (ms) |
|---|---|---|
| 200 |0.192| 0.11|
| 400 | 0.42| 0.128|
| 800 |0.483 | 0.213|

| Tiêu chí | Đệ quy | Vòng lặp |
|---|---|---|
| Thời gian | $O(n)$, nhưng chậm hơn đáng kể do chi phí khởi tạo, đẩy (push) và hủy (pop) $n+1$ stack frame.| $O(n)$, nhanh hơn nhiều vì chỉ cập nhật biến cục bộ trực tiếp trong một khung hàm duy nhất.|
| Bộ nhớ phụ | $O(n)$ — tốn bộ nhớ tuyến tính theo số lượng giao dịch để duy trì call stack.| $O(1)$ — chỉ dùng một lượng bộ nhớ cố định rất nhỏ cho biến tích lũy total và biến lặp.|
| An toàn với lịch sử dài | Không an toàn. Khi $n$ vượt quá giới hạn ngăn xếp (thường khoảng ~1000 giao dịch), chương trình sẽ sập với lỗi RecursionError.| An toàn tuyệt đối. Có thể xử lý hàng triệu giao dịch liên tục mà không bao giờ gặp lỗi tràn ngăn xếp.|

Vì sao không tăng giới hạn đệ quy:
Lãng phí tài nguyên và hiệu năng kém: Với bài toán duyệt tuyến tính một chiều như tính tổng lịch sử giao dịch, vòng lặp vừa nhanh hơn vừa tốn ít bộ nhớ hơn ($O(1)$ so với $O(n)$). Đệ quy chỉ nên dùng cho các cấu trúc phân nhánh tự nhiên (như cây, đồ thị) có độ sâu logarit.