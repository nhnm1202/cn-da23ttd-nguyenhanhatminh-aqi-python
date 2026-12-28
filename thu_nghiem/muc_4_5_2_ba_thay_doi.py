"""Mục 4.5.2: giới hạn AQI ở 500, tăng từ 2 lên 10 đặc trưng, thêm trọng số lớp (Bảng 4.8 và 4.9).

Cấu hình được chọn bằng năm 2024. Năm 2025 luôn chấm bằng AQI gốc.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))      # để tìm thấy chung.py

from chung import *

XET = {"X2": 1.0, "X10": "sqrt"}      # mười đặc trưng thì mỗi câu hỏi chỉ xét ngẫu nhiên ba đặc trưng


def main():
    hoc, chon, cham = nap()
    y500 = np.minimum(hoc["y"], 500)

    dong = []
    for X in ("X2", "X10"):
        for ten, y in (("không", hoc["y"]), ("500", y500)):
            for sau, la in BON_CAP:
                r = rung_diem(sau, la, XET[X]).fit(hoc[X], y)
                dong.append(dict(dac_trung=X[1:], gioi_han=ten, sau=sau, la=la, MAE_2024=MAE(chon, r.predict(chon[X])), MAE_2025=MAE(cham, r.predict(cham[X]))))
    luu("4_5_2_doan_diem", dong)

    dong = []
    for X in ("X2", "X10"):
        for ts in (None, "balanced"):
            for sau, la in BON_CAP:
                k = rung_muc(sau, la, XET[X], ts).fit(hoc[X], hoc["muc"])
                p = k.predict(cham[X])
                dong.append(dict(dac_trung=X[1:], trong_so="có" if ts else "không", sau=sau, la=la,
                                 MacroF1_2024=MacroF1(chon, k.predict(chon[X])), MacroF1_2025=MacroF1(cham, p), **phat_hien(cham, p)))
    luu("4_5_2_doan_muc", dong)

    # So công bằng: giữ mọi tham số của R1, chỉ đổi 2 đặc trưng thành 10
    luu("4_5_2_chi_doi_dac_trung", [
        dict(gioi_han=ten, dac_trung=X[1:], MAE_2025=MAE(cham, rung_diem().fit(hoc[X], y).predict(cham[X])))
        for ten, y in (("không", hoc["y"]), ("500", y500)) for X in ("X2", "X10")])


if __name__ == "__main__":
    main()
