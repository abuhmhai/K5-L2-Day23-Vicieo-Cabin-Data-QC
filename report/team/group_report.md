# Hồ sơ gói dữ liệu cabin GĐ2 — Ô 4: QC tự động (lô CAB-B01)

Người lập: Hoàng Minh Hải (nhóm Vicieo)   Ngày: 09/12/2026   Guideline: Day21-DMS Gán nhãn và kiểm tra · Day22-OMS và kiểm tra

Số liệu lấy từ `ket-qua/report_CAB-B01.csv`, tạo bằng `python src/kiem_cabin.py lo/CAB-B01 --out ket-qua/report_CAB-B01.csv` trên commit cuối của fork (đủ TODO-1 đến TODO-7 và ba phần tuỳ chọn). Tổng 63 cờ.

## 1. Máy quét gì
| Phần | Số mục quét | Số cờ | Cờ mức cao |
|---|---|---|---|
| Hồ sơ (manifest, phiếu, chia tập, ma trận) | 354 dòng manifest (300 clip thật, 54 ảnh synthetic), 56 phiếu, 110 người, 354 dòng chia tập, 15 ô ma trận | 27 | 24 |
| DMS (frame, sự kiện, Bài 3) | 8 clip / 2 880 frame, 11 sự kiện, 143 695 điểm mặt | 18 | 15 |
| OMS (Bài 1, 2, 4) | 40 ảnh / 264 nhãn (97 person, 10 child_seat, 7 item, 150 mặt nạ dây), 96 skeleton pose | 18 | 10 |

Cờ theo quy tắc: hồ sơ `phieu_khong_hop_le` 14, `danh_tinh` 3, `o_thieu` 3, `synth_trong_test` 3, `thieu_phieu` 2, `phieu_sai_nguoi` 1, `ro_ri_nguoi` 1; DMS `su_kien_vs_frame` 3, `ear_vs_nhan` 2, `frame_thieu_su_kien` 2, `lech_kich_ban` 2, và mỗi loại 1 cờ: `chong_lan`, `dao_trai_phai`, `end_nho_hon_start`, `gia_tri_khong_hop_le`, `mar_vs_nhan`, `occ_va_out`, `su_kien_qua_ngan`, `thieu_skeleton`, `trung_point_id`; OMS `ghe_tre_khong_tre` 5 (mức thấp), và mỗi loại 1 cờ: `belt_khong_can_cu`, `ghe_tre_lech`, `mat_na_phu_tay`, `mat_na_trung`, `pose_dao_lr`, `pose_occ_out`, `pose_thieu_scope`, `seat_theo_hong`, `thieu_mat_na`, `thieu_pose`, `thieu_thuoc_tinh`, `tre_ghe_lai`, `trung_ghe`.

Trên lô luyện CAB-L01, cùng phiên bản script đạt precision bắt buộc 96,3% và recall bắt buộc 100% (26/26) theo `src/cham_report.py`.

## 2. Người xem gì
- Đã mở ảnh/video hoặc bảng: 47 cờ, ghi thành 42 dòng trong `ket-qua/issue_list.csv` (hồ sơ I-001…I-012, DMS I-101…I-108, Bài 3 I-201…I-204, OMS I-301…I-318). Cách chọn: toàn bộ 10 cờ OMS mức cao, toàn bộ cờ OMS mức trung bình và thấp, mọi cờ DMS bắt buộc, và mỗi loại cờ hồ sơ ít nhất một mẫu.
- DMS và OMS mở bằng `src/xem.py`, ảnh cắt trong `ket-qua/issue/`. Bài 3 đối chiếu tọa độ trong `face_points.csv` ở frame trong đoạn và frame liền kề. Hồ sơ kiểm bằng tên bảng, khóa dòng và cột.
- 13 cờ hồ sơ còn lại cùng phiếu hoặc cùng lỗi với dòng đã mở (C021 đã rút: I-007; C045 nhân viên tick: I-008; C026 thiếu ô rút lại: I-009; syn_0002, syn_0003: I-010), nên đã được kiểm qua cùng dòng bảng. Chưa mở 3 cờ DMS tuỳ chọn: `mar_vs_nhan` cab_1008 124-175, `lech_kich_ban` cab_1003 và cab_1007.
- Trong 47 cờ đã mở: 42 lỗi thật, 5 hợp lệ -> precision ước lượng = 89 %. Năm ca hợp lệ: I-003 ghi chú "GPS tắt khi thu" không có tọa độ; I-311 đến I-314 ghế trẻ em trống không có trẻ.
- Mẫu kiểm tay ngoài cờ: 10 clip thật không bị cờ hồ sơ (cab_2162, cab_2048, cab_2009, cab_2171, cab_2238, cab_2210, cab_2304, cab_2199, cab_2073, cab_2109), kiểm phiếu đúng người, đủ 6 ô, người tham gia tự tick, còn hiệu lực, không lộ danh tính: 0 lỗi -> chưa thấy lỗi hồ sơ lọt. DMS và OMS chưa mở mẫu ngoài cờ trên lô chấm; ước lượng lỗi lọt dựa vào lô luyện ở mục 3.

## 3. Rủi ro đã biết (nói thật phần còn lọt)
- Loại lỗi script không thấy được: box lỏng hoặc lệch nhưng đủ thuộc tính; person bị thiếu hẳn nhãn khi không có child_seat để gợi ý; điểm mặt nằm ngoài hộp mặt và skeleton nhảy giữa hai frame (lô luyện bỏ lọt cả hai, `diem_ngoai_hop` 0/1, `nhay_diem` 0/1); nhãn head, gaze sai nhưng vẫn trong tập giá trị; mặt nạ dây tô thiếu pixel.
- Quy tắc còn báo nhầm nhiều: `ghe_tre_khong_tre` 4/5 cờ là ghế trống hợp lệ, giữ mức thấp và luôn mở ảnh. `lech_kich_ban` báo nhầm trên lô luyện (1 cờ không khớp đáp án) vì kịch bản là số dự kiến, không phải số thật. `danh_tinh` cơ bản cờ cả chữ "GPS" không kèm tọa độ (I-003); định sửa: chỉ cờ khi có cặp số thập phân dạng tọa độ.

## 4. Quyết định lô: Release / Hold / Rework
- Quyết định: **Hold**
- Lý do (dẫn mã issue): có lỗi thật ở cả ba phần nhưng khoanh vùng được và sửa được trên đúng dòng, clip, ảnh đã chỉ ra. Hồ sơ: dữ liệu của người đã rút đồng ý vẫn trong lô (I-007, 5 clip của P021), phiếu sai người, thiếu phiếu, phiếu không hợp lệ (I-004, I-005, I-006, I-008, I-009), lộ danh tính (I-001, I-002), synthetic trong test và rò rỉ người giữa train/test (I-010, I-011), ma trận thiếu ba ô (I-012). DMS: sự kiện lệch, thiếu, chồng hoặc đảo, nhãn mắt sai (I-101…I-108), lỗi cấu trúc 50 điểm (I-201…I-204). OMS: lỗi thuộc tính, mặt nạ dây và pose (I-301…I-310, I-315…I-318). Không chọn Rework vì lỗi nhãn không lặp có hệ thống trên toàn lô: mỗi loại 1–3 ca, và mẫu hồ sơ ngoài cờ không có lỗi.
- Việc phải xong trước khi gửi khách:
  1. Loại khỏi lô và mọi bản sao toàn bộ clip của P021; tạm giữ clip của P035, P039, P045, P026 và cab_2094 đến khi có phiếu hợp lệ.
  2. Đổi tên `Nguyen_Van_An_ngap.mp4`, xóa tọa độ ở cab_2252; chuyển syn_0001…0003 khỏi test; dồn clip của P002 về một tập.
  3. Sửa nhãn và điểm theo cột `viec_can_lam` của các issue DMS, Bài 3, OMS; chạy lại `src/kiem_cabin.py` để xác nhận các cờ đó hết.
  4. Ghi rõ với khách ba ô ma trận thiếu (khau_trang × nang_gat 0, × dem_ir 7, × ham 8 clip thật trên mục tiêu 10) hoặc thu bổ sung trước khi giao.
