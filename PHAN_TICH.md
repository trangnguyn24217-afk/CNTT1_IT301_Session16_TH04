# PHÂN TÍCH VÀ THIẾT KẾ — Vietjet Boarding CLI

## 1. Input/Output của từng chức năng

Danh sách chờ `passengers` là list các khách `[mã vé, nhóm, ghế]` theo thứ tự check-in. Dữ liệu mẫu:

```
[["VJ1001", "Thường", "12C"], ["VJ1002", "SkyBoss", "2A"], ["VJ1003", "Thường", "31F"],
 ["VJ1004", "Hỗ trợ đặc biệt", "18B"], ["VJ1005", "Thường", "31A"], ["VJ1006", "SkyBoss", "1C"]]
```

### 1.1. Trường hợp thường

| Chức năng | Hàm | Input | Output |
| --- | --- | --- | --- |
| 1. Xem thứ tự lên máy bay | `boarding_order(passengers)` | Danh sách chờ | List MỚI theo thứ tự lên máy bay. In từng dòng `1. VJ1004 \| Hỗ trợ đặc biệt \| ghế 18B` |
| 2. Check-in | `check_in(passengers, ticket, group, seat)` | Mã vé `vj1007`, nhóm `thường`, ghế `25d` | Thêm `["VJ1007", "Thường", "25D"]` vào cuối, trả `"VJ1007"`. In `Đã check-in VJ1007` |
| 3. Mời k khách | `board(passengers, k_text)` | `k = 2` | Xóa 2 khách đầu thứ tự khỏi danh sách chờ, trả `["VJ1004", "VJ1002"]`. In `Mời lên máy bay: VJ1004, VJ1002` |
| 4. Thoát | (trong `main`) | Không | In `Còn <n> khách chờ. Tạm biệt!` rồi dừng |

Hai hàm phụ: `parse_seat(text)` nhận chuỗi ghế, trả `(hàng, chữ)`, ví dụ `" 31f "` → `(31, "F")`; `group_rank(name)` trả hạng nhóm 0, 1, 2, ví dụ `" skyboss "` → `1`.

### 1.2. Trong từng bẫy

| Bẫy | Input | Output |
| --- | --- | --- |
| 1. Ba khóa xếp | 6 khách mẫu | `VJ1004` (Hỗ trợ đặc biệt), `VJ1002` (SkyBoss hàng 2), `VJ1006` (SkyBoss hàng 1), `VJ1005` (Thường 31A), `VJ1003` (Thường 31F), `VJ1001` (Thường 12C) |
| 2. Viết khác kiểu | `vj1007`, `thường`, `25d` | Hợp lệ, lưu dạng chuẩn `["VJ1007", "Thường", "25D"]` |
| 3. Trùng | Mã vé `vj1002` (đã check-in) | `Lỗi: Hành khách đã check-in: VJ1002` |
| | Ghế `31f` (đã có `31F`) | `Lỗi: Ghế 31F đã có người` |
| 4. Mời quá số khách | `0`, `5`, `x` khi còn 4 khách | `Lỗi: Số khách phải từ 1 đến 4` |
| | k đúng bằng số khách chờ | Mời hết, danh sách trống; xem thứ tự in `Không còn khách chờ` |
| 5. Không sửa danh sách | Xem thứ tự (chức năng 1) | Danh sách check-in vẫn `VJ1001, VJ1002, ..., VJ1006` |
| Mã vé sai | `VN1008`, `VJ12`, `VJ12345` | `Lỗi: Mã vé phải có dạng VJ và 4 chữ số` |
| Nhóm sai | `VIP` | `Lỗi: Nhóm phải là một trong: Hỗ trợ đặc biệt, SkyBoss, Thường` |
| Ghế sai | `0A`, `41A`, `12G`, `A12`, `12`, chuỗi rỗng | `Lỗi: Ghế phải gồm hàng 1-40 và chữ A-F, ví dụ 31F` |
| Menu sai | `6`, chữ, Enter trống | `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 4.` |

Thứ tự kiểm tra khi check-in: dạng mã vé → mã vé trùng → nhóm → dạng ghế → ghế trùng. Mọi kiểm tra chạy xong rồi mới thêm khách, nên lỗi không làm đổi danh sách.

Đề không nêu trường hợp mời khách khi danh sách đã trống; bài làm báo `Lỗi: Không còn khách chờ` (thay vì "từ 1 đến 0").

## 2. Luồng chương trình

```
passengers ← make_passengers()
LẶP mãi:
    in menu
    choice ← đọc lựa chọn, bỏ khoảng trắng hai đầu
    THỬ:
        NẾU choice = "1":
            NẾU danh sách trống: in "Không còn khách chờ"
            NGƯỢC LẠI: in từng dòng của boarding_order(passengers)
        NẾU choice = "2": đọc mã vé, nhóm, ghế; check_in(...); in "Đã check-in <mã>"
        NẾU choice = "3": đọc k; board(passengers, k); in "Mời lên máy bay: <mã>, <mã>"
        NẾU choice = "4": in "Còn <n> khách chờ. Tạm biệt!"; THOÁT vòng lặp
        CÒN LẠI: in "Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 4."
    NẾU có ValueError: in "Lỗi: <thông báo>"   (rồi quay lại menu)
```

Các hàm trong `len_may_bay.py` chỉ nhận tham số và trả kết quả hoặc ném `ValueError`; chỉ `main.py` gọi `input()` và `print()`.

`board` làm ba việc theo thứ tự: kiểm tra k, lấy k mã vé đầu của `boarding_order(passengers)`, rồi xóa các khách đó ngay trên list gốc.

## 3. Thiết kế khóa so sánh

Mỗi khách được đổi thành một bộ ba; khách có bộ ba **nhỏ hơn** thì lên máy bay trước:

```
khóa = (hạng nhóm, -hàng, chữ ghế)
```

| Thành phần | Cách tính | Ý nghĩa |
| --- | --- | --- |
| Hạng nhóm | Vị trí của nhóm trong `GROUPS`: Hỗ trợ đặc biệt = 0, SkyBoss = 1, Thường = 2 | Nhóm ưu tiên hơn có số nhỏ hơn |
| `-hàng` | Số hàng lấy từ `parse_seat`, **đổi dấu** | Hàng lớn (cuối máy bay) có số nhỏ hơn |
| Chữ ghế | Chữ A đến F | A đứng trước F |

**Hàng giảm dần trong khi hai tiêu chí kia tăng dần: làm thế nào?** Đổi dấu số hàng. Hàng 31 thành −31, hàng 12 thành −12; vì −31 < −12 nên khi cả bộ ba được xếp **tăng dần**, hàng 31 tự đứng trước hàng 12. Nhờ vậy cả ba tiêu chí cùng dùng một phép so sánh "nhỏ hơn", không cần viết nhánh riêng cho tiêu chí đi ngược.

Python so hai bộ ba lần lượt từng thành phần: so hạng nhóm trước; bằng nhau mới so `-hàng`; vẫn bằng mới so chữ ghế. Đúng thứ tự ưu tiên của đề.

Phải so hàng bằng **số**, không so chuỗi ghế: so chuỗi thì `"2A"` > `"12C"` (vì `"2"` > `"1"`), sai.

Khóa của 6 khách mẫu:

| Khách | Nhóm | Ghế | Khóa |
| --- | --- | --- | --- |
| VJ1001 | Thường | 12C | (2, −12, C) |
| VJ1002 | SkyBoss | 2A | (1, −2, A) |
| VJ1003 | Thường | 31F | (2, −31, F) |
| VJ1004 | Hỗ trợ đặc biệt | 18B | (0, −18, B) |
| VJ1005 | Thường | 31A | (2, −31, A) |
| VJ1006 | SkyBoss | 1C | (1, −1, C) |

Mỗi ghế chỉ có một khách nên không có hai khóa bằng nhau: thứ tự lên máy bay chỉ có một đáp án.

## 4. Giải thuật Insertion sort trên bản chép

### 4.1. Các bước

- **B1.** Tạo list mới `result`, chép từng khách `[mã vé, nhóm, ghế]` của `passengers` sang. Tính khóa của từng khách vào list `keys`. Gọi `n` là số khách.
- **B2.** Đặt `i = 1` (khách ở vị trí 0 coi như đã xếp).
- **B3.** Nếu `i ≥ n` thì sang B8.
- **B4.** Nhấc khách `result[i]` ra, gọi là `current`, khóa là `current_key`. Đặt `j = i - 1`.
- **B5.** Nếu `j ≥ 0` và `keys[j] > current_key`: dời khách ở vị trí `j` sang vị trí `j + 1`, giảm `j` đi 1, lặp lại B5.
- **B6.** Đặt `current` vào vị trí `j + 1`.
- **B7.** Tăng `i` lên 1, quay lại B3.
- **B8.** Trả `result`. Danh sách `passengers` không bị động tới.

Ở B5 chỉ dời khi khóa **lớn hơn hẳn**, nên gặp khách không lớn hơn là dừng ngay. Danh sách gần xếp xong thì mỗi lượt dừng sau một, hai phép so sánh: đây là lý do chọn Insertion sort cho danh sách check-in.

### 4.2. Lưu đồ

```
               ( Bắt đầu )
                    |
      result ← chép từng khách của passengers
      keys ← khóa của từng khách ;  n ← số khách ;  i ← 1
                    |
                    v
   +--------->  < i < n ? >----Sai----> Trả result ---> ( Kết thúc )
   |                | Đúng
   |                v
   |    current ← result[i] ;  current_key ← keys[i]
   |    j ← i - 1
   |                |
   |                v
   |     < j ≥ 0  và                          Sai
   |  +-> keys[j] > current_key ? >----------------+
   |  |             | Đúng                         |
   |  |             v                              v
   |  |  result[j+1] ← result[j]         result[j+1] ← current
   |  |  keys[j+1] ← keys[j]             keys[j+1] ← current_key
   |  |  j ← j - 1                                 |
   |  |             |                              v
   |  +-------------+                          i ← i + 1
   |                                               |
   +-----------------------------------------------+
```

### 4.3. Chạy tay trên 6 khách mẫu

Viết gọn mỗi khách bằng mã vé và khóa. Bản chép ban đầu:

```
VJ1001 (2,−12,C) | VJ1002 (1,−2,A) | VJ1003 (2,−31,F) | VJ1004 (0,−18,B) | VJ1005 (2,−31,A) | VJ1006 (1,−1,C)
```

| Lượt | Khách nhấc ra | So sánh (từ phải sang trái) | Số phép so sánh | List sau lượt |
| --- | --- | --- | --- | --- |
| i = 1 | VJ1002 (1,−2,A) | VJ1001 lớn hơn → dời; hết danh sách | 1 | **VJ1002, VJ1001**, VJ1003, VJ1004, VJ1005, VJ1006 |
| i = 2 | VJ1003 (2,−31,F) | VJ1001 (2,−12,C) lớn hơn → dời; VJ1002 không lớn hơn → dừng | 2 | **VJ1002, VJ1003, VJ1001**, VJ1004, VJ1005, VJ1006 |
| i = 3 | VJ1004 (0,−18,B) | VJ1001, VJ1003, VJ1002 đều lớn hơn → dời cả ba | 3 | **VJ1004, VJ1002, VJ1003, VJ1001**, VJ1005, VJ1006 |
| i = 4 | VJ1005 (2,−31,A) | VJ1001 lớn hơn → dời; VJ1003 (2,−31,F) lớn hơn → dời; VJ1002 không lớn hơn → dừng | 3 | **VJ1004, VJ1002, VJ1005, VJ1003, VJ1001**, VJ1006 |
| i = 5 | VJ1006 (1,−1,C) | VJ1001, VJ1003, VJ1005 lớn hơn → dời; VJ1002 (1,−2,A) không lớn hơn → dừng | 4 | **VJ1004, VJ1002, VJ1006, VJ1005, VJ1003, VJ1001** |

Phần in đậm là phần đã xếp. Tổng cộng 13 phép so sánh.

Ba chỗ thấy rõ từng tiêu chí:

- Lượt i = 3: VJ1004 thuộc nhóm hạng 0 nên vượt lên đầu, không cần xét ghế.
- Lượt i = 4: VJ1005 và VJ1003 cùng nhóm, cùng hàng 31; chữ A < F nên `31A` đứng trước `31F`.
- Lượt i = 5: VJ1006 và VJ1002 cùng SkyBoss; −2 < −1 nên hàng 2 đứng trước hàng 1.

Kết quả khớp màn hình mẫu:

```
1. VJ1004 | Hỗ trợ đặc biệt | ghế 18B
2. VJ1002 | SkyBoss | ghế 2A
3. VJ1006 | SkyBoss | ghế 1C
4. VJ1005 | Thường | ghế 31A
5. VJ1003 | Thường | ghế 31F
6. VJ1001 | Thường | ghế 12C
```

Danh sách check-in vẫn là VJ1001, VJ1002, VJ1003, VJ1004, VJ1005, VJ1006.

### 4.4. Số phép so sánh

- **Tốt nhất** (danh sách đã xếp sẵn): mỗi lượt 1 phép so sánh, tổng n − 1.
- **Xấu nhất** (danh sách ngược hẳn): lượt i tốn i phép so sánh, tổng n(n − 1)/2.

Với 6 khách: ít nhất 5, nhiều nhất 15; dữ liệu mẫu tốn 13.