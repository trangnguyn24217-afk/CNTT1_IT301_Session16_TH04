GROUPS = ["Hỗ trợ đặc biệt", "SkyBoss", "Thường"]


def make_passengers():
    return [["VJ1001", "Thường", "12C"], ["VJ1002", "SkyBoss", "2A"], ["VJ1003", "Thường", "31F"],
            ["VJ1004", "Hỗ trợ đặc biệt", "18B"], ["VJ1005", "Thường", "31A"], ["VJ1006", "SkyBoss", "1C"]]


def parse_seat(text):
    seat = text.strip().upper()
    row_text, letter = seat[:-1], seat[-1:]
    # hàng phải toàn chữ số 0-9, chữ ghế phải là một trong A-F
    if not (row_text.isascii() and row_text.isdigit()) or letter not in ("A", "B", "C", "D", "E", "F"):
        raise ValueError("Ghế phải gồm hàng 1-40 và chữ A-F, ví dụ 31F")
    row = int(row_text)
    if row < 1 or row > 40:
        raise ValueError("Ghế phải gồm hàng 1-40 và chữ A-F, ví dụ 31F")
    return (row, letter)


def group_rank(name):
    wanted = name.strip().lower()
    for rank in range(len(GROUPS)):
        if GROUPS[rank].lower() == wanted:
            return rank
    raise ValueError("Nhóm phải là một trong: " + ", ".join(GROUPS))


def check_in(passengers, ticket, group, seat):
    """Thêm hành khách; trả mã vé đã viết hoa."""
    ticket = ticket.strip().upper()
    digits = ticket[2:]
    if len(ticket) != 6 or ticket[:2] != "VJ" or not (digits.isascii() and digits.isdigit()):
        raise ValueError("Mã vé phải có dạng VJ và 4 chữ số")
    for passenger in passengers:
        if passenger[0] == ticket:
            raise ValueError("Hành khách đã check-in: " + ticket)
    group_name = GROUPS[group_rank(group)]      # tên nhóm viết chuẩn
    row, letter = parse_seat(seat)
    seat_name = "%d%s" % (row, letter)          # ghế viết chuẩn, ví dụ 25D
    for passenger in passengers:
        if parse_seat(passenger[2]) == (row, letter):
            raise ValueError("Ghế %s đã có người" % seat_name)
    passengers.append([ticket, group_name, seat_name])
    return ticket


def boarding_key(passenger):
    """Khóa so sánh: nhóm ưu tiên trước, hàng ghế lớn (cuối máy bay) trước, rồi chữ ghế A-F."""
    row, letter = parse_seat(passenger[2])
    return (group_rank(passenger[1]), -row, letter)


def boarding_order(passengers):
    """List MỚI theo thứ tự lên máy bay; Insertion sort, không sửa passengers."""
    result = [passenger[:] for passenger in passengers]   # bản chép, không đụng list gốc
    for i in range(1, len(result)):
        current = result[i]
        key = boarding_key(current)
        j = i - 1
        # dời các phần tử đứng sau current sang phải một ô
        while j >= 0 and boarding_key(result[j]) > key:
            result[j + 1] = result[j]
            j -= 1
        result[j + 1] = current
    return result


def board(passengers, k_text):
    """Mời k khách đầu theo thứ tự lên máy bay (k từ 1 đến số khách đang chờ); xóa họ khỏi danh sách; trả list mã vé."""
    if len(passengers) == 0:
        raise ValueError("Không còn khách chờ")
    message = "Số khách phải từ 1 đến %d" % len(passengers)
    try:
        k = int(k_text.strip())
    except ValueError:
        raise ValueError(message)
    if k < 1 or k > len(passengers):
        raise ValueError(message)
    tickets = [passenger[0] for passenger in boarding_order(passengers)[:k]]
    # xóa tại chỗ, các khách còn lại vẫn giữ thứ tự check-in
    passengers[:] = [passenger for passenger in passengers if passenger[0] not in tickets]
    return tickets