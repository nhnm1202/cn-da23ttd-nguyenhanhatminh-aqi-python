"""So kết quả vừa chạy với các con số trong báo cáo. Chạy sau buoc_4 (và buoc_5 nếu có)."""
from dung_chung import BO_MAU, CHAM_DIEM, MO_HINH, THU_THEM, doc_csv


def tim(tep, cot_ten, ten, cot):
    for d in doc_csv(tep):
        if d[cot_ten] == ten:
            return float(d[cot])
    raise KeyError(ten)


def main(kem_buoc_5=True):
    m24, dd, dm = MO_HINH / "diem_2024.csv", CHAM_DIEM / "doan_diem.csv", CHAM_DIEM / "doan_muc.csv"
    dem = lambda t: len(doc_csv(BO_MAU / f"{t}.csv"))
    # (nội dung, chỗ trong báo cáo, số trong báo cáo, số vừa chạy, số chữ số thập phân)
    so = [
        ("Số mẫu để học", "Bảng 3.7", 55484, dem("hoc_2021_2023"), 0),
        ("Số mẫu để chọn mô hình", "Bảng 3.7", 18352, dem("chon_2024"), 0),
        ("Số mẫu để chấm", "Bảng 3.7", 16377, dem("de_thi_2025"), 0),
        ("R1, MAE năm 2024", "Bảng 3.12", 13.333, tim(m24, "ma", "R1", "MAE"), 3),
        ("R3, Macro-F1 năm 2024", "Bảng 3.13", 0.3406, tim(m24, "ma", "R3", "MacroF1"), 4),
        ("T1, Macro-F1 năm 2024", "Bảng 3.13", 0.3438, tim(m24, "ma", "T1", "MacroF1"), 4),
        ("Mốc, MAE năm 2025", "Bảng 4.1", 12.52, tim(dd, "phuong_phap", "Mốc", "MAE"), 2),
        ("R1, MAE năm 2025", "Bảng 4.1", 12.13, tim(dd, "phuong_phap", "R1", "MAE"), 2),
        ("R1, R² năm 2025", "Bảng 4.1", 0.403, tim(dd, "phuong_phap", "R1", "R2"), 3),
        ("Mốc, Macro-F1 năm 2025", "Bảng 4.5", 0.350, tim(dm, "phuong_phap", "Mốc", "MacroF1"), 3),
        ("R3, Macro-F1 năm 2025", "Bảng 4.5", 0.311, tim(dm, "phuong_phap", "R3", "MacroF1"), 3),
        ("T1, Macro-F1 năm 2025", "Bảng 4.5", 0.307, tim(dm, "phuong_phap", "T1", "MacroF1"), 3),
        ("T1, Accuracy năm 2025 (%)", "Bảng 4.5", 74.5, 100 * tim(dm, "phuong_phap", "T1", "Accuracy"), 1),
    ]
    if kem_buoc_5 and (THU_THEM / "doan_muc.csv").exists():
        td, tm = THU_THEM / "doan_diem.csv", THU_THEM / "doan_muc.csv"
        so += [
            ("Hạ hai ngày ở Mono, MAE", "Bảng 4.6", 11.75, tim(td, "cach", "R1, hạ hai ngày ở Mono xuống 500", "MAE"), 2),
            ("Giới hạn 500, MAE", "Bảng 4.8", 11.58, tim(td, "cach", "R1, hạ mọi giá trị trên 500 xuống 500", "MAE"), 2),
            ("Trung bình hai số, MAE", "Bảng 4.10", 11.41, tim(td, "cach", "Trung bình (x1 + x2) / 2", "MAE"), 2),
            ("Cây quyết định, MAE", "Bảng 4.12", 12.34, tim(td, "cach", "Cây quyết định", "MAE"), 2),
            ("SVM, MAE", "Bảng 4.12", 11.03, tim(td, "cach", "SVM", "MAE"), 2),
            ("T1 thêm trọng số lớp, Macro-F1", "Bảng 4.8", 0.318, tim(tm, "cach", "T1, thêm trọng số lớp", "MacroF1"), 3),
            ("Cây quyết định, Macro-F1", "Bảng 4.14", 0.316, tim(tm, "cach", "Cây quyết định", "MacroF1"), 3),
            ("SVM, Macro-F1", "Bảng 4.14", 0.279, tim(tm, "cach", "SVM", "MacroF1"), 3),
        ]
    print("SO VỚI BÁO CÁO")
    print(f"   {'Nội dung':34}{'Báo cáo':10}{'Trong báo cáo':>14}{'Vừa chạy':>12}   Kết quả")
    lech = 0
    for ten, cho, bao_cao, vua_chay, n in so:
        khop = abs(vua_chay - bao_cao) <= 0.5 * 10 ** -n + 1e-9
        lech += not khop
        print(f"   {ten:34}{cho:10}{bao_cao:>14.{n}f}{vua_chay:>12.{n}f}   {'khớp' if khop else 'LỆCH'}")
    print(f"   {len(so) - lech}/{len(so)} con số khớp với báo cáo")
    return lech == 0


if __name__ == "__main__":
    raise SystemExit(0 if main() else 1)
