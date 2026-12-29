"""Nghiệp vụ tính cước taxi theo bậc quãng đường."""
from bisect import bisect_left
import re

LIMITS = [10, 100, 300]  # Đơn vị 0,1 km.
RATES = {
    4: [12000, 15800, 13600, 11000],
    # Đơn giá xe 7 chỗ giả định vì đề không cung cấp bảng gốc.
    7: [13000, 16800, 14600, 12000],
}
DISTANCE_ERROR = "Quãng đường phải từ 0.1 đến 999.9 km, tối đa một chữ số thập phân"
CAR_ERROR = "Loại xe phải là 4 hoặc 7"


def parse_distance(value):
    """Chuyển chuỗi km hợp lệ thành số nguyên đơn vị 0,1 km."""
    if not isinstance(value, str):
        raise ValueError(DISTANCE_ERROR)
    value = value.strip()
    if not re.fullmatch(r"[0-9]+(?:\.[0-9])?", value):
        raise ValueError(DISTANCE_ERROR)
    whole, _, decimal = value.partition(".")
    whole = whole.lstrip("0") or "0"
    if len(whole) > 3:
        raise ValueError(DISTANCE_ERROR)
    distance = int(whole) * 10 + int(decimal or "0")
    if not 1 <= distance <= 9999:
        raise ValueError(DISTANCE_ERROR)
    return distance


def check_car_type(car_type):
    """Chấp nhận 4 hoặc 7, ở dạng số nguyên hoặc chuỗi."""
    if type(car_type) is str:
        car_type = car_type.strip()
        if car_type in ("4", "7"):
            return int(car_type)
    elif type(car_type) is int and car_type in RATES:
        return car_type
    raise ValueError(CAR_ERROR)


def format_km(distance):
    return f"{distance // 10}.{distance % 10} km"


def format_money(amount):
    return f"{amount:,}".replace(",", ".") + "đ"


def tier_of(distance):
    """Trả về bậc từ 1; giá trị bằng ngưỡng thuộc bậc dưới."""
    return bisect_left(LIMITS, distance) + 1


def calculate_fare(distance, car_type=4):
    """Tính cước lũy tiến, distance tính theo đơn vị 0,1 km."""
    if type(distance) is not int or not 1 <= distance <= 9999:
        raise ValueError(DISTANCE_ERROR)
    car_type = check_car_type(car_type)
    rates = RATES[car_type]
    tier = tier_of(distance)

    # Tính từng đoạn đã đi qua, không nhân cả chuyến với bậc cuối.
    previous_limit = 0
    total = 0
    for index in range(tier):
        end = LIMITS[index] if index < len(LIMITS) else distance
        segment = min(distance, end) - previous_limit
        total += segment * rates[index]
        previous_limit = end
    # Các đơn giá trong bảng đều chia hết cho 10.
    return total // 10


def calculate_trip(distance, car_type=4):
    """Trả về (quãng đường, bậc, cước) của một chuyến."""
    fare = calculate_fare(distance, car_type)
    return distance, tier_of(distance), fare


def calculate_trips(raw, car_type=4):
    """Kiểm tra toàn bộ danh sách; trả (danh sách kết quả, tổng cước)."""
    car_type = check_car_type(car_type)
    if not raw.strip():
        raise ValueError("Chưa nhập chuyến nào")
    distances = []
    for index, token in enumerate(raw.split(";"), start=1):
        try:
            distances.append(parse_distance(token))
        except ValueError as error:
            raise ValueError(f"Chuyến thứ {index}: {error}") from error

    # Chỉ tính sau khi toàn bộ quãng đường đã hợp lệ.
    trips = [calculate_trip(distance, car_type) for distance in distances]
    total = sum(trip[2] for trip in trips)
    return trips, total
