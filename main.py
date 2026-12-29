"""Menu Vinasun Fare CLI."""
from cuoc_taxi import (
    LIMITS, RATES, parse_distance, check_car_type, format_km,
    format_money, calculate_trip, calculate_trips,
)


def show_menu(car_type):
    print(f"===== VINASUN - TÍNH CƯỚC (XE {car_type} CHỖ) =====")
    print("1. Xem bảng cước")
    print("2. Chọn loại xe")
    print("3. Tính cước một chuyến")
    print("4. Tính cước nhiều chuyến")
    print("5. Thoát")


def show_rates(car_type):
    for index, rate in enumerate(RATES[car_type], start=1):
        if index <= len(LIMITS):
            description = f"đến {format_km(LIMITS[index - 1])}"
        else:
            description = f"trên {format_km(LIMITS[-1])}"
        print(f"Bậc {index} ({description}): {format_money(rate)}/km")


def show_trip(trip):
    distance, tier, fare = trip
    print(f"{format_km(distance)} | bậc {tier} | {format_money(fare)}")


def main():
    car_type = 4
    while True:
        show_menu(car_type)
        try:
            choice = input("Chọn chức năng (1-5): ").strip()
            if choice == "1":
                show_rates(car_type)
            elif choice == "2":
                print("4. Xe 4 chỗ")
                print("7. Xe 7 chỗ")
                car_type = check_car_type(input("Chọn loại xe (4/7): "))
                print(f"Đang tính cho xe {car_type} chỗ")
            elif choice == "3":
                distance = parse_distance(input("Quãng đường (km): "))
                show_trip(calculate_trip(distance, car_type))
            elif choice == "4":
                raw = input("Nhập các chuyến (cách nhau bằng dấu ;): ")
                trips, total = calculate_trips(raw, car_type)
                for trip in trips:
                    show_trip(trip)
                print(f"Tổng {len(trips)} chuyến: {format_money(total)}")
            elif choice == "5":
                print("Tạm biệt!")
                break
            else:
                raise ValueError("Lựa chọn phải từ 1 đến 5")
        except ValueError as error:
            print(f"Lỗi: {error}")
        except (EOFError, KeyboardInterrupt):
            print("\nTạm biệt!")
            break
        print()


if __name__ == "__main__":
    main()
