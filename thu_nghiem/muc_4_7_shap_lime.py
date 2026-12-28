"""Mục 4.7: giải thích R1 và T1 bằng SHAP và LIME (Hình 4.9, 4.10, 4.11 và Bảng 4.15).

Tệp này cần SHAP và LIME, không có trong runtime. Dùng một bản Python cài trên máy:
    pip install -r requirements.txt shap==0.54.1 lime==0.2.0.1
    python thu_nghiem/muc_4_7_shap_lime.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))      # để tìm thấy chung.py

from chung import *

try:
    import shap
    from lime.lime_tabular import LimeTabularExplainer
except ImportError:
    raise SystemExit("Chưa có SHAP và LIME. Xem cách cài ở đầu tệp này.")


def main():
    hoc, _, cham = nap()
    X, X25 = hoc["X2"], cham["X2"]
    r1 = rung_diem().fit(X, hoc["y"])
    r500 = rung_diem().fit(X, np.minimum(hoc["y"], 500))
    t1 = rung_muc().fit(X, hoc["muc"])
    giai = {"R1": shap.TreeExplainer(r1), "R1, giới hạn 500": shap.TreeExplainer(r500)}
    gop = {t: g.shap_values(X25) for t, g in giai.items()}
    nen = {t: float(np.ravel(g.expected_value)[0]) for t, g in giai.items()}
    gop_T1 = np.asarray(shap.TreeExplainer(t1).shap_values(X25))       # mẫu × đặc trưng × mức
    # Mức xuất phát cộng các phần đóng góp phải bằng đúng dự báo
    assert np.abs(nen["R1"] + gop["R1"].sum(1) - r1.predict(X25)).max() < 1e-6

    vi_tri = {(c, str(D)): i for i, (c, D) in enumerate(cham["khoa"])}
    mariposa, tehama = vi_tri["043", "2025-01-01"], vi_tri["103", "2025-02-06"]
    luu("4_7_shap_hai_ngay", [dict(mo_hinh=t, ngay=n, xuat_phat=nen[t], phan_x1=g[i, 0], phan_x2=g[i, 1], du_bao=nen[t] + g[i].sum())
                              for t, g in gop.items() for n, i in (("Mariposa 01/01/2025", mariposa), ("Tehama 06/02/2025", tehama))])

    dong = [dict(mo_hinh=t, giai_thich="Điểm AQI", x1=np.abs(g[:, 0]).mean(), x2=np.abs(g[:, 1]).mean()) for t, g in gop.items()]
    dong += [dict(mo_hinh="T1", giai_thich=f"Xác suất mức {n}", x1=100 * np.abs(gop_T1[:, 0, j]).mean(), x2=100 * np.abs(gop_T1[:, 1, j]).mean())
             for j, n in enumerate(("Tốt", "Trung bình"))]
    luu("4_7_shap_trung_binh", dong)

    sai = (r1.predict(X25) > 200) & (cham["y"] <= 100)
    sach = ~sai & (X25[:, 0] < 25)
    luu("4_7_shap_vung_x1_thap", [dict(nhom=n, so_mau=k.sum(), **{f"phan_x1_{t}": g[k, 0].mean() for t, g in gop.items()})
                                  for n, k in (("25 mẫu đoán quá cao", sai), ("x1 dưới 25, các mẫu còn lại", sach))])

    # LIME tạo mẫu giả ngẫu nhiên, nên chạy với 20 hạt giống để xem kết quả có đổi không
    dong = []
    for hat in range(42, 62):
        for ten, kieu, ham, nhan in (("R1", "regression", r1.predict, 1), ("T1, mức Tốt", "classification", t1.predict_proba, 0)):
            g = LimeTabularExplainer(X, mode=kieu, feature_names=["x1", "x2"], random_state=hat)
            e = g.explain_instance(X25[mariposa], ham, num_features=2, num_samples=5000, **({} if nhan else dict(labels=(0,))))
            w = dict(e.as_map()[nhan])
            s = gop["R1"][mariposa] if nhan else gop_T1[mariposa, :, 0]
            dong.append(dict(mo_hinh=ten, hat_giong=hat, lime_x1=w[0], lime_x2=w[1], R2_cuc_bo=float(e.score), shap_x1=s[0], shap_x2=s[1]))
    luu("4_7_lime_mariposa", dong)


if __name__ == "__main__":
    main()
