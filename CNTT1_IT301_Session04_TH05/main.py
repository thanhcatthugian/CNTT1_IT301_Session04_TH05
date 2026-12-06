"""Chương trình menu dòng lệnh lịch sử ví ZaloPay. Chạy: python main.py"""
from vi_dien_tu import RECURSION_SAFE, make_txs, make_big_txs, money, balance, largest_spend, add_tx, benchmark, recursion_fails

SIZES = (200, 400, 800)


def show_menu():
    """Có sẵn. In menu chính."""
    print()
    print("===== ZALOPAY - LỊCH SỬ VÍ =====")
    print("1. Xem số dư và khoản chi lớn nhất")
    print("2. Nạp hoặc chi")
    print("3. Nạp lịch sử dài (giả lập)")
    print("4. Đo đệ quy và vòng lặp")
    print("5. Thoát")


def summary(txs):
    """Chức năng 1: in "Số dư: <tiền> (tính bằng <cách>, <n> giao dịch)" và khoản chi lớn nhất."""
    n = len(txs)
    finance, way = balance(txs)
    print(f"Số dư: {money(finance)} (tính bằng {way}, {n} giao dịch)")
    if n <= RECURSION_SAFE:
        max_spent = largest_spend(txs)
        if max_spent is not None:
            print(f"Khoản chi lớn nhất: {max_spent[0]} {money(max_spent[2])}")


def in_or_out(txs):
    """Chức năng 2: đọc loại và số tiền, ghi giao dịch hoặc in lỗi."""
    try:
        kind = input("Loại (NAP/CHI): ")
        amount = input("Số tiền (đồng): ")
        new_trade = add_tx(txs, kind, amount)
        finance = balance(txs)[0]
        print(f"Đã ghi {new_trade[0]}. Số dư: {money(finance)}")
    except ValueError as b:
        print(f"Lỗi: {b}")


def large_data_simulator(txs):
    """Chức năng 3: nạp thêm 20.000 giao dịch giả lập vào lịch sử hiện tại."""
    txs.extend(make_big_txs(20000))
    print(f"Đã nạp lịch sử {len(txs)} giao dịch.")


def benchmark_menu():
    """Chức năng 4: bảng thời gian với n = 200, 400, 800 và kết quả thử đệ quy với 5.000 giao dịch."""
    data = benchmark(SIZES)
    print("n | đệ quy (ms) | vòng lặp (ms)")
    for i in range(len(SIZES)):
        print(f"{data[i][0]} | {data[i][1]} | {data[i][2]}")
    if recursion_fails(5000):
        print("Đệ quy với 5000 giao dịch: gặp RecursionError")


def main():
    """Vòng lặp menu: đọc lựa chọn 1-5; lựa chọn sai in thông báo và hỏi lại."""
    txs = make_txs()
    while True:
        show_menu()
        try:
            decision = int(input("Chọn chức năng (1-5): "))
            match decision:
                case 1:
                    summary(txs)
                case 2:
                    in_or_out(txs)
                case 3:
                    large_data_simulator(txs)
                case 4:
                    benchmark_menu()
                case 5:
                    print("Đã đăng xuất ví. Tạm biệt!")
                    break
                case _:
                    print("Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.")
        except ValueError:
            print("Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.")


if __name__ == "__main__":
    main()