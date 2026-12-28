"""Mục 4.6: cây quyết định và SVM (Bảng 4.12, 4.13 và 4.14). SVM học chậm, cả chương trình mất hơn 10 phút."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))      # để tìm thấy chung.py

from sklearn.ensemble import HistGradientBoostingRegressor
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.svm import SVC, SVR
from sklearn.tree import DecisionTreeClassifier, DecisionTreeRegressor

from chung import *

HAI_NGAY = {"Mariposa 01/01/2025": ("043", "2025-01-01"), "Tehama 06/02/2025": ("103", "2025-02-06")}


def main():
    hoc, chon, cham = nap()
    X = hoc["X2"]
    chuan_hoa = lambda m: make_pipeline(StandardScaler(), m)     # SVM dựa trên khoảng cách nên cần chuẩn hóa

    # Đoán điểm
    cach = {"R1": rung_diem()}
    cach |= {f"Cây, sâu {s}, lá {l}": DecisionTreeRegressor(max_depth=s, min_samples_leaf=l, random_state=42) for s, l in BON_CAP}
    cach |= {f"SVM, C = {C}": chuan_hoa(SVR(C=C, cache_size=1500)) for C in (0.1, 1, 10)}
    # Cùng một loại mô hình, chỉ đổi cách phạt sai số khi học
    cach |= {f"Tăng cường gradient, phạt {t}": HistGradientBoostingRegressor(loss=l, max_depth=6, min_samples_leaf=20, early_stopping=False, random_state=42)
             for t, l in (("bình phương", "squared_error"), ("độ lớn", "absolute_error"))}
    doan = {"Mốc": (chon["X2"][:, 0], cham["X2"][:, 0]), "Trung bình (x1 + x2) / 2": (chon["X2"].mean(1), cham["X2"].mean(1))}
    for ten, m in cach.items():
        m.fit(X, hoc["y"])
        doan[ten] = m.predict(chon["X2"]), m.predict(cham["X2"])
        print("   đã học", ten, flush=True)
    luu("4_6_doan_diem", [dict(cach=t, MAE_2024=MAE(chon, a), R2_2024=cham_doan_diem(chon["y"], a)["R2"], MAE_2025=MAE(cham, b),
                               R2_2025=cham_doan_diem(cham["y"], b)["R2"], MacroF1_quy_doi_2025=MacroF1(cham, doi_sang_muc(b)), cao_nhat=b.max(),
                               so_mau_cao_nhat=(b == b.max()).sum()) for t, (a, b) in doan.items()])
    tot = {l: min((t for t in cach if t.startswith(l)), key=lambda t: MAE(chon, doan[t][0])) for l in ("Cây", "SVM")}
    luu("4_6_khoang_tin_cay", [dict(so_sanh=f"MAE: {a} - {b}", **khoang_tin_cay(cham, doan[a][1], doan[b][1]))
                               for a in (tot["SVM"], tot["Cây"]) for b in ("Mốc", "R1", "Trung bình (x1 + x2) / 2")])
    vi_tri = {(c, str(D)): i for i, (c, D) in enumerate(cham["khoa"])}
    ha_500 = rung_diem().fit(X, np.minimum(hoc["y"], 500)).predict(cham["X2"])
    luu("4_6_hai_ngay_vi_du", [dict(cach=t, **{n: b[vi_tri[k]] for n, k in HAI_NGAY.items()}) for t, b in
                               [("Thực tế", cham["y"])] + [(t, doan[t][1]) for t in ("Mốc", "Trung bình (x1 + x2) / 2", "R1", tot["Cây"], tot["SVM"])] + [("R1, giới hạn 500", ha_500)]])

    # Đoán mức
    cach = {"T1": rung_muc()}
    cach |= {f"Cây, sâu {s}, lá {l}": DecisionTreeClassifier(max_depth=s, min_samples_leaf=l, random_state=42) for s, l in BON_CAP}
    cach |= {f"SVM, C = {C}": chuan_hoa(SVC(C=C, cache_size=1500)) for C in (0.1, 1, 10)}
    dong = []
    for ten, m in cach.items():
        m.fit(X, hoc["muc"])
        p = m.predict(cham["X2"])
        dong.append(dict(cach=ten, MacroF1_2024=MacroF1(chon, m.predict(chon["X2"])), MacroF1_2025=MacroF1(cham, p),
                         Accuracy_2025=(p == cham["muc"]).mean(), dung_muc_4=((p == 3) & (cham["muc"] == 3)).sum(), so_mau_muc_4=(cham["muc"] == 3).sum()))
        print("   đã học", ten, flush=True)
    luu("4_6_doan_muc", dong)


if __name__ == "__main__":
    main()
