"""BƯỚC 1. Từ dữ liệu EPA gốc, tạo bộ mẫu để học.

Đọc : du_lieu/daily_aqi_by_county_2021.zip ... 2025.zip
Ghi : ket_qua/1_bo_mau/

Mỗi mẫu là một county trong một ngày D, gồm:
    x1 = AQI của ngày D-2
    x2 = trung bình AQI từ D-8 đến D-2
    y  = AQI của ngày D (đáp án)
"""
import csv
import io
import zipfile
from datetime import date

from dung_chung import (BO_MAU, DU_LIEU, MUC_TIENG_ANH, NGAY, bay_ngay, doi_sang_muc,
                        ghi_csv, hai_dau_vao, ngay)

# Chia theo thời gian: học quá khứ, chọn bằng năm sau, chấm bằng năm sau nữa
CHIA_TAP = {
    "hoc_2021_2023": (date(2021, 1, 9), date(2023, 12, 30)),
    "chon_2024": (date(2024, 1, 1), date(2024, 12, 30)),
    "cham_2025": (date(2025, 1, 1), date(2025, 12, 31)),
}


def them_dong(aqi, r):
    """Kiểm tra một dòng của EPA rồi đưa vào aqi. Có lỗi thì dừng để xem lại, không tự sửa."""
    khoa = r["County Code"], ngay(r["Date"])         # ngày không có thật thì báo lỗi ở đây
    diem = int(r["AQI"])                             # để trống hoặc không phải số nguyên thì báo lỗi ở đây
    if diem < 0:
        raise ValueError(f"AQI âm: {khoa}")
    if khoa in aqi:
        raise ValueError(f"Hai dòng cùng county và ngày: {khoa}")
    if MUC_TIENG_ANH[doi_sang_muc(diem)] != r["Category"]:
        raise ValueError(f"Tên mức không khớp với điểm: {khoa}")
    aqi[khoa] = diem


def doc_epa():
    """Trả về AQI của California: aqi[mã county, ngày] = số điểm, và tên các county."""
    aqi, ten = {}, {}
    for nam in range(2021, 2026):
        goc = f"daily_aqi_by_county_{nam}"
        with zipfile.ZipFile(DU_LIEU / f"{goc}.zip") as z, z.open(f"{goc}.csv") as f:
            for r in csv.DictReader(io.TextIOWrapper(f, encoding="utf-8")):
                if r["State Code"] != "06":          # 06 là California
                    continue
                them_dong(aqi, r)
                ten[r["County Code"]] = r["county Name"]
    return aqi, ten


def tao_mau(aqi, cac_county, tu, den):
    """Thiếu bất kỳ ngày nào trong bảy ngày, hoặc thiếu đáp án, thì bỏ mẫu đó.

    Trả về các mẫu, và số mẫu bị bỏ vì từng lý do.
    """
    cac_mau, D = [], tu
    bo = {"thieu_D_2": 0, "thieu_ngay_khac": 0, "thieu_dap_an": 0}
    while D <= den:
        for c in cac_county:
            bay_so = [aqi.get((c, d)) for d in bay_ngay(D)]
            dap_an = aqi.get((c, D))
            if None in bay_so:
                bo["thieu_D_2" if bay_so[-1] is None else "thieu_ngay_khac"] += 1
                continue
            if dap_an is None:
                bo["thieu_dap_an"] += 1
                continue
            x1, x2 = hai_dau_vao(bay_so)
            cac_mau.append(dict(county=c, ngay=D, x1=x1, x2=x2, y=dap_an,
                                muc=int(doi_sang_muc(dap_an))))
        D += NGAY
    return cac_mau, bo


def main():
    print("BƯỚC 1. Tạo bộ mẫu")
    aqi, ten = doc_epa()
    cac_county = sorted(ten)
    print(f"   Đọc được {len(aqi):,} dòng của {len(ten)} county ở California")
    ghi_csv(BO_MAU / "aqi_california.csv",
            [dict(county=c, ten=ten[c], ngay=d, aqi=v) for (c, d), v in sorted(aqi.items())])

    dem = []
    for tap, (tu, den) in CHIA_TAP.items():
        mau, bo = tao_mau(aqi, cac_county, tu, den)
        toi_da = len(mau) + sum(bo.values())
        dem.append(dict(tap=tap, toi_da=toi_da, **bo, con_lai=len(mau)))
        print(f"   {tap}: {len(mau):,} mẫu (bỏ {toi_da - len(mau):,} mẫu vì thiếu ngày)")
        if tap == "cham_2025":
            # Để riêng đáp án năm 2025. Bước 3 chỉ được đọc tệp câu hỏi.
            ghi_csv(BO_MAU / "de_thi_2025.csv", [{k: m[k] for k in ("county", "ngay", "x1", "x2")} for m in mau])
            ghi_csv(BO_MAU / "dap_an_2025.csv", [{k: m[k] for k in ("county", "ngay", "y", "muc")} for m in mau])
        else:
            ghi_csv(BO_MAU / f"{tap}.csv", mau)
    ghi_csv(BO_MAU / "so_mau_bi_bo.csv", dem)


if __name__ == "__main__":
    main()
