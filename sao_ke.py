"""Sao kê BIDV: lưu ngày song song và tra khoảng bằng bisect."""
from bisect import bisect_left, bisect_right
from datetime import datetime
import random
import time


def make_rows():
    """Có sẵn. Dữ liệu mẫu."""
    return [("2026-12-01", "GD0001", 15000000, "Nhận lương"),
            ("2026-12-01", "GD0002", -350000, "Thanh toán điện"),
            ("2026-12-03", "GD0003", -1200000, "Chuyển khoản"),
            ("2026-12-05", "GD0004", -89000, "Mua sắm online"),
            ("2026-12-05", "GD0005", 2000000, "Nhận chuyển khoản"),
            ("2026-12-05", "GD0006", -45000, "Cà phê"),
            ("2026-12-08", "GD0007", -5000000, "Gửi tiết kiệm"),
            ("2026-12-10", "GD0008", -150000, "Nạp điện thoại")]


def money(value):
    """Có sẵn. Định dạng số tiền."""
    return "{:,}".format(value).replace(",", ".") + "đ"


def check_date(text):
    """Có sẵn. Kiểm tra và trả ngày dạng YYYY-MM-DD."""
    value = text.strip()
    try:
        if len(value) != 10 or len(value.split("-")) != 3:
            raise ValueError
        datetime.strptime(value, "%Y-%m-%d")
    except ValueError:
        raise ValueError("Ngày phải có dạng YYYY-MM-DD")
    return value


def period_scan(rows, start, end):
    """Có sẵn. Bản cũ duyệt toàn bộ sổ."""
    return [row for row in rows if start <= row[0] <= end]


class Statement:
    """Sổ giao dịch với rows và dates luôn đồng bộ theo ngày."""

    def __init__(self, rows=()):
        self.rows = list(rows)
        self.dates = [row[0] for row in self.rows]
        self.next_no = max((int(row[1][2:]) for row in self.rows), default=0) + 1

    def add(self, date_text, amount_text, note):
        """Kiểm tra dữ liệu rồi chèn sau giao dịch cùng ngày."""
        date_value = check_date(date_text)
        raw_amount = amount_text.strip()
        if not raw_amount or not raw_amount.lstrip("+-").isdigit():
            raise ValueError("Số tiền phải là số nguyên khác 0, từ -500000000 đến 500000000")
        amount = int(raw_amount)
        if amount == 0 or not -500000000 <= amount <= 500000000:
            raise ValueError("Số tiền phải là số nguyên khác 0, từ -500000000 đến 500000000")
        note_value = note.strip()
        if not 1 <= len(note_value) <= 30:
            raise ValueError("Nội dung phải có từ 1 đến 30 ký tự")
        position = bisect_right(self.dates, date_value)
        code = "GD%04d" % self.next_no
        self.rows.insert(position, (date_value, code, amount, note_value))
        self.dates.insert(position, date_value)
        self.next_no += 1
        return code, position

    def bounds(self, start_text, end_text):
        """Trả hai mốc lát cắt cho khoảng ngày đóng, không duyệt list."""
        start = check_date(start_text)
        end = check_date(end_text)
        if start > end:
            raise ValueError("Khoảng ngày không hợp lệ: %s - %s" % (start, end))
        return bisect_left(self.dates, start), bisect_right(self.dates, end)

    def period(self, start_text, end_text):
        """Trả list giao dịch mới trong khoảng ngày."""
        left, right = self.bounds(start_text, end_text)
        return self.rows[left:right]

    def summary(self, start_text, end_text):
        """Trả số lượng, tiền vào và tiền ra."""
        selected = self.period(start_text, end_text)
        income = sum(row[2] for row in selected if row[2] > 0)
        expense = sum(row[2] for row in selected if row[2] < 0)
        return len(selected), income, expense


def fake_rows(rng, count):
    """Có sẵn. Sinh sổ giả xếp theo ngày."""
    days = sorted("2026-%02d-%02d" % (rng.randint(1, 12), rng.randint(1, 28))
                  for _ in range(count))
    return [(day, "GD%06d" % index,
             rng.choice((-1, 1)) * rng.randint(1, 500) * 1000, "x")
            for index, day in enumerate(days)]


def benchmark(sizes=(20000, 40000, 80000), queries=200):
    """Đo cùng các khoảng ngày cho cách duyệt sổ và cách bisect."""
    rng = random.Random(20)
    results = []
    for count in sizes:
        rows = fake_rows(rng, count)
        statement = Statement(rows)
        pairs = []
        for _ in range(queries):
            first = "2026-%02d-%02d" % (rng.randint(1, 12), rng.randint(1, 28))
            last = "2026-%02d-%02d" % (rng.randint(1, 12), rng.randint(1, 28))
            pairs.append((min(first, last), max(first, last)))
        started = time.perf_counter()
        for first, last in pairs:
            period_scan(rows, first, last)
        scan_ms = (time.perf_counter() - started) * 1000
        started = time.perf_counter()
        for first, last in pairs:
            left, right = statement.bounds(first, last)
            statement.rows[left:right]
        bisect_ms = (time.perf_counter() - started) * 1000
        results.append((count, round(scan_ms, 2), round(bisect_ms, 2)))
    return results
