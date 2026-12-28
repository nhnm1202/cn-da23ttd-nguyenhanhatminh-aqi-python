"""Mục 4.5.3: R1 có hơn một phép tính đơn giản dùng cùng hai đầu vào không (Bảng 4.10)."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))      # để tìm thấy chung.py

from chung import *


def main():
    hoc, chon, cham = nap()
    r1 = rung_diem().fit(hoc["X2"], hoc["y"])
    cach = {"Mốc (x1)": lambda X: X[:, 0], "Trung bình bảy ngày (x2)": lambda X: X[:, 1],
            "Trung bình (x1 + x2) / 2": lambda X: X.mean(1), "R1": r1.predict}
    luu("4_5_3_phep_tinh", [
        dict(cach=ten, MAE_2024=MAE(chon, f(chon["X2"])), MAE_2025=MAE(cham, f(cham["X2"])),
             R2_2025=cham_doan_diem(cham["y"], f(cham["X2"]))["R2"], MacroF1_2025=MacroF1(cham, doi_sang_muc(f(cham["X2"]))))
        for ten, f in cach.items()])
    luu("4_5_3_khoang_tin_cay", [dict(so_sanh="MAE: R1 - trung bình", **khoang_tin_cay(cham, r1.predict(cham["X2"]), cham["X2"].mean(1)))])


if __name__ == "__main__":
    main()
