"""Phần dùng chung của các phép thử: nạp bộ mẫu, trồng rừng, tính khoảng tin cậy."""
import math
import sys
from datetime import timedelta
from pathlib import Path

sys.dont_write_bytecode = True
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import numpy as np
from sklearn.ensemble import RandomForestClassifier, RandomForestRegressor

from dung_chung import (BO_MAU, KET_QUA, bang_nham_lan, cham_doan_diem, cham_doan_muc, cot,
                        doc_csv, doi_sang_muc, ghi_csv, ngay)

RA = KET_QUA / "6_thu_nghiem"
BON_CAP = [(6, 20), (6, 5), (12, 20), (12, 5)]      # độ sâu, số mẫu tối thiểu ở lá


def nap():
    """Trả về ba tập hoc, chon, cham. Mỗi tập có X2 (x1, x2), X10 (mười đặc trưng), y và muc."""
    aqi = {(r["county"], ngay(r["ngay"])): int(r["aqi"]) for r in doc_csv(BO_MAU / "aqi_california.csv")}
    bo = []
    for ten in ("hoc_2021_2023", "chon_2024", "de_thi_2025"):
        dong = doc_csv(BO_MAU / f"{ten}.csv")
        if ten == "de_thi_2025":
            dong = [d | a for d, a in zip(dong, doc_csv(BO_MAU / "dap_an_2025.csv"), strict=True)]
        khoa = [(d["county"], ngay(d["ngay"])) for d in dong]
        them = []
        for c, D in khoa:
            tung_ngay = [aqi[c, D - timedelta(days=i)] for i in range(3, 9)]    # D-3 đến D-8
            goc = 2 * math.pi * D.timetuple().tm_yday / 365.25                  # thời điểm trong năm
            them.append(tung_ngay + [math.sin(goc), math.cos(goc)])
        X2 = cot(dong, "x1", "x2")
        bo.append(dict(khoa=khoa, X2=X2, X10=np.hstack([X2, them]), y=cot(dong, "y"),
                       muc=cot(dong, "muc").astype(int)))
    return bo


def rung_diem(sau=6, la=20, xet=1.0):
    return RandomForestRegressor(n_estimators=100, max_depth=sau, min_samples_leaf=la,
                                 max_features=xet, random_state=42, n_jobs=-1)


def rung_muc(sau=6, la=20, xet=1.0, trong_so=None):
    return RandomForestClassifier(n_estimators=100, max_depth=sau, min_samples_leaf=la, max_features=xet,
                                  class_weight=trong_so, random_state=42, n_jobs=-1)


def MAE(tap, doan):
    return np.abs(doan - tap["y"]).mean()


def MacroF1(tap, doan):
    return cham_doan_muc(tap["muc"], doan)[0]["MacroF1"]


def phat_hien(tap, doan):
    """Đếm riêng những mẫu có AQI trên 100, tức từ mức thứ ba trở lên."""
    cao, bao = tap["muc"] >= 2, doan >= 2
    return dict(phat_hien=(cao & bao).sum(), bo_sot=(cao & ~bao).sum(), bao_nham=(~cao & bao).sum(),
                Accuracy=(doan == tap["muc"]).mean())


def cac_tuan(tap):
    dau = tap["khoa"][0][1]
    return np.array([(D - dau).days // 7 for _, D in tap["khoa"]])


def khoang_tin_cay(tap, doan_a, doan_b, lap=5000):
    """Khoảng tin cậy 95% của MAE(a) - MAE(b). Mỗi lần rút lại cả tuần, vì các ngày gần nhau giống nhau."""
    tuan = cac_tuan(tap)
    n = tuan.max() + 1
    lech = np.abs(doan_a - tap["y"]) - np.abs(doan_b - tap["y"])
    tong, dem = np.bincount(tuan, lech, n), np.bincount(tuan, minlength=n)
    i = np.random.default_rng(42).integers(0, n, (lap, n))
    thap, cao = np.percentile(tong[i].sum(1) / dem[i].sum(1), [2.5, 97.5])
    return dict(hieu=lech.mean(), thap=thap, cao=cao)


def luu(ten, dong):
    ghi_csv(RA / f"{ten}.csv", dong)
    print(f"\n{ten}")
    for d in dong:
        print("  ", ", ".join(f"{k}: {v:.4g}" if isinstance(v, float) else f"{k}: {v}" for k, v in d.items()), flush=True)
