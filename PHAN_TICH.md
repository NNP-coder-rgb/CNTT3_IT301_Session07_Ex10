# Phân tích và thiết kế: lịch sử "Nghe gần đây"

## 1. Input / Output

| Chức năng                 | Đầu vào (kiểu dữ liệu) | Trả về khi hợp lệ                                          | Trả về trong các bẫy                                                                                                                                                   |
| ------------------------- | ---------------------- | ---------------------------------------------------------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `record(code, title)`     | str                    | str: "Đã ghi: MÃ_BÀI - TÊN_BÀI" (bài mới, chưa vượt limit) | Bẫy 1: strip + upper rồi xử lý như thường. Bẫy 2: Đã đưa lên đầu: MÃ - TÊN. Bẫy 3: Bài MÃ đang ở đầu lịch sử. Bẫy 4: Đã ghi: MÃ - TÊN (bỏ bài cũ nhất: MÃ_CŨ - TÊN_CŨ) |
| `remove_song(code)`       | str                    | "Đã xóa khỏi lịch sử: MÃ - TÊN"                            | Không tìm thấy , Ở đầu/cuối/duy nhất: cập nhật                                                                                                                         |
| `to_lines()`              | Không có               | list[str] đánh số từ 1 (head -> next)                      | Rỗng: ["Chưa có lịch sử nghe."].                                                                                                                                       |
| `to_lines_oldest_first()` | Không có               | list[str] đánh số từ 1 (tail -> prev)                      | Rỗng: ["Chưa có lịch sử nghe."].                                                                                                                                       |

## 2. Giải pháp

Cách tổ chức mã để không lặp các đoạn sửa liên kết:

Tách các thao tác lặp lại thành các phương thức phụ (helper methods) dùng chung cho cả record và remove_song:

record và remove_song đều phải gỡ node, record có hai chỗ chèn vào đầu. Để không viết lặp đoạn sửa liên kết, tách thành các phương thức phụ:

\_normalize_code(code): strip().upper().
\_extract_code(value): lấy phần mã trước " - ".
\_find_node(code): duyệt từ head theo next tìm node trùng mã (O(n)).
\_detach_node(node): gỡ node bất kỳ trong O(1), xử lý đủ 4 vị trí, giảm size. Dùng ở 3 nơi: nghe lại bài cũ, bỏ bài ở tail khi vượt limit, remove_song.
\_prepend_node(node): chèn node đã tách rời vào đầu trong O(1), xử lý cả danh sách rỗng, tăng size. Dùng ở 2 nơi: nhấc bài cũ lên đầu và thêm bài mới.

Hình vẽ bốn trường hợp gỡ node và các liên kết phải sửa:
Ở đầu (A): None <- [A] <-> [B] <-> [C] -> None ==> None <- [B] <-> [C] -> None
Ở giữa (B): None <- [A] <-> [B] <-> [C] -> None ==> None <- [A] <-> [C] -> None
Ở cuối (C): None <- [A] <-> [B] <-> [C] -> None ==> None <- [A] <-> [B] -> None
Duy nhất (A): None <- [A] -> None ==> (rỗng: head = tail = None)

| Trường hợp    | Liên kết phải sửa                                                                          |
| ------------- | ------------------------------------------------------------------------------------------ |
| Node ở đầu    | head = node.next; node.next.prev = None; node.prev = None; node.next = None                |
| Node ở giữa   | node.prev.next = node.next; node.next.prev = node.prev; node.prev = None; node.next = None |
| Node ở cuối   | tail = node.prev; node.prev.next = None; node.prev = None; node.next = None                |
| Node duy nhất | head = None; tail = None; node.prev = None; node.next = None                               |

## 3. Mã giả của record (đủ bốn nhánh)

record(code, title):
code = strip(code).upper()
title = strip(title) # Nhánh 3: đang ở đầu
if head != None and mã(head) == code:
return "Bài {code} đang ở đầu lịch sử."
node = find_node(code) # O(n) # Nhánh 2: nghe lại
if node != None:
detach_node(node) # O(1)
prepend_node(node) # O(1)
return "Đã đưa lên đầu: {node.value}" # Nhánh 1: bài mới
new = Node("{code} - {title}")
prepend_node(new) # O(1)
message = "Đã ghi: {new.value}" # Nhánh 4: vượt giới hạn
if size > limit:
oldest = tail
detach_node(oldest) # O(1)
message += " (bỏ bài cũ nhất: {oldest.value})"
return message

## 4. Big-O thời gian (n là số bài trong lịch sử)

| Chức năng               | Big-O | Lý do                                                                |
| ----------------------- | ----- | -------------------------------------------------------------------- |
| `record`                | O(n)  | Phải duyệt \_find_node để biết bài đã có chưa; các bước còn lại O(1) |
| `remove_song`           | O(n)  | Tìm node theo mã O(n), gỡ node O(1)                                  |
| `to_lines`              | O(n)  | Duyệt n node một lần                                                 |
| `to_lines_oldest_first` | O(n)  | Duyệt n node một lần                                                 |

Trong record: bước O(n) là tìm kiếm node đã tồn tại theo mã bài (\_find_node), bước O(1) là gỡ node khỏi vị trí cũ (\_detach_node), chèn node vào đầu danh sách (\_prepend_node), và bỏ bài cũ nhất ở tail khi vượt giới hạn (\_detach_node(self.tail)).
