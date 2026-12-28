"""Mục 3.6.4: một mẫu qua bốn mô hình rừng ngẫu nhiên (Bảng 3.11).

Mỗi mô hình học hai lần: đủ dữ liệu, và bỏ một mẫu có cùng đầu vào nhưng AQI rất cao.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))      # để tìm thấy chung.py

from chung import *

MARIPOSA = np.array([[44, 284 / 7]])


def main():
    hoc = nap()[0]
    X, y = hoc["X2"], hoc["y"]
    trung = np.flatnonzero(np.isclose(X, MARIPOSA).all(1))
    la = trung[np.argmax(y[trung])]
    print("Có", len(trung), "mẫu cùng đầu vào. Mẫu cao nhất:", hoc["khoa"][la][0], hoc["khoa"][la][1], y[la])
    giu = np.arange(len(y)) != la
    dong = []
    for i, (sau, nho) in enumerate(BON_CAP, 1):
        r = rung_diem(sau, nho).fit(X, y)
        bo = rung_diem(sau, nho).fit(X[giu], y[giu])
        nut = r.apply(MARIPOSA)[0]
        dong.append(dict(mo_hinh=f"R{i}", sau=sau, la=nho, so_la_trung_binh=np.mean([c.get_n_leaves() for c in r.estimators_]),
                         so_mau_cung_la=np.median([c.tree_.weighted_n_node_samples[n] for c, n in zip(r.estimators_, nut)]),
                         du_bao=r.predict(MARIPOSA)[0], khi_bo_mau_cao=bo.predict(MARIPOSA)[0]))
    luu("3_6_4_mariposa", dong)


if __name__ == "__main__":
    main()
