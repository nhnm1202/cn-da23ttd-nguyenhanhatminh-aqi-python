"""BƯỚC 4. Mở đáp án năm 2025 và chấm điểm.

Đọc : ket_qua/3_du_bao_2025/du_bao_2025.csv và ket_qua/1_bo_mau/dap_an_2025.csv
Ghi : ket_qua/4_cham_diem/
"""
import numpy as np

from dung_chung import (BO_MAU, CHAM_DIEM, DU_BAO, TEN_MUC, bang_nham_lan, cham_doan_diem,
                        cham_doan_muc, cot, doc_csv, ghi_csv)


def main():
    print("BƯỚC 4. Chấm điểm năm 2025")
    p, da = doc_csv(DU_BAO / "du_bao_2025.csv"), doc_csv(BO_MAU / "dap_an_2025.csv")
    if [(d["county"], d["ngay"]) for d in p] != [(d["county"], d["ngay"]) for d in da]:
        raise ValueError("Dự báo và đáp án không cùng thứ tự")
    y, muc = cot(da, "y"), cot(da, "muc").astype(int)

    # Đoán điểm
    doan = {"Mốc": cot(p, "x1"), "R1": cot(p, "R1")}
    diem = [dict(phuong_phap=k, **cham_doan_diem(y, v)) for k, v in doan.items()]
    ghi_csv(CHAM_DIEM / "doan_diem.csv", diem)
    for d in diem:
        print(f"   {d['phuong_phap']:4} lệch trung bình {d['MAE']:.2f} điểm")

    # Đoán mức
    doan_muc = {"Mốc": "moc_muc", "R3": "R3_muc", "T1": "T1_muc"}
    diem, tung_muc, nham = [], [], []
    for ten, c in doan_muc.items():
        m = cot(p, c).astype(int)
        tong, F1 = cham_doan_muc(muc, m)
        cao, bao = muc >= 2, m >= 2          # mức 2 trở lên là AQI trên 100
        diem.append(dict(phuong_phap=ten, **tong, phat_hien_tren_100=(cao & bao).sum(),
                         bo_sot=(cao & ~bao).sum(), bao_nham=(~cao & bao).sum()))
        bang = bang_nham_lan(muc, m)
        for i in range(6):
            tung_muc.append(dict(phuong_phap=ten, muc=TEN_MUC[i], so_mau=bang[i].sum(), dung=bang[i, i], F1=F1[i]))
            nham.append(dict(phuong_phap=ten, thuc_te=TEN_MUC[i], **dict(zip(TEN_MUC, bang[i]))))
        print(f"   {ten:4} Macro-F1 {tong['MacroF1']:.3f}, đúng {tong['Accuracy']:.1%}")
    ghi_csv(CHAM_DIEM / "doan_muc.csv", diem)
    ghi_csv(CHAM_DIEM / "tung_muc.csv", tung_muc)
    ghi_csv(CHAM_DIEM / "bang_nham_lan.csv", nham)

    # R1 tốt hơn mốc khi nào: chia theo mức AQI đã thay đổi giữa ngày D-2 và ngày D
    doi = np.abs(y - doan["Mốc"])
    nhom = [("0–5", 0, 5), ("6–10", 6, 10), ("11–20", 11, 20), ("21–50", 21, 50), ("trên 50", 51, np.inf)]
    dong = []
    for ten, tu, den in nhom:
        k = (doi >= tu) & (doi <= den)
        dong.append(dict(thay_doi=ten, so_mau=k.sum(), moc=np.abs(doan["Mốc"] - y)[k].mean(),
                         R1=np.abs(doan["R1"] - y)[k].mean()))
    ghi_csv(CHAM_DIEM / "theo_thay_doi.csv", dong)


if __name__ == "__main__":
    main()
