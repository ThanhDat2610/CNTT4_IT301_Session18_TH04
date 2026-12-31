# Phân tích và thiết kế: bảng kê bưu phẩm Viettel Post

## 1. Input / Output

| Chức năng | Dữ liệu nhập (kiểu) | Kết quả in ra khi hợp lệ | Thông báo trong các bẫy |
|---|---|---|---|
| 1. Xem các bưu cục | Không có (chọn menu `"1"`, `str`) | Từng dòng `<stt>. <tên bưu cục>: <số bưu phẩm> bưu phẩm` | Danh sách bưu cục rỗng: không in dòng bưu cục nào. Không sửa dữ liệu gốc (Bẫy 3). |
| 2. Nhận bưu phẩm | `office_text` (`str`), `code` (`str`), `time_text` (`str`); bên trong nghiệp vụ nhận thêm `offices` (`list[tuple[str, list[tuple[str, str]]]]`) | `Đã nhận <MÃ> tại bưu cục <tên>` (mã được chuẩn hóa chữ hoa, thêm vào cuối danh sách bưu cục) | Kiểm tra đúng thứ tự (Bẫy 4):<br>1. `Lỗi: Bưu cục phải từ 1 đến <k>` (ngoài `1..k`, chữ, rỗng, số âm)<br>2. `Lỗi: Mã bưu phẩm phải có dạng VP và 4 chữ số`<br>3. `Lỗi: Mã bưu phẩm đã có: <MÃ>` (trùng ở bất kỳ bưu cục nào, không phân biệt hoa thường)<br>4. `Lỗi: Giờ phải có dạng HH:MM từ 06:00 đến 21:00`<br>5. `Lỗi: Giờ nhận không được sớm hơn bưu phẩm cuối của bưu cục (<giờ>)` (bưu cục rỗng thì bỏ qua bước 5) |
| 3. Xem bảng kê chung | Không có (chọn menu `"3"`, `str`); nghiệp vụ nhận `offices` | Các dòng `<stt>. <giờ> \| <mã>` theo giờ nhận tăng dần, cuối cùng in `Tổng <n> bưu phẩm, <c> phép so sánh` | - Bẫy 1 (cùng giờ): bưu cục đứng trước trong `offices` đi trước (vd `VP1001` trước `VP1002`).<br>- Bẫy 2 (rỗng / 1 bưu cục): rỗng → `Tổng 0 bưu phẩm, 0 phép so sánh`; 1 bưu cục → trả list MỚI (`out is not one[0][1]`), `0 phép so sánh`.<br>- Bẫy 3: dữ liệu từng bưu cục không bị sửa.<br>- Bẫy 5 (20 bưu cục, 40.000 bưu phẩm): trộn xong trong 3 giây, không dùng `sort()`, `sorted()`. |
| 4. Xem bưu phẩm trong khung giờ | `start_text` (`str`), `end_text` (`str`); nghiệp vụ nhận thêm `offices` | Các dòng `<stt>. <giờ> \| <mã>` có `start <= giờ <= end` (tính cả hai đầu) | - Giờ sai định dạng/ngoài `06:00..21:00`: `Lỗi: Giờ phải có dạng HH:MM từ 06:00 đến 21:00`<br>- `start > end`: `Lỗi: Giờ bắt đầu không được muộn hơn giờ kết thúc`<br>- Không có bưu phẩm khớp: `Không có bưu phẩm trong khung giờ này`<br>- Vẫn giữ quy định cùng giờ (Bẫy 1) và không sửa dữ liệu (Bẫy 3). |
| 5. Thoát | Chọn menu `"5"` (`str`) | `Tạm biệt!` và kết thúc chương trình | Lựa chọn ngoài `1..5` (kể cả chuỗi rỗng, chữ): in `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.` và quay lại menu, không dừng chương trình. |

## 2. Luồng chương trình

```text
Khởi tạo offices = make_offices()
Lặp vô hạn:
    In menu chính (show_menu)
    Đọc choice = input("Chọn chức năng (1-5): ").strip()
    Nếu choice == "1":
        Với từng (i, (tên, danh_sách)) trong offices (đánh số từ 1):
            In "{i}. {tên}: {len(danh_sách)} bưu phẩm"
    Ngược lại nếu choice == "2":
        Đọc office_text, code, time_text
        Thử:
            saved_code, office_name = add_parcel(offices, office_text, code, time_text)
            In "Đã nhận {saved_code} tại bưu cục {office_name}"
        Bắt ValueError as error:
            In "Lỗi: {error}"
    Ngược lại nếu choice == "3":
        rows, comparisons = merge_all(offices)
        Gọi show_rows(rows)
        In "Tổng {len(rows)} bưu phẩm, {comparisons} phép so sánh"
    Ngược lại nếu choice == "4":
        Đọc start_text, end_text
        Thử:
            rows = in_window(offices, start_text, end_text)
            Nếu rows rỗng:
                In "Không có bưu phẩm trong khung giờ này"
            Ngược lại:
                Gọi show_rows(rows)
        Bắt ValueError as error:
            In "Lỗi: {error}"
    Ngược lại nếu choice == "5":
        In "Tạm biệt!"
        Thoát vòng lặp
    Ngược lại:
        In "Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5."
```

## 3. Trộn lần lượt: giải thuật, lưu đồ, chạy tay

### Giải thuật `merge_two(left, right)`

1. Khởi tạo `merged = []`, `left_index = 0`, `right_index = 0`, `comparisons = 0`.
2. Khi `left_index < len(left)` và `right_index < len(right)`:
   - Tăng `comparisons` lên 1.
   - Nếu `left[left_index][0] <= right[right_index][0]`: thêm `left[left_index]` vào `merged`, tăng `left_index`.
   - Ngược lại: thêm `right[right_index]` vào `merged`, tăng `right_index`.
3. Nối phần còn lại của `left` (từ `left_index`) hoặc của `right` (từ `right_index`) vào `merged` (tạo list mới, không dùng chung tham chiếu list gốc).
4. Trả về `(merged, comparisons)`.

### Giải thuật `merge_all(offices)`

1. Khởi tạo `result = []`, `total_comparisons = 0`.
2. Duyệt lần lượt từng cặp `(_, parcels)` trong `offices` theo đúng thứ tự danh sách:
   - Gọi `result, comparisons = merge_two(result, parcels)`.
   - Cộng `total_comparisons += comparisons`.
3. Trả về `(result, total_comparisons)`.

*(Lưu ý: khi `offices` rỗng thì trả `([], 0)`; khi chỉ có 1 bưu cục thì `merge_two([], parcels)` bỏ qua vòng `while` và dùng `extend` để chép sang list mới nên vẫn bảo đảm trả về list mới và 0 phép so sánh.)*

### Lưu đồ `merge_all`

```mermaid
flowchart TD
    A["Bắt đầu: result = [], total = 0"] --> B{"Còn bưu cục chưa trộn?"}
    B -- Không --> C["Trả về (result, total)"]
    B -- Có --> D["Lấy parcels của bưu cục tiếp theo"]
    D --> E["Khởi tạo merged = [], i = 0, j = 0, c = 0"]
    E --> F{"i < len(result) và j < len(parcels)?"}
    F -- Có --> G["c = c + 1"]
    G --> H{"result[i].giờ <= parcels[j].giờ?"}
    H -- Có --> I["Thêm result[i] vào merged; i = i + 1"]
    H -- Không --> J["Thêm parcels[j] vào merged; j = j + 1"]
    I --> F
    J --> F
    F -- Không --> K["Chép phần còn lại của result[i:] hoặc parcels[j:] vào merged"]
    K --> L["result = merged; total = total + c"]
    L --> B
```

### Chạy tay trên dữ liệu mẫu `make_offices()`

Dữ liệu ban đầu:
- Bưu cục 1 (Cầu Giấy): `[("07:10", "VP1001"), ("08:40", "VP1004"), ("10:05", "VP1007")]`
- Bưu cục 2 (Hà Đông): `[("07:10", "VP1002"), ("09:00", "VP1005")]`
- Bưu cục 3 (Long Biên): `[("06:55", "VP1003"), ("08:40", "VP1006"), ("11:30", "VP1008")]`

| Bước | Bưu cục trộn vào | So sánh trong bước | Tổng phép so sánh | Kết quả `result` |
|---|---|---|---|---|
| 0 | *(Khởi tạo)* | 0 | **0** | `[]` |
| 1 | Cầu Giấy | `result` rỗng nên không vào `while`, chỉ chép 3 phần tử → **0** | **0** | `[(07:10, VP1001), (08:40, VP1004), (10:05, VP1007)]` |
| 2 | Hà Đông | 1. `07:10 <= 07:10` (Đ) → `VP1001`<br>2. `08:40 <= 07:10` (S) → `VP1002`<br>3. `08:40 <= 09:00` (Đ) → `VP1004`<br>4. `10:05 <= 09:00` (S) → `VP1005`<br>Chép phần dư `VP1007` → **4** | **4** | `[(07:10, VP1001), (07:10, VP1002), (08:40, VP1004), (09:00, VP1005), (10:05, VP1007)]` |
| 3 | Long Biên | 1. `07:10 <= 06:55` (S) → `VP1003`<br>2. `07:10 <= 08:40` (Đ) → `VP1001`<br>3. `07:10 <= 08:40` (Đ) → `VP1002`<br>4. `08:40 <= 08:40` (Đ) → `VP1004`<br>5. `09:00 <= 08:40` (S) → `VP1006`<br>6. `09:00 <= 11:30` (Đ) → `VP1005`<br>7. `10:05 <= 11:30` (Đ) → `VP1007`<br>Chép phần dư `VP1008` → **7** | **11** | `[(06:55, VP1003), (07:10, VP1001), (07:10, VP1002), (08:40, VP1004), (08:40, VP1006), (09:00, VP1005), (10:05, VP1007), (11:30, VP1008)]` |

Kết quả cuối: 8 bưu phẩm đúng thứ tự `VP1003, VP1001, VP1002, VP1004, VP1006, VP1005, VP1007, VP1008`, tổng số phép so sánh sau từng bưu cục lần lượt là **0, 4, 11**.

## 4. Quy định cùng giờ

Quy định: khi hai bưu phẩm có cùng giờ nhận, bưu phẩm của bưu cục đứng trước trong `offices` phải xuất hiện trước; trong cùng một bưu cục, bưu phẩm ghi trước giữ nguyên thứ tự trước.

Chứng minh bằng quy nạp theo số bưu cục đã trộn `t`:
- Khi trộn bưu cục thứ `t` vào kết quả tạm `result` (chứa các bưu cục `1..t-1`):
  - `left = result` luôn chỉ gồm các bưu cục có chỉ số nhỏ hơn `t`.
  - `right = parcels_t` chỉ gồm các bưu phẩm của bưu cục `t`.
- Trong `merge_two`, điều kiện chọn phần tử là `left[left_index][0] <= right[right_index][0]`:
  - Khi hai giờ bằng nhau, dấu `<=` cho kết quả **Đúng**, nên phần tử từ `left` (bưu cục đứng trước) luôn được đưa vào `merged` trước phần tử từ `right` (bưu cục `t`).
  - Trong nội bộ `left` và `right`, các phần tử được lấy lần lượt theo chỉ số tăng dần nên thứ tự tương đối đã có trước đó được bảo toàn tuyệt đối.
- Nếu đổi `<=` thành `<`, khi bằng giờ sẽ lấy `right` (bưu cục sau) trước, làm sai quy định (ví dụ `VP1002` của Hà Đông sẽ đứng trước `VP1001` của Cầu Giấy).
- Kết hợp thứ tự trộn từ bưu cục `1` đến `k` với điều kiện `<=` bảo đảm tính ổn định và tất định: cùng một dữ liệu đầu vào thì mọi lần in bảng kê đều cho đúng một thứ tự duy nhất.

## 5. Chi phí khi có k bưu cục

Giả sử có `k` bưu cục, mỗi bưu cục có `m` bưu phẩm (tổng cộng `N = k·m` bưu phẩm).

Trong cách trộn lần lượt (`merge_all`):
- Lần 1 (trộn `0` với `m`): chép `m` phần tử (0 phép so sánh).
- Lần 2 (trộn `m` với `m`): chép `2m` phần tử.
- Lần 3 (trộn `2m` với `m`): chép `3m` phần tử.
- ...
- Lần `k` (trộn `(k - 1)·m` với `m`): chép `k·m` phần tử.

Tổng số phần tử được chép qua cả `k` lần:

$$S = m + 2m + 3m + \dots + km = \frac{k(k+1)}{2} \cdot m \approx \frac{k^2 \cdot m}{2}$$

(Nếu không tính lần đầu chỉ chép bưu cục 1 vào list rỗng thì còn $\frac{(k-1)(k+2)}{2} \cdot m$, vẫn ở bậc $\frac{k^2 \cdot m}{2}$, tức $O(k^2 \cdot m)$.)

**Gợi ý cách trộn tốn ít hơn:**
- **Trộn theo cặp cân bằng (chia để trị / merge dạng cây nhị phân):** thay vì luôn dồn tất cả vào một danh sách tích lũy ngày càng dài, ta ghép từng cặp bưu cục cùng cỡ để trộn với nhau (`k → k/2 → k/4 → ... → 1`). Mỗi bưu phẩm chỉ bị chép qua $\lceil \log_2 k \rceil$ vòng thay vì trung bình $k/2$ lần, giảm tổng chi phí xuống cỡ $O(k \cdot m \cdot \log k)$. *(Hoặc dùng cấu trúc min-heap kích thước `k` để trộn trực tiếp `k` đường với cùng độ phức tạp $O(k \cdot m \cdot \log k)$.)*
