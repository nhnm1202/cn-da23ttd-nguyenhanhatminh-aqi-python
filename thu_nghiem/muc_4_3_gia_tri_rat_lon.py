"""Mục 4.3: vì sao R1 đoán trên 200 vào những ngày không khí sạch (Bảng 4.6).

Mỗi lần chỉ hạ một nhóm nhãn trên 500 xuống 500, rồi cho R1 học lại.
"""
import sys
from pathlib import Path
from datetime import timedelta

sys.path.insert(0, str(Path(__file__).resolve().parent))      # để tìm thấy chung.py

from chung import *


def main():
    hoc, _, cham = nap()
    y = hoc["y"]
    lon = y > 500
    mono = np.array([c == "051" for c, _ in hoc["khoa"]]) & (y > 7000)
    goc = rung_diem().fit(hoc["X2"], y).predict(cham["X2"])
    sai = goc > 200
    dong = []
    for ten, k in (("Không đổi", lon & False), ("Chỉ hai nhãn của Mono", mono), ("50 nhãn còn lại", lon & ~mono), ("Tất cả", lon)):
        p = rung_diem().fit(hoc["X2"], np.where(k, 500, y)).predict(cham["X2"])
        dong.append(dict(dua_ve_500=ten, so_nhan=k.sum(), MAE=MAE(cham, p), so_du_bao_tren_200=(p > 200).sum(),
                         trung_binh_o_cac_mau_sai=p[sai].mean()))
    luu("4_3_ha_gia_tri_lon", dong)
    luu("4_3_cac_mau_sai", [dict(so_mau=sai.sum(), x1_nho_nhat=cham["X2"][sai, 0].min(), x1_lon_nhat=cham["X2"][sai, 0].max(),
                                 x2_nho_nhat=cham["X2"][sai, 1].min(), x2_lon_nhat=cham["X2"][sai, 1].max(), thuc_te_trung_binh=cham["y"][sai].mean())])

    aqi = {(r["county"], ngay(r["ngay"])): int(r["aqi"]) for r in doc_csv(BO_MAU / "aqi_california.csv")}
    truoc = np.array([any(aqi[c, D - timedelta(days=i)] > 500 for i in range(2, 9)) for c, D in hoc["khoa"]])
    luu("4_3_vi_tri_gia_tri_lon", [dict(chi_o_nhan=(lon & ~truoc).sum(), chi_o_lich_su=(~lon & truoc).sum(), ca_hai=(lon & truoc).sum())])


if __name__ == "__main__":
    main()
