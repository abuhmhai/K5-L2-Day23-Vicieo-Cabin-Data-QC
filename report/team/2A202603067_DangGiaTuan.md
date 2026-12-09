# Báo cáo cá nhân · Day 23

- MSSV: 2A202603067
- Họ và tên: Đặng Gia Tuấn
- Tên nhóm: Vicieo

## Phần việc và bằng chứng

Phụ trách điểm mặt Bài 3 và pose Bài 4 trong `src/kiem_cabin.py`.

| Phần việc | Mã quy tắc | Bằng chứng |
| --- | --- | --- |
| TODO-5: cấu trúc 50 điểm mặt (`todo5_bai3_cau_truc`) | `trung_point_id`, `thieu_skeleton`, `occ_va_out`, `dao_trai_phai` | Gom theo (clip, frame, group), trái/phải theo ảnh bằng x trung bình mattrai so với matphai và longmaytrai so với longmayphai, gộp frame liền nhau bằng `gop_frame()`. Lô luyện: `trung_point_id` 1/1, `occ_va_out` 1/1, `dao_trai_phai` 1/1 |
| TODO-7: pose 17 điểm (`todo7_bai4_pose`) | `thieu_pose`, `pose_occ_out`, `pose_thieu_scope`, `pose_dao_lr` | L/R chỉ xét vai 6/7 và hông 12/13, không xét cổ tay vì khoanh tay là hợp lệ. Lô luyện: `pose_dao_lr` 1/1, `pose_thieu_scope` 1/1 |
| Kết quả trên lô chấm CAB-B01 | | Bài 3: cab_1002 30-60 đảo trái/phải, cab_1005 200-209 lặp điểm 20, cab_1006 20-80 thiếu skeleton longmayphai, cab_1006 220-230 điểm 27 vừa occluded vừa outside (issue I-201 đến I-204). Pose: ảnh 23, 26, 28, 31 (issue I-315 đến I-318) |

## Điều rút ra

Cờ `occ_va_out` ở cab_1006 frame 220-230 (I-204) cho thấy cờ chỉ nói hai thuộc tính mâu thuẫn, không nói thuộc tính nào sai. Điểm 27 có tọa độ khoảng (694; 380), nằm giữa khuôn mặt và trong khung hình, nên không thể là `outside`. Cách sửa đúng là giữ `occluded=1` và đặt `outside=0`, không xoá điểm. Tương tự, cờ `dao_trai_phai` ở cab_1002 phải xem frame liền kề (29 và 61 đúng chiều) để biết đây là lỗi gán trong đoạn, không phải người quay mặt.
