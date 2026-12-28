"""BƯỚC 2. Cho mười mô hình học năm 2021-2023, rồi chọn mô hình tốt nhất bằng năm 2024.

Đọc : ket_qua/1_bo_mau/hoc_2021_2023.csv và chon_2024.csv
Ghi : ket_qua/2_mo_hinh/  (mười tệp .joblib, bảng điểm năm 2024, ba mô hình được chọn)

R0-R4 đoán ra điểm AQI. T0-T4 đoán thẳng ra mức.
"""
import json
import time

import joblib
from sklearn.ensemble import RandomForestClassifier, RandomForestRegressor
from sklearn.linear_model import LinearRegression, LogisticRegression
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

from dung_chung import (BO_MAU, MO_HINH, cham_doan_diem, cham_doan_muc, cot, doc_csv,
                        doi_sang_muc, ghi_csv)

# Bốn cấu hình rừng: (độ sâu tối đa của cây, số mẫu ít nhất trong một lá)
CAU_HINH = {1: (6, 20), 2: (6, 5), 3: (12, 20), 4: (12, 5)}


def tao_mo_hinh(ma):
    """ma là 'R0'...'R4' hoặc 'T0'...'T4'."""
    loai, so = ma[0], int(ma[1])
    if so == 0:
        return make_pipeline(StandardScaler(), LinearRegression() if loai == "R"
                             else LogisticRegression(max_iter=500))
    sau, la = CAU_HINH[so]
    Rung = RandomForestRegressor if loai == "R" else RandomForestClassifier
    return Rung(n_estimators=100, max_depth=sau, min_samples_leaf=la,
                max_features=1.0, random_state=42, n_jobs=-1)


def main():
    print("BƯỚC 2. Huấn luyện và chọn mô hình")
    hoc, chon = doc_csv(BO_MAU / "hoc_2021_2023.csv"), doc_csv(BO_MAU / "chon_2024.csv")
    X, y, muc = cot(hoc, "x1", "x2"), cot(hoc, "y"), cot(hoc, "muc").astype(int)
    X24, y24, muc24 = cot(chon, "x1", "x2"), cot(chon, "y"), cot(chon, "muc").astype(int)
    MO_HINH.mkdir(parents=True, exist_ok=True)

    diem, _ = cham_doan_muc(muc24, doi_sang_muc(X24[:, 0]))
    bang = [dict(ma="moc", **cham_doan_diem(y24, X24[:, 0]), **diem)]
    for ma in ("R0", "R1", "R2", "R3", "R4", "T0", "T1", "T2", "T3", "T4"):
        bat_dau = time.perf_counter()
        m = tao_mo_hinh(ma).fit(X, y if ma[0] == "R" else muc)
        doan = m.predict(X24)
        if ma[0] == "R":
            dong = dict(ma=ma, **cham_doan_diem(y24, doan), **cham_doan_muc(muc24, doi_sang_muc(doan))[0])
        else:
            dong = dict(ma=ma, MAE="", RMSE="", R2="", **cham_doan_muc(muc24, doan)[0])
        bang.append(dong)
        joblib.dump(m, MO_HINH / f"{ma}.joblib", compress=3)
        print(f"   {ma} học xong sau {time.perf_counter() - bat_dau:.1f} giây")
    ghi_csv(MO_HINH / "diem_2024.csv", bang)

    # Đoán điểm: MAE thấp nhất, bằng nhau thì xét RMSE. Đoán mức: Macro-F1 cao nhất, bằng nhau thì xét Accuracy.
    R = [d for d in bang if d["ma"][0] == "R"]
    T = [d for d in bang if d["ma"][0] == "T"]
    tot_nhat = lambda ds: max(ds, key=lambda d: (d["MacroF1"], d["Accuracy"]))["ma"]
    chon_ra = dict(doan_diem=min(R, key=lambda d: (d["MAE"], d["RMSE"]))["ma"],
                   doan_diem_roi_doi_muc=tot_nhat(R), doan_thang_muc=tot_nhat(T))
    (MO_HINH / "duoc_chon.json").write_text(json.dumps(chon_ra, indent=2), encoding="utf-8")
    print("   Được chọn:", chon_ra)


if __name__ == "__main__":
    main()
