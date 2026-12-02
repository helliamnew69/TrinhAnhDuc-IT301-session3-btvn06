"""Chương trình menu dòng lệnh đối soát VNPAY. Chạy: python main.py"""
from doi_soat import make_books, money, add_tx, summary, reconcile_v1, reconcile_v2, benchmark

SIZES = (1000, 2000, 4000)


def show_menu():
    """Có sẵn. In menu chính."""
    print()
    print("===== VNPAY - ĐỐI SOÁT CUỐI NGÀY =====")
    print("1. Xem tóm tắt hai sổ")
    print("2. Thêm giao dịch")
    print("3. Đối soát")
    print("4. Đo so sánh hai giải pháp")
    print("5. Thoát")


def print_result(result):
    """In ba nhóm kết quả đối soát; nhóm rỗng in "(không có)"."""
    chi_he_thong, chi_ngan_hang, lech_tien = result
    if chi_he_thong:
        for ma in chi_he_thong:
            print("Chỉ có ở hệ thống:", ma)
    else:
        print("Chỉ có ở hệ thống: (không có)")
    if chi_ngan_hang:
        for ma in chi_ngan_hang:
            print("Chỉ có ở ngân hàng:", ma)
    else:
        print("Chỉ có ở ngân hàng: (không có)")
    if lech_tien:
        for ma, tien_he_thong, tien_ngan_hang in lech_tien:
            print(f"Lệch số tiền: {ma} hệ thống {money(tien_he_thong)}, ngân hàng {money(tien_ngan_hang)}")
    else:
        print("Lệch số tiền: (không có)")


def add_menu(system, bank):
    """Chức năng 2, menu phụ: 1 sổ hệ thống, 2 sao kê ngân hàng; hỏi mã và số tiền."""
    print("1. Sổ hệ thống  2. Sao kê ngân hàng")
    lua_chon = input("Chọn sổ: ").strip()
    if lua_chon == "1":
        so = system
    elif lua_chon == "2":
        so = bank
    else:
        print("Lựa chọn không hợp lệ.")
        return
    ma = input("Mã giao dịch: ")
    so_tien = input("Số tiền: ")
    try:
        giao_dich = add_tx(so, ma, so_tien)
        print(f"Đã thêm {giao_dich[0]} {money(giao_dich[1])}. Sổ có {len(so)} giao dịch.")
    except ValueError as loi:
        print("Lỗi:", loi)


def reconcile_menu(system, bank):
    """Chức năng 3, menu phụ: chọn giải pháp 1 hoặc 2 rồi in kết quả."""
    print("1. Giải pháp 1  2. Giải pháp 2")
    lua_chon = input("Chọn giải pháp: ").strip()
    if lua_chon == "1":
        print_result(reconcile_v1(system, bank))
    elif lua_chon == "2":
        print_result(reconcile_v2(system, bank))
    else:
        print("Lựa chọn không hợp lệ.")


def benchmark_menu():
    """Chức năng 4: in bảng thời gian hai giải pháp với n = 1.000, 2.000, 4.000."""
    print("n | giải pháp 1 (ms) | giải pháp 2 (ms)")
    truoc_v1 = truoc_v2 = None
    for n, ms_v1, ms_v2 in benchmark(SIZES):
        # Tỉ lệ so với n trước đó in ngay sau số đo, như màn hình mẫu của đề.
        v1 = f"{ms_v1:.2f}" + ("" if truoc_v1 is None else f" (x{ms_v1 / truoc_v1:.1f})")
        v2 = f"{ms_v2:.2f}" + ("" if truoc_v2 is None else f" (x{ms_v2 / truoc_v2:.1f})")
        print(f"{n} | {v1} | {v2}")
        truoc_v1, truoc_v2 = ms_v1, ms_v2


def main():
    """Vòng lặp menu: đọc lựa chọn 1-5; lựa chọn sai in thông báo và hỏi lại."""
    system, bank = make_books()
    while True:
        show_menu()
        try:
            lua_chon = input("Chọn chức năng (1-5): ").strip()
        except EOFError:
            break
        if lua_chon == "1":
            so_giao_dich, tong = summary(system)
            print(f"Hệ thống: {so_giao_dich} giao dịch, tổng {money(tong)}")
            so_giao_dich, tong = summary(bank)
            print(f"Ngân hàng: {so_giao_dich} giao dịch, tổng {money(tong)}")
        elif lua_chon == "2":
            add_menu(system, bank)
        elif lua_chon == "3":
            reconcile_menu(system, bank)
        elif lua_chon == "4":
            benchmark_menu()
        elif lua_chon == "5":
            print("Đã lưu biên bản đối soát. Tạm biệt!")
            break
        else:
            print("Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.")


if __name__ == "__main__":
    main()
