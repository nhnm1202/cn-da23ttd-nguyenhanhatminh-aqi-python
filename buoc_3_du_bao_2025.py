"""BƯỚC 3. Ba mô hình được chọn làm "đề thi" năm 2025. Bước này không đọc đáp án.

Đọc : ket_qua/1_bo_mau/de_thi_2025.csv và ket_qua/2_mo_hinh/
Ghi : ket_qua/3_du_bao_2025/du_bao_2025.csv
"""
import json

import joblib

from dung_chung import BO_MAU, DU_BAO, MO_HINH, cot, doc_csv, doi_sang_muc, ghi_csv


def nap_mo_hinh():
    """Mở ba mô hình đã học. Trang web cũng dùng hàm này."""
    chon = json.loads((MO_HINH / "duoc_chon.json").read_text(encoding="utf-8"))
    mo_hinh = {viec: joblib.load(MO_HINH / f"{ma}.joblib") for viec, ma in chon.items()}
    return chon, mo_hinh


def du_bao(mo_hinh, X):
    """X là bảng hai cột x1, x2. Trả về dự báo của mốc và ba mô hình."""
    R3 = mo_hinh["doan_diem_roi_doi_muc"].predict(X)
    return dict(moc=X[:, 0], R1=mo_hinh["doan_diem"].predict(X), R3=R3,
                moc_muc=doi_sang_muc(X[:, 0]), R3_muc=doi_sang_muc(R3),
                T1_muc=mo_hinh["doan_thang_muc"].predict(X),
                T1_xac_suat=mo_hinh["doan_thang_muc"].predict_proba(X))


def main():
    print("BƯỚC 3. Dự báo năm 2025")
    de = doc_csv(BO_MAU / "de_thi_2025.csv")
    _, mo_hinh = nap_mo_hinh()
    p = du_bao(mo_hinh, cot(de, "x1", "x2"))
    dong = []
    for i, d in enumerate(de):
        dong.append(dict(**d, R1=p["R1"][i], R3=p["R3"][i], moc_muc=p["moc_muc"][i],
                         R3_muc=p["R3_muc"][i], T1_muc=p["T1_muc"][i],
                         **{f"T1_M{k + 1}": p["T1_xac_suat"][i, k] for k in range(6)}))
    ghi_csv(DU_BAO / "du_bao_2025.csv", dong)
    print(f"   Đã dự báo {len(dong):,} mẫu")


if __name__ == "__main__":
    main()
