"""Chạy lại toàn bộ đồ án từ dữ liệu EPA gốc.

    python chay_lai_tu_dau.py            bước 1 đến 4, rồi so với báo cáo
    python chay_lai_tu_dau.py day_du     thêm bước 5 (cây quyết định, SVM...), lâu hơn

Kết quả của các bước được chạy sẽ bị xóa và tạo lại. Không sửa gì trong du_lieu.
Khi không chạy bước 5, kết quả cũ của bước 5 (nếu có) được giữ lại cho trang web.
"""
import shutil
import sys
import time

sys.dont_write_bytecode = True
sys.stdout.reconfigure(encoding="utf-8", errors="replace")

import buoc_1_tao_mau
import buoc_2_huan_luyen
import buoc_3_du_bao_2025
import buoc_4_cham_diem
import so_voi_bao_cao
from dung_chung import BO_MAU, CHAM_DIEM, DU_BAO, MO_HINH, THU_THEM

if __name__ == "__main__":
    day_du = sys.argv[1:] == ["day_du"]
    if sys.argv[1:] and not day_du:
        raise SystemExit(__doc__)
    bat_dau = time.perf_counter()
    for thu_muc in [BO_MAU, MO_HINH, DU_BAO, CHAM_DIEM] + ([THU_THEM] if day_du else []):
        if thu_muc.exists():
            shutil.rmtree(thu_muc)
    print("Đã xóa kết quả cũ. Bắt đầu lại từ đầu.\n")
    for buoc in (buoc_1_tao_mau, buoc_2_huan_luyen, buoc_3_du_bao_2025, buoc_4_cham_diem):
        buoc.main()
        print()
    if day_du:
        import buoc_5_thu_them
        buoc_5_thu_them.main()
        print()
    so_voi_bao_cao.main(kem_buoc_5=day_du)
    print(f"\nXong sau {time.perf_counter() - bat_dau:.0f} giây. Mở trang web bằng lệnh: python app.py")
