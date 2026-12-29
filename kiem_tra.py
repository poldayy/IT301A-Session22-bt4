"""Bốn nhóm kiểm thử độc lập dựa trên yêu cầu bài tập."""
import ast
import inspect
from pathlib import Path
import subprocess
import sys
from time import perf_counter

import cuoc_taxi as ct


def expect_error(function, message, *args):
    try:
        function(*args)
    except ValueError as error:
        assert str(error) == message, str(error)
    else:
        raise AssertionError(f"Thiếu lỗi: {message}")


def test_distance_and_tier():
    for raw, expected in [
        ("0.1", 1), ("1", 10), ("1.0", 10), ("12.5", 125),
        (" 31 ", 310), ("999.9", 9999), ("00010.0", 100),
    ]:
        assert ct.parse_distance(raw) == expected
    for raw in ("0", "0.0", "1000", "1000.0", "12.55", "1,5",
                "5.", "abc", "", "-1", "+1", ".5", "1e1"):
        expect_error(ct.parse_distance, ct.DISTANCE_ERROR, raw)
    for distance, tier in [(1, 1), (10, 1), (11, 2), (100, 2),
                           (101, 3), (300, 3), (301, 4), (9999, 4)]:
        assert ct.tier_of(distance) == tier
    nodes = ast.walk(ast.parse(inspect.getsource(ct.tier_of)))
    assert not any(isinstance(node, (ast.If, ast.IfExp, ast.For, ast.While,
                                     ast.ListComp, ast.GeneratorExp)) for node in nodes)
    assert ct.check_car_type("4") == 4
    assert ct.check_car_type("7") == 7
    for car in ("5", "abc", "", 6, 7.0, True):
        expect_error(ct.check_car_type, ct.CAR_ERROR, car)


def test_fare():
    expected = {
        1: 1200, 8: 9600, 10: 12000, 11: 13580, 100: 154200,
        101: 155560, 125: 188200, 300: 426200, 301: 427300,
        310: 437200, 9999: 11095100,
    }
    for distance, fare in expected.items():
        assert ct.calculate_fare(distance, 4) == fare, distance
    assert ct.calculate_trip(125, 4) == (125, 3, 188200)
    # Xe 7 chỗ dùng bảng giá giả định, kiểm tra tính theo đúng RATES.
    for car in (4, 7):
        rates = ct.RATES[car]
        for distance in range(1, 10000):
            first = min(distance, 10)
            second = max(0, min(distance, 100) - 10)
            third = max(0, min(distance, 300) - 100)
            fourth = max(0, distance - 300)
            reference = (first * rates[0] + second * rates[1] +
                         third * rates[2] + fourth * rates[3]) // 10
            assert ct.calculate_fare(distance, car) == reference
    for distance in (0, -1, 10000, 12.5, True):
        expect_error(ct.calculate_fare, ct.DISTANCE_ERROR, distance, 4)

    # Kiểm tra thêm bậc mà không sửa thuật toán.
    ct.LIMITS.append(500)
    ct.RATES[4].append(10000)
    ct.RATES[7].append(11000)
    try:
        assert ct.tier_of(500) == 4
        assert ct.tier_of(501) == 5
        assert ct.calculate_fare(501, 4) == 647200
    finally:
        ct.LIMITS.pop()
        ct.RATES[4].pop()
        ct.RATES[7].pop()


def test_batch_and_performance():
    trips, total = ct.calculate_trips("12.5; 0.8; 31", 4)
    assert trips == [(125, 3, 188200), (8, 1, 9600), (310, 4, 437200)]
    assert total == 635000
    assert ct.calculate_trips("1", 4) == ([(10, 1, 12000)], 12000)
    expect_error(ct.calculate_trips, "Chưa nhập chuyến nào", "", 4)
    expect_error(ct.calculate_trips, "Chưa nhập chuyến nào", "  ", 4)
    expect_error(ct.calculate_trips, f"Chuyến thứ 2: {ct.DISTANCE_ERROR}", "12.5;0;31", 4)
    expect_error(ct.calculate_trips, f"Chuyến thứ 3: {ct.DISTANCE_ERROR}", "1;2;", 4)
    raw = ";".join(["12.5"] * 100000)
    start = perf_counter()
    trips, total = ct.calculate_trips(raw, 4)
    elapsed = perf_counter() - start
    assert len(trips) == 100000 and total == 188200 * 100000
    assert elapsed < 2, f"Quá 2 giây: {elapsed:.4f}s"
    print(f"  100.000 chuyến (gồm cả đọc chuỗi và tính cước): {elapsed:.4f}s")


def test_cli():
    inputs = [
        "1", "3", "12.5", "3", "10", "3", "10.1", "3", "30",
        "4", "12.5; 0.8; 31",
        "4", "12.5;0;31",
        "4", "",
        "3", "0", "3", "1000", "3", "12.55", "3", "1,5", "3", "5.", "3", "abc",
        "2", "7", "1", "3", "1",
        "2", "9", "3", "1",
        "2", "4", "9", "5",
    ]
    result = subprocess.run(
        [sys.executable, "-X", "utf8", str(Path(__file__).with_name("main.py"))],
        input="\n".join(inputs) + "\n", text=True, encoding="utf-8",
        capture_output=True, timeout=5,
    )
    assert result.returncode == 0 and not result.stderr, result.stderr
    output = result.stdout
    for expected in [
        "===== VINASUN - TÍNH CƯỚC (XE 4 CHỖ) =====",
        "Bậc 1 (đến 1.0 km): 12.000đ/km",
        "Bậc 2 (đến 10.0 km): 15.800đ/km",
        "Bậc 3 (đến 30.0 km): 13.600đ/km",
        "Bậc 4 (trên 30.0 km): 11.000đ/km",
        "12.5 km | bậc 3 | 188.200đ",
        "10.0 km | bậc 2 | 154.200đ",
        "10.1 km | bậc 3 | 155.560đ",
        "30.0 km | bậc 3 | 426.200đ",
        "0.8 km | bậc 1 | 9.600đ",
        "31.0 km | bậc 4 | 437.200đ",
        "Tổng 3 chuyến: 635.000đ",
        f"Lỗi: Chuyến thứ 2: {ct.DISTANCE_ERROR}",
        "Lỗi: Chưa nhập chuyến nào",
        f"Lỗi: {ct.DISTANCE_ERROR}",
        "Đang tính cho xe 7 chỗ",
        "===== VINASUN - TÍNH CƯỚC (XE 7 CHỖ) =====",
        f"1.0 km | bậc 1 | {ct.format_money(ct.RATES[7][0])}",
        "Lỗi: Loại xe phải là 4 hoặc 7",
        "Đang tính cho xe 4 chỗ",
        "Lỗi: Lựa chọn phải từ 1 đến 5",
        "Tạm biệt!",
    ]:
        assert expected in output, f"Thiếu thông báo: {expected}"
    assert output.count("Tổng 3 chuyến:") == 1
    assert output.count("12.5 km | bậc 3 | 188.200đ") == 2
    assert output.count(f"1.0 km | bậc 1 | {ct.format_money(ct.RATES[7][0])}") == 2
    assert output.count(f"Lỗi: {ct.DISTANCE_ERROR}") == 6


if __name__ == "__main__":
    tests = [
        ("Quãng đường và tra bậc", test_distance_and_tier),
        ("Cước lũy tiến", test_fare),
        ("Nhiều chuyến và hiệu năng", test_batch_and_performance),
        ("CLI", test_cli),
    ]
    passed = 0
    for title, test in tests:
        try:
            test()
        except Exception as error:
            print(f"FAIL: {title}: {error}")
        else:
            passed += 1
            print(f"PASS: {title}")
    print(f"Kết quả: {passed}/{len(tests)} mục đạt")
    sys.exit(0 if passed == len(tests) else 1)
