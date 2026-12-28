"""Mục 4.5.4: thêm chỉ số Ozone và PM2.5 của những ngày trước (Bảng 4.11).

Đọc du_lieu/chi_so_tung_chat.csv, đã gom từ mười tệp daily_44201 (Ozone) và daily_88101 (PM2.5) của EPA.
Muốn gom lại, đặt mười tệp zip vào một thư mục rồi chạy:
    python thu_nghiem/muc_4_5_4_ozone_pm25.py --gom <thư mục>
"""
import sys
from pathlib import Path
import csv
import io
import zipfile
from datetime import timedelta

sys.path.insert(0, str(Path(__file__).resolve().parent))      # để tìm thấy chung.py

from chung import *
from dung_chung import DU_LIEU

TEP = DU_LIEU / "chi_so_tung_chat.csv"


def doc_zip(tep):
    with zipfile.ZipFile(tep) as z, z.open(z.namelist()[0]) as f:
        yield from csv.DictReader(io.TextIOWrapper(f, "utf-8"))


def gom(thu_muc):
    """Mỗi county, mỗi ngày: lấy chỉ số cao nhất trong các trạm, riêng từng chất."""
    bang = {}
    for ma, vi_tri in (("44201", 0), ("88101", 1)):
        for tep in sorted(Path(thu_muc).glob(f"daily_{ma}_*.zip")):
            for r in doc_zip(tep):
                if r["State Code"] == "06" and r["AQI"] and r["Event Type"] != "Excluded":
                    o = bang.setdefault((r["County Code"], r["Date Local"]), ["", ""])
                    o[vi_tri] = max(int(float(r["AQI"])), o[vi_tri] if o[vi_tri] != "" else -1)
    with TEP.open("w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(["county_code", "date", "ozone_aqi", "pm25_aqi"])
        w.writerows([*k, *bang[k]] for k in sorted(bang))
    print("Đã ghi", len(bang), "dòng vào", TEP)


def main():
    so = lambda s: float(s) if s else np.nan
    chat = {(r["county_code"], r["date"]): (so(r["ozone_aqi"]), so(r["pm25_aqi"])) for r in doc_csv(TEP)}

    # Chất nào quyết định AQI, và chỉ số gom được có trùng với AQI của county không
    dem = {}
    for tep in sorted(DU_LIEU.glob("daily_aqi_by_county_*.zip")):
        for r in doc_zip(tep):
            if r["State Code"] == "06":
                d = dem.setdefault(r["Defining Parameter"], [0, 0])
                d[0] += 1
                v, i = chat.get((r["County Code"], r["Date"])), {"Ozone": 0, "PM2.5": 1}.get(r["Defining Parameter"])
                d[1] += v is not None and i is not None and int(r["AQI"]) == v[i]
    tong = sum(d[0] for d in dem.values())
    luu("4_5_4_chat_quyet_dinh", [dict(chat=c, so_dong=a, ty_le=a / tong, ty_le_trung=b / a if c in ("Ozone", "PM2.5") else "")
                                  for c, (a, b) in sorted(dem.items(), key=lambda x: -x[1][0])])

    # Mỗi chất có hai đầu vào giống x1, x2: ngày D-2, và trung bình D-8..D-2 khi có ít nhất bốn ngày
    bo = nap()
    for t in bo:
        them = []
        for c, D in t["khoa"]:
            w = np.array([chat.get((c, str(D - timedelta(days=i))), (np.nan, np.nan)) for i in range(8, 1, -1)])
            n = (~np.isnan(w)).sum(0)
            them.append([x for j in (0, 1) for x in (w[-1, j], np.nanmean(w[:, j]) if n[j] >= 4 else np.nan)])
        t["chat"] = np.array(them)
        t["du"] = ~np.isnan(t["chat"]).any(1)
        t["ca_hai"] = np.hstack([t["X2"], t["chat"]])

    dong, doan = [], {}
    for pham_vi in ("tất cả mẫu", "mẫu có đủ hai chất"):
        hoc, chon, cham = bo if pham_vi == "tất cả mẫu" else [{k: v[t["du"]] for k, v in t.items() if isinstance(v, np.ndarray)} for t in bo]
        for X, ten in (("X2", "Chỉ AQI"), ("ca_hai", "AQI, Ozone và PM2.5"), ("chat", "Chỉ Ozone và PM2.5")):
            r, k = rung_diem().fit(hoc[X], hoc["y"]), rung_muc().fit(hoc[X], hoc["muc"])
            doan[pham_vi, X] = r.predict(cham[X])
            dong.append(dict(pham_vi=pham_vi, dau_vao=ten, so_mau_2025=len(cham["y"]), MAE_2024=MAE(chon, r.predict(chon[X])),
                             MAE_2025=MAE(cham, doan[pham_vi, X]), MacroF1_2024=MacroF1(chon, k.predict(chon[X])),
                             MacroF1_2025=MacroF1(cham, k.predict(cham[X]))))
    luu("4_5_4_ozone_pm25", dong)
    luu("4_5_4_khoang_tin_cay", [dict(so_sanh="MAE: thêm hai chất - chỉ AQI",
                                      **khoang_tin_cay(bo[2], doan["tất cả mẫu", "ca_hai"], doan["tất cả mẫu", "X2"]))])


if __name__ == "__main__":
    if sys.argv[1:2] == ["--gom"]:
        gom(sys.argv[2])
    else:
        main()
