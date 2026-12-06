"""Chương trình menu dòng lệnh lịch sử ví ZaloPay. Chạy: python main.py"""
from vi_dien_tu import make_txs, make_big_txs, money, balance, largest_spend, add_tx, benchmark, recursion_fails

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
    finance = balance(txs)[0]
    case = balance(txs)[1]
    if case is True:
        way = "De quy"
    elif case is False:
        way = "Vong lap"
    max_spent = largest_spend(txs)
    while True:
        try:
            decision = int(input("""===== ZALOPAY - SO DU & KHOAN CHI LON NHAT =====
1. Xem so du
2. Khoan chi lon nhat
3.Ve menu chinh
Nhap lua chon: """))
            match decision:
                case 1:
                    print(f"Số dư: {finance} (tính bằng {way}, {n} giao dịch")
                case 2:
                    print(f" Khoản chi lớn nhất: {max_spent}")
                case 3:
                    print("Dang ve menu chinh")
                    break
                case _:
                    print("Chi chon so nguyen tu 1-3")
        except ValueError:
            print("Chi chon so nguyen tu 1-3")
def in_or_out(txs):
    try: 
        kind = input("Nhap loai thu chi: ").strip()
        amount = int(input("Nhap so tien: "))
        print(add_tx(txs,kind,amount))
    except ValueError as b:
        print(f"Loi: {b}")

def large_data_simulator():
    print(make_big_txs(200000))

def benchmark_menu():
    """Chức năng 4: bảng thời gian với n = 200, 400, 800 và kết quả thử đệ quy với 5.000 giao dịch."""
    data = benchmark(SIZES,5000)
    print("n | đệ quy (ms) | vòng lặp (ms)")
    for i in range(len(SIZES)):
        print(f"{data[i][0]} | {data[i][1]} | {data[i][2]}")
    if recursion_fails(5000):
        print(f"Đệ quy với 5000 giao dịch: gặp RecursionError")

def main():
    """Vòng lặp menu: đọc lựa chọn 1-5; lựa chọn sai in thông báo và hỏi lại."""
    while True:
        show_menu()
        try:
            decision = int(input("Nhap lua chon: "))
            match decision:
                case 1:
                    summary(make_txs())
                case 2:
                    in_or_out(make_txs())
                case 3:
                    large_data_simulator()
                case 4:
                    benchmark_menu()
                case 5:
                    print("Thanks for using")
                    break
                case _:
                    print("Chi chon so nguyen tu 1-5")
        except ValueError:
            print("Chi chon so nguyen tu 1-5")

if __name__ == "__main__":
    main()
