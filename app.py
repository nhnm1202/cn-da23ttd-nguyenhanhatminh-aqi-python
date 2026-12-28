"""Trang web của đồ án. Mô hình chạy thật mỗi khi bấm Dự báo.

    python app.py            mở http://127.0.0.1:3100
    python app.py 8000       dùng cổng khác
"""
import json
import sys
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

sys.dont_write_bytecode = True
sys.stdout.reconfigure(encoding="utf-8", errors="replace")

import numpy as np

from buoc_3_du_bao_2025 import du_bao, nap_mo_hinh
from dung_chung import (BO_MAU, CHAM_DIEM, GOC, TEN_MUC, THU_THEM, bay_ngay, doc_csv,
                        doi_sang_muc, hai_dau_vao, ngay)

WEB = GOC / "web"
KIEU_TEP = {".html": "text/html; charset=utf-8", ".css": "text/css; charset=utf-8",
            ".js": "text/javascript; charset=utf-8", ".woff2": "font/woff2"}


class LoiNguoiDung(Exception):
    """Lỗi do dữ liệu nhập vào, hiện thẳng lên trang web."""


class UngDung:
    def __init__(self):
        cac_dong = doc_csv(BO_MAU / "aqi_california.csv")
        self.aqi = {(d["county"], ngay(d["ngay"])): int(d["aqi"]) for d in cac_dong}
        self.ten = {d["county"]: d["ten"] for d in cac_dong}
        self.chon, self.mo_hinh = nap_mo_hinh()
        for m in self.mo_hinh.values():
            if hasattr(m, "n_jobs"):
                m.n_jobs = 1               # chỉ đoán một mẫu nên không cần nhiều nhân

    def chay_mo_hinh(self, bay_so):
        """Rút bảy số thành hai đầu vào, rồi đưa vào ba mô hình."""
        x1, x2 = hai_dau_vao(bay_so)
        p = du_bao(self.mo_hinh, np.array([[x1, x2]], dtype=float))
        return dict(x1=x1, x2=x2, tong=sum(bay_so),
                    moc=dict(diem=x1, muc=int(p["moc_muc"][0])),
                    R1=dict(diem=float(p["R1"][0]), muc=int(doi_sang_muc(p["R1"])[0])),
                    R3=dict(diem=float(p["R3"][0]), muc=int(p["R3_muc"][0])),
                    T1=dict(muc=int(p["T1_muc"][0]), xac_suat=[float(v) for v in p["T1_xac_suat"][0]]))

    # ---------- Năm việc trang web có thể yêu cầu ----------

    def thong_tin(self, _):
        return dict(county=[dict(ma=c, ten=t) for c, t in sorted(self.ten.items(), key=lambda k: k[1])],
                    ten_muc=TEN_MUC, mo_hinh=self.chon)

    def doc_yeu_cau(self, y):
        try:
            c, D = y["county"], ngay(y["ngay"])
        except (KeyError, TypeError, ValueError):
            raise LoiNguoiDung("Ngày chưa đúng. Nhập theo dạng 01/07/2025.")
        if c not in self.ten:
            raise LoiNguoiDung("Chọn một county trong danh sách.")
        if D.year != 2025:
            raise LoiNguoiDung("Chọn một ngày trong năm 2025. Đây là năm dùng để chấm mô hình.")
        return c, D

    def du_bao_mot_ngay(self, y):
        c, D = self.doc_yeu_cau(y)
        lich_su = [dict(ngay=str(d), aqi=self.aqi.get((c, d))) for d in bay_ngay(D)]
        thieu = [h["ngay"] for h in lich_su if h["aqi"] is None]
        tra_loi = dict(county=c, ten=self.ten[c], ngay=str(D), lich_su=lich_su, thieu=thieu)
        if not thieu:
            tra_loi["ket_qua"] = self.chay_mo_hinh([h["aqi"] for h in lich_su])
        return tra_loi                      # không gửi kèm đáp án

    def dap_an(self, y):
        c, D = self.doc_yeu_cau(y)
        v = self.aqi.get((c, D))
        return dict(aqi=v, muc=None if v is None else int(doi_sang_muc(v)))

    def tu_nhap(self, y):
        so = y.get("aqi") if isinstance(y, dict) else None
        if not isinstance(so, list) or len(so) != 7 or not all(type(v) is int and 0 <= v <= 500 for v in so):
            raise LoiNguoiDung("Cần đủ bảy số nguyên từ 0 đến 500.")
        return dict(ket_qua=self.chay_mo_hinh(so))

    def ket_qua_ca_nam(self, _):
        kq = {t: doc_csv(CHAM_DIEM / f"{t}.csv") for t in ("doan_diem", "doan_muc", "tung_muc", "theo_thay_doi")}
        tep = THU_THEM / "doan_diem.csv"    # chỉ có khi đã chạy bước 5
        return kq | dict(thu_them=doc_csv(tep) if tep.exists() else [])


class TrangWeb(BaseHTTPRequestHandler):
    ung_dung = None

    def tra(self, noi_dung, kieu="application/json; charset=utf-8", ma=200):
        self.send_response(ma)
        self.send_header("Content-Type", kieu)
        self.send_header("Content-Length", str(len(noi_dung)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(noi_dung)

    def tra_json(self, du_lieu, ma=200):
        self.tra(json.dumps(du_lieu, ensure_ascii=False).encode(), ma=ma)

    def do_GET(self):
        """Gửi tệp giao diện trong thư mục web."""
        ten = self.path.split("?")[0].lstrip("/") or "index.html"
        tep = (WEB / ten).resolve()
        if WEB in tep.parents and tep.is_file() and tep.suffix in KIEU_TEP:
            self.tra(tep.read_bytes(), KIEU_TEP[tep.suffix])
        else:
            self.tra_json(dict(loi="Không có trang này."), 404)

    def do_POST(self):
        """Nhận yêu cầu từ trang web và trả kết quả."""
        u = self.ung_dung
        viec = {"/thong_tin": u.thong_tin, "/du_bao": u.du_bao_mot_ngay, "/dap_an": u.dap_an,
                "/tu_nhap": u.tu_nhap, "/ket_qua_ca_nam": u.ket_qua_ca_nam}.get(self.path)
        if viec is None:
            return self.tra_json(dict(loi="Không có chức năng này."), 404)
        try:
            dai = min(int(self.headers.get("Content-Length") or 0), 10_000)
            self.tra_json(viec(json.loads(self.rfile.read(dai) or "{}")))
        except (LoiNguoiDung, json.JSONDecodeError) as e:
            self.tra_json(dict(loi=str(e) if isinstance(e, LoiNguoiDung) else "Yêu cầu không đọc được."), 400)

    def log_message(self, *_):
        pass                                # không in từng yêu cầu ra Terminal


def main():
    cong = int(sys.argv[1]) if len(sys.argv) > 1 else 3100
    try:
        TrangWeb.ung_dung = UngDung()
    except FileNotFoundError:
        raise SystemExit("Chưa có mô hình. Hãy chạy trước: python chay_lai_tu_dau.py")
    try:
        may_chu = ThreadingHTTPServer(("127.0.0.1", cong), TrangWeb)
    except OSError:
        raise SystemExit(f"Cổng {cong} đang bận. Thử cổng khác: python app.py {cong + 1}")
    dia_chi = f"http://127.0.0.1:{cong}"
    print(f"Trang web đang chạy tại {dia_chi}\nGiữ cửa sổ này mở. Nhấn Ctrl+C để dừng.")
    if "--khong-mo" not in sys.argv:
        webbrowser.open(dia_chi)
    try:
        may_chu.serve_forever()
    except KeyboardInterrupt:
        print("Đã dừng.")


if __name__ == "__main__":
    main()
