"""Mục 3.3.3: 52 giá trị AQI trên 500 (2021-2023) có bị chép sai không?

du_lieu/nong_do_tren_500.csv ghi nồng độ trung bình ngày tại trạm, lấy từ các tệp chi tiết của EPA.
Nếu tính lại từ nồng độ mà ra đúng AQI ban đầu thì con số không bị chép sai.
"""
import sys
from pathlib import Path
from decimal import ROUND_DOWN, ROUND_HALF_UP, Decimal

sys.path.insert(0, str(Path(__file__).resolve().parent))      # để tìm thấy chung.py

from chung import *
from dung_chung import DU_LIEU

# Đoạn nồng độ ứng với AQI 301-500, EPA kéo dài đoạn này cho giá trị vượt 500. Số cuối là đơn vị cắt bớt.
DOAN = {"PM10": ("425", "604", "1"), "PM2.5": ("225.5", "325.4", "0.1")}


def tinh_aqi(chat, nong_do):
    duoi, tren, don_vi = map(Decimal, DOAN[chat])
    C = Decimal(nong_do).quantize(don_vi, ROUND_DOWN)
    return int(((500 - 301) * (C - duoi) / (tren - duoi) + 301).quantize(Decimal(1), ROUND_HALF_UP))


def main():
    aqi = {(r["county"], r["ngay"]): int(r["aqi"]) for r in doc_csv(BO_MAU / "aqi_california.csv")}
    dong = []
    for r in doc_csv(DU_LIEU / "nong_do_tren_500.csv"):
        dong.append(dict(county=r["ten"], ngay=r["ngay"], chat=r["chat"], nong_do=r["nong_do"], tram=r["tram"],
                         aqi_trong_tep=aqi[r["county"], r["ngay"]], aqi_tinh_lai=tinh_aqi(r["chat"], r["nong_do"])))
    luu("3_3_3_tinh_lai_aqi", dong)
    khop = sum(d["aqi_trong_tep"] == d["aqi_tinh_lai"] for d in dong)
    tren_500 = sum(v > 500 and k[1] < "2024" for k, v in aqi.items())
    print(f"\n{khop}/{len(dong)} giá trị khớp. Giai đoạn 2021-2023 có {tren_500} giá trị trên 500, cả năm năm có {sum(v > 500 for v in aqi.values())}.")


if __name__ == "__main__":
    main()
