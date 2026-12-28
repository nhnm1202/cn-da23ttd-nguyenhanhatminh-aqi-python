"""BƯỚC 5. Các phép thử thêm ở mục 4.3, 4.5 và 4.6 của báo cáo.

Đọc : ket_qua/1_bo_mau/
Ghi : ket_qua/5_thu_them/
Bước này lâu nhất vì SVM học chậm. Trang web không cần kết quả của bước này.
"""
import time

import numpy as np
from sklearn.ensemble import RandomForestClassifier
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.svm import SVC, SVR
from sklearn.tree import DecisionTreeClassifier, DecisionTreeRegressor

from buoc_2_huan_luyen import tao_mo_hinh
from dung_chung import BO_MAU, THU_THEM, cham_doan_diem, cham_doan_muc, cot, doc_csv, ghi_csv


def main():
    print("BƯỚC 5. Thử thêm")
    hoc, de, da = (doc_csv(BO_MAU / f"{t}.csv") for t in ("hoc_2021_2023", "de_thi_2025", "dap_an_2025"))
    X, y, muc = cot(hoc, "x1", "x2"), cot(hoc, "y"), cot(hoc, "muc").astype(int)
    X25, y25, muc25 = cot(de, "x1", "x2"), cot(da, "y"), cot(da, "muc").astype(int)
    hai_ngay_mono = np.array([d["county"] == "051" for d in hoc]) & (y > 7000)

    print("   Đoán điểm")
    svm = make_pipeline(StandardScaler(), SVR(C=10, cache_size=1500))
    cach = [
        ("Chỉ dùng x2", lambda: X25[:, 1]),
        ("Trung bình (x1 + x2) / 2", lambda: X25.mean(axis=1)),
        ("R1", lambda: tao_mo_hinh("R1").fit(X, y).predict(X25)),
        ("R1, hạ hai ngày ở Mono xuống 500", lambda: tao_mo_hinh("R1").fit(X, np.where(hai_ngay_mono, 500, y)).predict(X25)),
        ("R1, hạ mọi giá trị trên 500 xuống 500", lambda: tao_mo_hinh("R1").fit(X, np.minimum(y, 500)).predict(X25)),
        ("Cây quyết định", lambda: DecisionTreeRegressor(max_depth=6, min_samples_leaf=20, random_state=42).fit(X, y).predict(X25)),
        ("SVM", lambda: svm.fit(X, y).predict(X25)),
    ]
    bang = []
    for ten, chay in cach:
        t = time.perf_counter()
        doan = chay()
        bang.append(dict(cach=ten, **cham_doan_diem(y25, doan), so_du_bao_tren_200=(doan > 200).sum()))
        print(f"      {ten}: MAE {bang[-1]['MAE']:.2f} ({time.perf_counter() - t:.0f} giây)")
    ghi_csv(THU_THEM / "doan_diem.csv", bang)

    print("   Đoán mức")
    rung = dict(n_estimators=100, max_depth=6, min_samples_leaf=20, max_features=1.0, random_state=42, n_jobs=-1)
    cach = [
        ("T1", RandomForestClassifier(**rung)),
        ("T1, thêm trọng số lớp", RandomForestClassifier(**rung, class_weight="balanced")),
        ("Cây quyết định", DecisionTreeClassifier(max_depth=6, min_samples_leaf=5, random_state=42)),
        ("SVM", make_pipeline(StandardScaler(), SVC(C=10, cache_size=1500))),
    ]
    bang = []
    for ten, m in cach:
        t = time.perf_counter()
        doan = m.fit(X, muc).predict(X25)
        cao, bao = muc25 >= 2, doan >= 2
        bang.append(dict(cach=ten, **cham_doan_muc(muc25, doan)[0], phat_hien_tren_100=(cao & bao).sum(),
                         bao_nham=(~cao & bao).sum()))
        print(f"      {ten}: Macro-F1 {bang[-1]['MacroF1']:.3f} ({time.perf_counter() - t:.0f} giây)")
    ghi_csv(THU_THEM / "doan_muc.csv", bang)


if __name__ == "__main__":
    main()
