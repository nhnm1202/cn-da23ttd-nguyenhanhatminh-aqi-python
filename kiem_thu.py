"""Kiểm thử những chỗ dễ sai nhất. Những ca quan trọng nhất có trong Bảng 3.15 của báo cáo.

    python -m unittest kiem_thu          (chạy sau chay_lai_tu_dau.py, vì phần trang web cần mô hình đã học)
"""
import hashlib
import sys
import time
import unittest
from datetime import date, timedelta

sys.dont_write_bytecode = True

import numpy as np

from app import LoiNguoiDung, UngDung
from buoc_1_tao_mau import tao_mau, them_dong
from buoc_2_huan_luyen import tao_mo_hinh
from dung_chung import (BO_MAU, DU_BAO, cham_doan_diem, cham_doan_muc, doc_csv, doi_sang_muc)

D = date(2024, 3, 10)


def lich_su(gia_tri=50, county="001"):
    return {(county, D - timedelta(days=i)): gia_tri for i in range(0, 15)}


def mot_dong(**doi):
    return {"County Code": "043", "Date": "2024-12-30", "AQI": "44", "Category": "Good"} | doi


class DocDuLieu(unittest.TestCase):
    def test_K01_dong_sai_thi_dung_lai(self):
        for loi in (dict(Date="2024-02-30"), dict(AQI="-5"), dict(AQI="42.7"), dict(AQI="NA"), dict(AQI=""), dict(Category="Moderate")):
            with self.assertRaises(ValueError):
                them_dong({}, mot_dong(**loi))

    def test_K02_dong_trung_thi_dung_lai(self):
        aqi = {}
        them_dong(aqi, mot_dong())
        with self.assertRaises(ValueError):
            them_dong(aqi, mot_dong())


class TaoMau(unittest.TestCase):
    def test_K03_vi_du_mariposa_qua_nam_moi(self):
        """Mẫu ngày 01/01/2025 lấy đúng bảy ngày của năm 2024, và không dùng AQI ngày 31/12 (là 45)."""
        ngay_dau = date(2025, 1, 1)
        aqi = {("043", ngay_dau - timedelta(days=8 - i)): v for i, v in enumerate([44, 41, 41, 38, 38, 38, 44, 45, 42])}
        m = tao_mau(aqi, ["043"], ngay_dau, ngay_dau)[0][0]
        self.assertEqual((m["x1"], round(m["x2"], 2), m["y"], m["muc"]), (44, 40.57, 42, 0))

    def test_K04_khong_nhin_thay_tuong_lai(self):
        """Đổi AQI của ngày D-1 và ngày D thì hai đầu vào phải giữ nguyên."""
        aqi = lich_su()
        truoc = tao_mau(aqi, ["001"], D, D)[0][0]
        aqi["001", D - timedelta(days=1)] = 499
        aqi["001", D] = 400
        sau = tao_mau(aqi, ["001"], D, D)[0][0]
        self.assertEqual((truoc["x1"], truoc["x2"]), (sau["x1"], sau["x2"]))

    def test_K05_thieu_mot_ngay_thi_bo_mau(self):
        """Ngày D-9 vẫn có số liệu, nhưng không được lấy bù vào ngày thiếu."""
        for i in range(2, 9):
            aqi = lich_su()
            del aqi["001", D - timedelta(days=i)]
            mau, bo = tao_mau(aqi, ["001"], D, D)
            self.assertEqual((mau, bo["thieu_D_2"], bo["thieu_ngay_khac"]), ([], int(i == 2), int(i != 2)))

    def test_K06_khong_tron_hai_county(self):
        aqi = lich_su(20, "001") | lich_su(80, "003")
        self.assertEqual([m["x2"] for m in tao_mau(aqi, ["001", "003"], D, D)[0]], [20, 80])


class ChamDiem(unittest.TestCase):
    def test_K07_nguong_muc(self):
        diem = [0, 50, 51, 100, 101, 150, 151, 200, 201, 300, 301, 999]
        self.assertEqual(list(doi_sang_muc(np.array(diem))), [0, 0, 1, 1, 2, 2, 3, 3, 4, 4, 5, 5])

    def test_K08_lam_tron_truoc_khi_doi_muc(self):
        self.assertEqual(list(doi_sang_muc(np.array([100.49, 100.5, -3.0]))), [1, 2, 0])

    def test_K09_cham_diem_tinh_tay(self):
        d = cham_doan_diem(np.array([10., 20., 30.]), np.array([12., 16., 42.]))
        self.assertAlmostEqual(d["MAE"], 6)                       # (2 + 4 + 12) / 3
        self.assertAlmostEqual(d["RMSE"], (164 / 3) ** 0.5)
        self.assertAlmostEqual(d["R2"], 1 - 164 / 200)
        d, F1 = cham_doan_muc(np.array([0, 0, 1, 1]), np.array([0, 1, 1, 1]))
        self.assertAlmostEqual(F1[0], 2 / 3)
        self.assertAlmostEqual(d["MacroF1"], (2 / 3 + 4 / 5) / 2)
        self.assertAlmostEqual(d["Accuracy"], 0.75)

    def test_K10_muc_bi_bo_sot(self):
        """Mức 2 có mẫu mà không đoán được lần nào: F1 là 0 và vẫn tính vào trung bình. Mức không có mẫu thì bỏ qua."""
        d, F1 = cham_doan_muc(np.array([0, 0, 2]), np.array([0, 0, 0]))
        self.assertEqual(F1[2], 0)
        self.assertAlmostEqual(d["MacroF1"], (0.8 + 0) / 2)


class HuanLuyen(unittest.TestCase):
    def test_K11_hoc_lai_cho_cung_ket_qua(self):
        rng = np.random.default_rng(0)
        X, y = rng.uniform(0, 100, (500, 2)), rng.uniform(0, 100, 500)
        a, b = (tao_mo_hinh("R1").fit(X, y).predict(X) for _ in range(2))
        np.testing.assert_allclose(a, b, rtol=0, atol=1e-9)


class TrangWeb(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.web = UngDung()

    def test_K12_web_khop_voi_du_bao_da_luu(self):
        """Lấy 50 mẫu rải đều trong năm 2025: số trên trang web phải bằng số đã dùng để chấm điểm."""
        for d in doc_csv(DU_BAO / "du_bao_2025.csv")[::330]:
            k = self.web.du_bao_mot_ngay(dict(county=d["county"], ngay=d["ngay"]))["ket_qua"]
            self.assertAlmostEqual(k["R1"]["diem"], float(d["R1"]), places=6)
            self.assertAlmostEqual(k["R3"]["diem"], float(d["R3"]), places=6)
            self.assertEqual((k["moc"]["muc"], k["R3"]["muc"], k["T1"]["muc"]), tuple(int(d[c]) for c in ("moc_muc", "R3_muc", "T1_muc")))

    def test_K13_du_bao_khong_kem_dap_an(self):
        """Ngày 01/01/2025 ở Mariposa: trả lời không được chứa AQI của ngày D hay ngày D-1."""
        y = dict(county="043", ngay="2025-01-01")
        tra_loi = self.web.du_bao_mot_ngay(y)
        self.assertEqual([h["ngay"] for h in tra_loi["lich_su"]][-1], "2024-12-30")
        self.assertEqual(set(tra_loi), {"county", "ten", "ngay", "lich_su", "thieu", "ket_qua"})
        self.assertEqual(self.web.dap_an(y)["aqi"], 42)

    def test_K14_thieu_lich_su_thi_khong_du_bao(self):
        tra_loi = self.web.du_bao_mot_ngay(dict(county="055", ngay="2025-01-01"))
        self.assertEqual(len(tra_loi["thieu"]), 7)
        self.assertNotIn("ket_qua", tra_loi)

    def test_K15_nhap_sai_thi_bao_loi(self):
        for y in (dict(county="043", ngay="01-01"), dict(county="999", ngay="2025-01-01"), dict(county="043", ngay="2024-01-01"), {}):
            with self.assertRaises(LoiNguoiDung):
                self.web.du_bao_mot_ngay(y)
        for so in ([50] * 6, [50] * 6 + [-1], [50] * 6 + [501], [50] * 6 + ["50"], None):
            with self.assertRaises(LoiNguoiDung):
                self.web.tu_nhap(dict(aqi=so))

    def test_K16_tra_loi_nhanh(self):
        lau_nhat = 0
        for i in range(20):
            t = time.perf_counter()
            self.web.du_bao_mot_ngay(dict(county="037", ngay=str(date(2025, 3, 1) + timedelta(days=i))))
            lau_nhat = max(lau_nhat, time.perf_counter() - t)
        print(f"\n20 lần dự báo liên tiếp, lần chậm nhất {1000 * lau_nhat:.0f} mili giây")
        self.assertLess(lau_nhat, 2)

    def test_K17_dung_web_khong_lam_doi_du_lieu(self):
        ma = lambda: [hashlib.sha256(t.read_bytes()).hexdigest() for t in sorted(BO_MAU.iterdir()) + sorted(DU_BAO.iterdir())]
        truoc = ma()
        self.web.du_bao_mot_ngay(dict(county="037", ngay="2025-01-07"))
        self.web.tu_nhap(dict(aqi=[57, 67, 64, 38, 16, 10, 7]))
        self.assertEqual(truoc, ma())


if __name__ == "__main__":
    unittest.main()
