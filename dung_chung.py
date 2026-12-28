"""Những thứ nhiều bước cùng dùng: đường dẫn, sáu mức AQI, cách đọc ghi tệp, cách chấm điểm."""
import csv
from datetime import date, timedelta
from pathlib import Path

import numpy as np

GOC = Path(__file__).resolve().parent
DU_LIEU = GOC / "du_lieu"
KET_QUA = GOC / "ket_qua"
BO_MAU = KET_QUA / "1_bo_mau"
MO_HINH = KET_QUA / "2_mo_hinh"
DU_BAO = KET_QUA / "3_du_bao_2025"
CHAM_DIEM = KET_QUA / "4_cham_diem"
THU_THEM = KET_QUA / "5_thu_them"

NGAY = timedelta(days=1)
TEN_MUC = ["Tốt", "Trung bình", "Không tốt cho nhóm nhạy cảm",
           "Không tốt cho sức khỏe", "Rất không tốt cho sức khỏe", "Nguy hại"]
MUC_TIENG_ANH = ["Good", "Moderate", "Unhealthy for Sensitive Groups",
                 "Unhealthy", "Very Unhealthy", "Hazardous"]
NGUONG = [50, 100, 150, 200, 300]   # điểm cao nhất của năm mức đầu


# ---------- Đọc và ghi tệp ----------

def doc_csv(tep):
    with open(tep, encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def ghi_csv(tep, cac_dong):
    tep.parent.mkdir(parents=True, exist_ok=True)
    with open(tep, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(cac_dong[0]))
        w.writeheader()
        w.writerows(cac_dong)


def cot(cac_dong, *ten):
    """Lấy một hoặc nhiều cột số. Ví dụ cot(mau, "x1", "x2") cho bảng hai cột."""
    if len(ten) == 1:
        return np.array([float(d[ten[0]]) for d in cac_dong])
    return np.array([[float(d[t]) for t in ten] for d in cac_dong])


# ---------- Từ bảy ngày AQI ra hai con số đầu vào ----------

def bay_ngay(ngay_D):
    """Bảy ngày được phép dùng khi dự báo cho ngày D: từ D-8 đến D-2."""
    return [ngay_D - i * NGAY for i in range(8, 1, -1)]


def hai_dau_vao(bay_so):
    """x1 là số cuối cùng (ngày D-2), x2 là trung bình cả bảy số."""
    return bay_so[-1], sum(bay_so) / 7


# ---------- Đổi điểm AQI sang mức ----------

def doi_sang_muc(diem):
    """0 là Tốt, 5 là Nguy hại. Điểm được làm tròn trước khi tra, ví dụ 100,5 thành 101."""
    tron = np.floor(np.maximum(diem, 0) + 0.5)
    return np.searchsorted(NGUONG, tron)


# ---------- Chấm điểm ----------

def cham_doan_diem(that, doan):
    lech = doan - that
    return dict(MAE=np.abs(lech).mean(),
                RMSE=np.sqrt((lech ** 2).mean()),
                R2=1 - (lech ** 2).sum() / ((that - that.mean()) ** 2).sum())


def bang_nham_lan(that, doan):
    """Hàng là mức thực tế, cột là mức dự báo."""
    bang = np.zeros((6, 6), dtype=int)
    np.add.at(bang, (that, doan), 1)
    return bang


def cham_doan_muc(that, doan):
    bang = bang_nham_lan(that, doan)
    dung = np.diag(bang)
    so_that, so_doan = bang.sum(axis=1), bang.sum(axis=0)
    F1 = 2 * dung / np.maximum(so_that + so_doan, 1)
    return dict(MacroF1=F1[so_that > 0].mean(), Accuracy=dung.sum() / bang.sum()), F1


def ngay(chu):
    return date.fromisoformat(chu)
