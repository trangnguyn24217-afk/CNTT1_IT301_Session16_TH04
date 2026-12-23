"""Chương trình menu dòng lệnh thứ tự lên máy bay Vietjet Air. Chạy: python main.py"""
from len_may_bay import make_passengers, check_in, boarding_order, board


def show_menu():
    """Có sẵn. In menu chính."""
    print()
    print("===== VIETJET AIR - THỨ TỰ LÊN MÁY BAY =====")
    print("1. Xem thứ tự lên máy bay")
    print("2. Check-in hành khách")
    print("3. Mời khách lên máy bay")
    print("4. Thoát")


def main():
    """Vòng lặp menu; lỗi dữ liệu in "Lỗi: <thông báo>"."""
    passengers = make_passengers()  # danh sách chờ, luôn giữ thứ tự check-in
    while True:
        show_menu()
        choice = input("Chọn chức năng (1-4): ").strip()
        try:
            if choice == "1":
                if len(passengers) == 0:
                    print("Không còn khách chờ")
                for k, (ticket, group, seat) in enumerate(boarding_order(passengers), 1):
                    print("%d. %s | %s | ghế %s" % (k, ticket, group, seat))
            elif choice == "2":
                ticket = input("Mã vé: ")
                group = input("Nhóm (Hỗ trợ đặc biệt / SkyBoss / Thường): ")
                seat = input("Ghế: ")
                # check_in tự kiểm tra cả ba; sai thì ném ValueError, bắt ở cuối vòng lặp
                print("Đã check-in", check_in(passengers, ticket, group, seat))
            elif choice == "3":
                k_text = input("Số khách mời: ")
                print("Mời lên máy bay:", ", ".join(board(passengers, k_text)))
            elif choice == "4":
                print("Còn %d khách chờ. Tạm biệt!" % len(passengers))
                break
            else:
                print("Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 4.")
        except ValueError as error:
            # lỗi dữ liệu: báo rồi quay lại menu, chương trình không dừng
            print("Lỗi:", error)


if __name__ == "__main__":
    main()