"""Mục 4.1 và 4.2: chi tiết theo county, các ngày ví dụ, ngày gần ngưỡng và khoảng tin cậy.

Chỉ đọc dự báo đã lưu ở bước 3, không huấn luyện lại.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))      # để tìm thấy chung.py

from chung import *
from dung_chung import DU_BAO, NGUONG

VI_DU = [("037", "2025-01-02"), ("037", "2025-01-07"), ("037", "2025-01-09"), ("037", "2025-01-12"), ("037", "2025-01-16"),
         ("037", "2025-05-29"), ("043", "2025-01-01"), ("065", "2025-12-19"), ("067", "2025-07-01"), ("103", "2025-02-06")]


def main():
    cham = nap()[2]
    p = doc_csv(DU_BAO / "du_bao_2025.csv")
    ten = {r["county"]: r["ten"] for r in doc_csv(BO_MAU / "aqi_california.csv")}
    y, moc, R1, R3 = cham["y"], cot(p, "x1"), cot(p, "R1"), cot(p, "R3")
    m = {"moc": cot(p, "moc_muc").astype(int), "R3": cot(p, "R3_muc").astype(int), "T1": cot(p, "T1_muc").astype(int)}
    county = np.array([c for c, _ in cham["khoa"]])

    dong = []
    for c in sorted(set(county)):
        k = county == c
        dong.append(dict(county=ten[c], so_mau=k.sum(), aqi_trung_binh=y[k].mean(), moc=np.abs(moc - y)[k].mean(), R1=np.abs(R1 - y)[k].mean()))
        dong[-1]["chenh_lech"] = dong[-1]["R1"] - dong[-1]["moc"]
    print("R1 tốt hơn mốc ở", sum(d["chenh_lech"] < 0 for d in dong), "trong", len(dong), "county")
    dong.sort(key=lambda d: d["chenh_lech"])
    luu("4_1_tung_county", dong)

    gan = np.abs(R1 - y) < np.abs(moc - y)
    luu("4_1_R1_gan_hon_moc", [dict(so_mau=len(y), R1_gan_hon=gan.sum(), ty_le=gan.mean(),
                                    trung_vi_moc=np.median(np.abs(moc - y)), trung_vi_R1=np.median(np.abs(R1 - y)))])
    doi = y - moc
    giua = np.median(nap()[0]["y"])                       # trung vị AQI của tập huấn luyện, để thử cách "luôn đoán một số"
    luu("4_1_chieu_thay_doi", [dict(nhom=n, so_mau=k.sum(), moc=np.abs(moc - y)[k].mean(), R1=np.abs(R1 - y)[k].mean(),
                                    luon_doan=giua, luon_doan_MAE=np.abs(giua - y)[k].mean()) for n, k in
                               (("giảm trên 50", doi < -50), ("tăng trên 50", doi > 50), ("cả hai", np.abs(doi) > 50), ("mọi mẫu", doi == doi))])
    luu("4_1_theo_muc", [dict(muc=i + 1, so_mau=k.sum(), moc=np.abs(moc - y)[k].mean(), R1=np.abs(R1 - y)[k].mean(), R1_lech=(R1 - y)[k].mean())
                         for i in range(6) for k in [cham["muc"] == i]])
    vi_tri = {(c, str(D)): i for i, (c, D) in enumerate(cham["khoa"])}
    chon = [vi_tri[k] for k in VI_DU] + list(np.flatnonzero(y > 300))
    luu("4_1_cac_ngay_vi_du", [dict(county=ten[county[i]], ngay=cham["khoa"][i][1], x1=moc[i], x2=cham["X2"][i, 1], R1=R1[i], R3=R3[i],
                                    thuc_te=y[i], muc_moc=m["moc"][i] + 1, muc_R3=m["R3"][i] + 1, muc_T1=m["T1"][i] + 1,
                                    muc_thuc_te=cham["muc"][i] + 1) for i in chon])

    # AQI chuyển từ dưới lên trên 100, và những ngày cách ngưỡng gần nhất không quá 5 điểm
    moi = (cham["muc"] >= 2) & (m["moc"] < 2)
    sat = np.min([np.abs(y - (n + 0.5)) for n in NGUONG], axis=0) <= 5       # ranh giới nằm giữa 50 và 51
    luu("4_2_chi_tiet_muc", [dict(cach=t, **phat_hien(cham, v), tu_thap_len_cao=moi.sum(), bao_duoc=(moi & (v >= 2)).sum(),
                                  mau_gan_nguong=sat.sum(), dung_khi_gan=(v == cham["muc"])[sat].mean(),
                                  dung_khi_xa=(v == cham["muc"])[~sat].mean()) for t, v in m.items()])

    # Khoảng tin cậy của Macro-F1: cộng bảng nhầm lẫn của các tuần được rút, rồi tính lại
    dong = [dict(so_sanh="MAE: R1 - moc", **khoang_tin_cay(cham, R1, moc))]
    tuan = cac_tuan(cham)
    n = tuan.max() + 1
    bang = {t: np.array([bang_nham_lan(cham["muc"][tuan == w], v[tuan == w]) for w in range(n)]) for t, v in m.items()}

    def F1(b):
        co = b.sum(1) > 0
        return (2 * np.diag(b)[co] / (b.sum(1) + b.sum(0))[co]).mean()

    rut = np.random.default_rng(42)
    lap = [{t: F1(b[i].sum(0)) for t, b in bang.items()} for i in (rut.integers(0, n, n) for _ in range(5000))]
    for a, b in (("T1", "R3"), ("T1", "moc"), ("R3", "moc")):
        thap, cao = np.percentile([d[a] - d[b] for d in lap], [2.5, 97.5])
        dong.append(dict(so_sanh=f"Macro-F1: {a} - {b}", hieu=F1(bang[a].sum(0)) - F1(bang[b].sum(0)), thap=thap, cao=cao))
    luu("4_1_va_4_2_khoang_tin_cay", dong)


if __name__ == "__main__":
    main()
