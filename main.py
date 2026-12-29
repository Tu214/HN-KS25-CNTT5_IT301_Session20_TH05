"""Menu dòng lệnh BIDV Statement CLI."""
from sao_ke import Statement, make_rows, money, benchmark


def show_menu():
    """Có sẵn. In menu chính."""
    print()
    print("===== BIDV - SAO KÊ TÀI KHOẢN =====")
    print("1. Xem sao kê")
    print("2. Thêm giao dịch")
    print("3. Tra giao dịch theo khoảng ngày")
    print("4. Đo so sánh hai cách tra")
    print("5. Thoát")


def show_rows(rows):
    """In các giao dịch theo thứ tự đang lưu."""
    for date_value, code, amount, note in rows:
        print("%s | %s | %s | %s" %
              (date_value, code, money(amount), note))


def main():
    """Chạy menu; lỗi một thao tác không làm dừng chương trình."""
    statement = Statement(make_rows())
    while True:
        show_menu()
        try:
            choice = input("Chọn chức năng (1-5): ").strip()
        except EOFError:
            break
        if choice == "1":
            show_rows(statement.rows)
        elif choice == "2":
            try:
                date_text = input("Ngày (YYYY-MM-DD): ")
                amount_text = input("Số tiền (âm là tiền ra): ")
                note = input("Nội dung: ")
                code, position = statement.add(date_text, amount_text, note)
                print("Đã thêm %s ở vị trí %d" % (code, position))
            except ValueError as error:
                print("Lỗi: " + str(error))
        elif choice == "3":
            try:
                start_text = input("Từ ngày (YYYY-MM-DD): ")
                end_text = input("Đến ngày (YYYY-MM-DD): ")
                selected = statement.period(start_text, end_text)
                show_rows(selected)
                count, income, expense = statement.summary(start_text, end_text)
                print("Có %d giao dịch | tiền vào %s | tiền ra %s" %
                      (count, money(income), money(expense)))
            except ValueError as error:
                print("Lỗi: " + str(error))
        elif choice == "4":
            print("n | duyệt cả sổ (ms) | bisect (ms)")
            for count, scan_ms, bisect_ms in benchmark():
                print("%d | %.2f | %.2f" % (count, scan_ms, bisect_ms))
        elif choice == "5":
            print("Sổ có %d giao dịch. Tạm biệt!" % len(statement.rows))
            break
        else:
            print("Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.")


if __name__ == "__main__":
    main()
