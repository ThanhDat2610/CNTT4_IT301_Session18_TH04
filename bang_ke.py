"""Bảng kê bưu phẩm trong ngày của Viettel Post: trộn danh sách đã xếp của nhiều bưu cục thành một bảng kê."""


def make_offices():
    """Có sẵn. Dữ liệu mẫu: list các cặp (tên bưu cục, list (giờ nhận, mã bưu phẩm) đã xếp theo giờ)."""
    return [("Cầu Giấy", [("07:10", "VP1001"), ("08:40", "VP1004"), ("10:05", "VP1007")]),
            ("Hà Đông", [("07:10", "VP1002"), ("09:00", "VP1005")]),
            ("Long Biên", [("06:55", "VP1003"), ("08:40", "VP1006"), ("11:30", "VP1008")])]


def check_time(text):
    """Có sẵn. Giờ dạng HH:MM từ 06:00 đến 21:00; sai thì ValueError."""
    t = text.strip()
    if not (len(t) == 5 and t[2] == ":" and t[:2].isdigit() and t[3:].isdigit()) or int(t[3:]) > 59 \
            or not "06:00" <= t <= "21:00":
        raise ValueError("Giờ phải có dạng HH:MM từ 06:00 đến 21:00")
    return t


def add_parcel(offices, office_text, code, time_text):
    """Thêm bưu phẩm vào cuối bưu cục thứ office_text (đếm từ 1); trả (mã, tên bưu cục).

    Kiểm tra theo thứ tự: số bưu cục, mã (VP và 4 chữ số, không trùng ở mọi bưu cục), giờ, giờ không sớm hơn bưu phẩm cuối.
    """
    raw_office = office_text.strip()
    office_count = len(offices)
    if not (raw_office.isascii() and raw_office.isdigit()) or not 1 <= int(raw_office) <= office_count:
        raise ValueError(f"Bưu cục phải từ 1 đến {office_count}")
    office_index = int(raw_office) - 1

    normalized_code = code.strip().upper()
    if len(normalized_code) != 6 or not normalized_code.startswith("VP") \
            or not (normalized_code[2:].isascii() and normalized_code[2:].isdigit()):
        raise ValueError("Mã bưu phẩm phải có dạng VP và 4 chữ số")

    for _, parcels in offices:
        for _, existing_code in parcels:
            if existing_code == normalized_code:
                raise ValueError(f"Mã bưu phẩm đã có: {normalized_code}")

    parcel_time = check_time(time_text)
    office_name, target_parcels = offices[office_index]
    if target_parcels and parcel_time < target_parcels[-1][0]:
        raise ValueError(f"Giờ nhận không được sớm hơn bưu phẩm cuối của bưu cục ({target_parcels[-1][0]})")

    target_parcels.append((parcel_time, normalized_code))
    return normalized_code, office_name


def merge_two(left, right):
    """Trộn hai list đã xếp theo giờ thành list MỚI; cùng giờ lấy left trước; trả (list, số phép so sánh)."""
    merged = []
    left_index = 0
    right_index = 0
    comparisons = 0
    left_len = len(left)
    right_len = len(right)

    while left_index < left_len and right_index < right_len:
        comparisons += 1
        # Dấu <= giữ thứ tự ổn định: cùng giờ luôn ưu tiên phần tử từ left (bưu cục đứng trước).
        if left[left_index][0] <= right[right_index][0]:
            merged.append(left[left_index])
            left_index += 1
        else:
            merged.append(right[right_index])
            right_index += 1

    if left_index < left_len:
        merged.extend(left[left_index:])
    elif right_index < right_len:
        merged.extend(right[right_index:])
    return merged, comparisons


def merge_all(offices):
    """Bảng kê chung: trộn lần lượt từng bưu cục vào kết quả (bắt đầu từ list rỗng); trả (list MỚI, tổng số phép so sánh).

    Cùng giờ thì bưu phẩm của bưu cục đứng trước trong danh sách đi trước. Không sửa dữ liệu bưu cục.
    """
    result = []
    total_comparisons = 0
    for _, parcels in offices:
        result, comparisons = merge_two(result, parcels)
        total_comparisons += comparisons
    return result, total_comparisons


def in_window(offices, start_text, end_text):
    """Các bưu phẩm của bảng kê chung có giờ nhận từ start đến end (tính cả hai đầu)."""
    start_time = check_time(start_text)
    end_time = check_time(end_text)
    if start_time > end_time:
        raise ValueError("Giờ bắt đầu không được muộn hơn giờ kết thúc")
    rows, _ = merge_all(offices)
    return [(time, code) for time, code in rows if start_time <= time <= end_time]
