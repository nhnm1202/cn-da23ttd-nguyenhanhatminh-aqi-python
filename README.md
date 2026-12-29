# Mô hình máy học cho phân loại và dự đoán chất lượng không khí

Đồ án chuyên ngành. Dự báo điểm AQI và mức chất lượng không khí theo ngày cho 53 county ở California, dùng dữ liệu EPA AirData 2021–2025.

- Sinh viên: Nguyễn Hà Nhật Minh – MSSV 110123264 – Lớp DA23TTD
- Email: nhnminh1202@gmail.com
- Điện thoại: 0368356312
- Giảng viên hướng dẫn: ThS. Ngô Thanh Huy

## Chạy

Mở thư mục này bằng VS Code, mở terminal và gõ:

```powershell
.\runtime\python.exe chay_lai_tu_dau.py   # huấn luyện lại từ dữ liệu gốc, rồi so với báo cáo
.\runtime\python.exe app.py               # mở trang web tại http://127.0.0.1:3100
```

Các thư mục 1 đến 4 trong `ket_qua` xóa lúc nào cũng được. Chạy lệnh đầu là có lại. Thư mục 5 cần thêm `day_du`, thư mục 6 do các tệp trong `thu_nghiem` tạo ra.

| Lệnh khác | Việc làm |
|---|---|
| `.\runtime\python.exe chay_lai_tu_dau.py day_du` | Chạy thêm bước 5 (cây quyết định, SVM). Lâu hơn vì SVM học chậm |
| `.\runtime\python.exe -m unittest kiem_thu` | Chạy các bài kiểm thử |
| `.\runtime\python.exe app.py 8000` | Mở trang web ở cổng khác |

### Nếu tải từ GitHub

Thư mục `runtime` chứa sẵn Python và các thư viện, nhưng quá nặng nên không có trên GitHub. Hãy cài Python 3.15 bản 64 bit, rồi gõ:

```powershell
pip install -r requirements.txt
python app.py
```

Các lệnh khác cũng vậy: thay `.\runtime\python.exe` bằng `python`.

## Các bước

| Tệp | Đọc | Ghi vào `ket_qua` |
|---|---|---|
| `buoc_1_tao_mau.py` | Dữ liệu EPA trong `du_lieu` | `1_bo_mau`: hai đầu vào x₁, x₂ và đáp án của từng ngày |
| `buoc_2_huan_luyen.py` | Mẫu năm 2021–2023 và 2024 | `2_mo_hinh`: mười mô hình, điểm năm 2024, ba mô hình được chọn |
| `buoc_3_du_bao_2025.py` | Đề thi năm 2025, không có đáp án | `3_du_bao_2025` |
| `buoc_4_cham_diem.py` | Dự báo và đáp án năm 2025 | `4_cham_diem` |
| `buoc_5_thu_them.py` | Bộ mẫu | `5_thu_them`: cây quyết định, SVM, giới hạn AQI ở 500 |

## Các phép thử chi tiết

Mỗi tệp trong `thu_nghiem` ứng với một mục của báo cáo. Kết quả đã chạy nằm trong `ket_qua/6_thu_nghiem`. Muốn chạy lại, ví dụ:

```powershell
.\runtime\python.exe thu_nghiem\muc_4_3_gia_tri_rat_lon.py
```

| Tệp | Nội dung |
|---|---|
| `muc_3_3_3_aqi_tren_500.py` | Tính lại 52 giá trị AQI trên 500 từ nồng độ đo tại trạm |
| `muc_3_6_4_mariposa.py` | Mariposa qua bốn mô hình rừng ngẫu nhiên |
| `muc_4_1_va_4_2.py` | Kết quả từng county, các ngày ví dụ, khoảng tin cậy |
| `muc_4_3_gia_tri_rat_lon.py` | Vì sao R1 (đoán điểm) đoán quá cao ở Tehama |
| `muc_4_5_2_ba_thay_doi.py` | Giới hạn 500, mười đặc trưng, trọng số lớp |
| `muc_4_5_3_phep_tinh_don_gian.py` | So R1 (đoán điểm) với phép trung bình |
| `muc_4_5_4_ozone_pm25.py` | Thêm chỉ số Ozone và PM2.5 |
| `muc_4_6_cay_va_svm.py` | Cây quyết định và SVM, mất hơn 10 phút |
| `muc_4_7_shap_lime.py` | SHAP và LIME. Cần một bản Python cài trên máy, vì `runtime` không có hai thư viện này |

Các tệp còn lại:

- `dung_chung.py`: cách đổi điểm sang mức, cách chấm điểm, cách đọc ghi tệp.
- `so_voi_bao_cao.py`: so kết quả vừa chạy với các con số trong báo cáo.
- `kiem_thu.py`: kiểm thử những chỗ dễ sai, như dùng nhầm dữ liệu tương lai.
- `app.py` và `web`: trang web. Mô hình chạy thật mỗi khi bấm Dự báo.
- `thesis`: báo cáo đồ án (`doc`, `pdf`) và hình trình chiếu (`abs`).

## Bài toán

- **Đầu vào:** x₁ là AQI của ngày D − 2, x₂ là trung bình AQI từ D − 8 đến D − 2. D là ngày cần dự báo.
- **Đầu ra:** điểm AQI của ngày D và một trong sáu mức AQI.
- **Chia dữ liệu:** học bằng 2021–2023, chọn mô hình bằng 2024, chấm bằng 2025.
- **Mốc để so sánh:** lấy lại AQI của ngày D − 2.

| Năm 2025 (16.377 mẫu) | MAE | Macro-F1 | Accuracy |
|---|---:|---:|---:|
| Mốc | 12,52 | 0,350 | 72,4% |
| R1 (mô hình đoán điểm) | 12,13 | – | – |
| R3 (mô hình quy đổi: đoán điểm rồi đổi sang mức) | – | 0,311 | 72,6% |
| T1 (mô hình đoán mức) | – | 0,307 | 74,5% |

Phông chữ Be Vietnam Pro trong `web/fonts` dùng theo giấy phép OFL.
