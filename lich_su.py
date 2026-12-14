"""Lịch sử nghe gần đây: danh sách liên kết đôi, bài vừa nghe nằm ở đầu. Mỗi node giữ chuỗi "MÃ_BÀI - TÊN_BÀI"."""


class Node:
    def __init__(self, value):
        self.value = value
        self.prev = None
        self.next = None


class RecentHistory:
    def __init__(self, limit=4):
        self.head = None      # bài vừa nghe gần nhất
        self.tail = None      # bài nghe lâu nhất
        self.size = 0         # số bài trong lịch sử
        self.limit = limit    # số bài tối đa được giữ

    def _find(self, code):
        cur = self.head
        while cur is not None:
            if cur.value.split(" - ", 1)[0] == code:
                return cur
            cur = cur.next
        return None

    def _prepend(self, node):
        node.prev = None
        node.next = self.head         # nối node vào trước head cũ
        if self.head is not None:
            self.head.prev = node     # head cũ trỏ ngược về node mới
        else:
            self.tail = node          # danh sách rỗng -> node cũng là tail
        self.head = node
        self.size += 1

    def _detach(self, node):
        if node.prev is not None:
            node.prev.next = node.next  # sửa liên kết xuôi của node trước
        else:
            self.head = node.next       # gỡ ở đầu -> dời head

        if node.next is not None:
            node.next.prev = node.prev  # sửa liên kết ngược của node sau
        else:
            self.tail = node.prev       # gỡ ở cuối -> lùi tail

        node.prev = None
        node.next = None
        self.size -= 1

    def record(self, code, title):
        """Ghi nhận một lượt nghe. Trả về thông báo (xem đề, mục 2.1)."""
        clean_code = code.strip().upper()
        entry = f"{clean_code} - {title.strip()}"

        node = self._find(clean_code)
        if node is not None:
            if node is self.head:
                return f"Bài {clean_code} đang ở đầu lịch sử."
            self._detach(node)
            self._prepend(node)
            return f"Đã đưa lên đầu: {node.value}"

        self._prepend(Node(entry))
        if self.size > self.limit:
            oldest = self.tail
            self._detach(oldest)
            return f"Đã ghi: {entry} (bỏ bài cũ nhất: {oldest.value})"

        return f"Đã ghi: {entry}"

    def remove_song(self, code):
        """Xóa một bài khỏi lịch sử. Trả về thông báo (xem đề, mục 2.2)."""
        clean_code = code.strip().upper()
        node = self._find(clean_code)
        if node is None:
            return f"Không tìm thấy bài {clean_code} trong lịch sử."

        self._detach(node)
        return f"Đã xóa khỏi lịch sử: {node.value}"

    def to_lines(self):
        """Trả về list các dòng, bài vừa nghe gần nhất đứng trước (xem đề, mục 2.3)."""
        if self.head is None:
            return ["Chưa có lịch sử nghe."]
        lines, cur, i = [], self.head, 1
        while cur is not None:
            lines.append(f"{i}. {cur.value}")
            cur, i = cur.next, i + 1
        return lines

    def to_lines_oldest_first(self):
        """Trả về list các dòng, bài nghe lâu nhất đứng trước, đi từ tail theo prev (xem đề, mục 2.4)."""
        if self.tail is None:
            return ["Chưa có lịch sử nghe."]
        lines, cur, i = [], self.tail, 1
        while cur is not None:
            lines.append(f"{i}. {cur.value}")
            cur, i = cur.prev, i + 1
        return lines


if __name__ == "__main__":
    history = RecentHistory(limit=4)
    print(history.record("ZM001", "Bình minh trên phố"))
    print(history.record("  zm002 ", " Mưa đêm "))
    print(history.record("ZM003", "Đường về nhà"))
    print(history.record("zm001", "Bình minh trên phố"))
    print(history.record("ZM001", "Bình minh trên phố"))
    print(history.record("ZM004", "Phố cũ"))
    print(history.record("ZM005", "Gió qua thềm"))
    for line in history.to_lines():
        print(line)
    print("Từ cũ đến mới:")
    for line in history.to_lines_oldest_first():
        print(line)
    print("Số bài trong lịch sử:", history.size)
    print(history.remove_song("ZM999"))
    print(history.remove_song("zm003"))
    print(history.remove_song("ZM005"))
    for line in history.to_lines():
        print(line)
    print("Bài cũ nhất:", history.tail.value)