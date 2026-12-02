"""Nghiệp vụ đối soát giao dịch cuối ngày giữa hệ thống cổng thanh toán VNPAY và sao kê ngân hàng.

Mỗi giao dịch là một list: [mã giao dịch, số tiền (đồng)]. Trong mỗi sổ, mã không trùng nhau;
thứ tự trong sổ là thứ tự ghi nhận, không xếp theo mã.
"""
import timeit

SAMPLE_SYSTEM = [["VP1001", 150000], ["VP1002", 2300000], ["VP1003", 89000], ["VP1005", 560000], ["VP1006", 1200000]]
SAMPLE_BANK = [["VP1006", 1200000], ["VP1001", 150000], ["VP1003", 98000], ["VP1004", 45000], ["VP1002", 2300000]]


def make_books():
    """Có sẵn. Trả về (bản sao sổ hệ thống, bản sao sao kê ngân hàng)."""
    return [tx[:] for tx in SAMPLE_SYSTEM], [tx[:] for tx in SAMPLE_BANK]


def make_big_books(n):
    """Có sẵn. Hai sổ giả lập khoảng n giao dịch, có vài giao dịch thiếu và lệch tiền, thứ tự xáo trộn."""
    system = [[f"VP{(k * 7919) % (n + 17):07d}", 10000 + k] for k in range(n)]
    bank = [[code, amount + (1 if k % 97 == 0 else 0)] for k, (code, amount) in enumerate(system) if k % 50]
    bank.reverse()
    return system, bank


def money(amount):
    """Có sẵn. 2300000 -> "2.300.000đ"."""
    return f"{amount:,}".replace(",", ".") + "đ"


def add_tx(book, code_text, amount_text):
    """Thêm giao dịch vào cuối sổ, trả về giao dịch. Lỗi (sổ giữ nguyên):
    "Mã giao dịch phải gồm VP và 4 chữ số trở lên", "Mã <MÃ> đã có trong sổ", "Số tiền phải là số nguyên dương"."""
    ma = code_text.strip().upper()
    if len(ma) < 6 or not ma.startswith("VP") or not ma[2:].isdigit():
        raise ValueError("Mã giao dịch phải gồm VP và 4 chữ số trở lên")
    for giao_dich in book:
        if giao_dich[0].upper() == ma:
            raise ValueError(f"Mã {ma} đã có trong sổ")
    so_tien_text = amount_text.strip()
    # Kiểm tra tiền sau cùng để mọi dữ liệu sai đều không chạm vào sổ.
    if not so_tien_text.isdigit() or int(so_tien_text) == 0:
        raise ValueError("Số tiền phải là số nguyên dương")
    giao_dich_moi = [ma, int(so_tien_text)]
    book.append(giao_dich_moi)
    return giao_dich_moi


def summary(book):
    """(số giao dịch, tổng tiền)."""
    tong = 0
    for giao_dich in book:
        tong += giao_dich[1]
    return len(book), tong


def _amount_in(book, code):
    """Tiền của giao dịch có mã code trong sổ, hoặc None nếu không có."""
    for giao_dich in book:
        if giao_dich[0] == code:
            return giao_dich[1]
    return None


def reconcile_v1(system, bank):
    """Giải pháp 1. Trả về bộ (mã chỉ có ở hệ thống, mã chỉ có ở ngân hàng, list bộ (mã, tiền hệ thống, tiền ngân hàng)
    của các giao dịch lệch tiền); ba list đều xếp tăng dần theo mã; không làm đổi system, bank."""
    # Cách cũ: với mỗi giao dịch, quét toàn bộ sổ bên kia để tìm mã tương ứng -> O(n*m).
    chi_he_thong = []
    for giao_dich in system:
        if _amount_in(bank, giao_dich[0]) is None:
            chi_he_thong.append(giao_dich[0])
    chi_ngan_hang = []
    for giao_dich in bank:
        if _amount_in(system, giao_dich[0]) is None:
            chi_ngan_hang.append(giao_dich[0])
    lech_tien = []
    for giao_dich in system:
        tien_ngan_hang = _amount_in(bank, giao_dich[0])
        if tien_ngan_hang is not None and tien_ngan_hang != giao_dich[1]:
            lech_tien.append((giao_dich[0], giao_dich[1], tien_ngan_hang))
    return sorted(chi_he_thong), sorted(chi_ngan_hang), sorted(lech_tien)


def reconcile_v2(system, bank):
    """Giải pháp 2: cùng đầu ra với reconcile_v1, cách làm khác và nhanh hơn rõ rệt khi sổ lớn."""
    # Cách mới: tra cứu bằng bảng băm (dict) nên mỗi giao dịch chỉ cần một lần tra -> O(n + m).
    tien_ngan_hang = {giao_dich[0]: giao_dich[1] for giao_dich in bank}
    ma_he_thong = {giao_dich[0] for giao_dich in system}
    chi_he_thong = []
    lech_tien = []
    for giao_dich in system:
        ma, tien_he_thong = giao_dich[0], giao_dich[1]
        if ma not in tien_ngan_hang:
            chi_he_thong.append(ma)
        elif tien_ngan_hang[ma] != tien_he_thong:
            lech_tien.append((ma, tien_he_thong, tien_ngan_hang[ma]))
    chi_ngan_hang = [ma for ma in tien_ngan_hang if ma not in ma_he_thong]
    return sorted(chi_he_thong), sorted(chi_ngan_hang), sorted(lech_tien)


def benchmark(sizes, number=1):
    """Với từng n trong sizes, trên make_big_books(n): đo bằng timeit thời gian một lần reconcile_v1 và reconcile_v2 (ms).
    Trả về list bộ (n, ms giải pháp 1, ms giải pháp 2)."""
    ket_qua = []
    for n in sizes:
        system, bank = make_big_books(n)
        ms_v1 = timeit.timeit(lambda: reconcile_v1(system, bank), number=number) / number * 1000
        ms_v2 = timeit.timeit(lambda: reconcile_v2(system, bank), number=number) / number * 1000
        ket_qua.append((n, ms_v1, ms_v2))
    return ket_qua
