# Báo cáo cá nhân · Day 23

- MSSV: 2A202603272
- Họ và tên: Nguyễn Thị Hồng Hạnh
- Tên nhóm: _(điền tên nhóm)_

## Phần việc và bằng chứng

| Phần việc | Mã quy tắc | Bằng chứng |
| --- | --- | --- |
| TODO-3: đối chiếu `events.csv` với nhãn từng frame | `su_kien_vs_frame`, `frame_thieu_su_kien`, `gia_tri_khong_hop_le`, `chong_lan` | `todo3_dms_su_kien_vs_frame` trong `src/kiem_cabin.py`. Lô luyện: `ngap_lech` 1/1, `nham_khong_su_kien` 1/1, `nhan_mat_sai` 1/1, không cờ lệch đáp án |
| TODO-4: EAR đối chiếu nhãn `eye`, ngưỡng theo từng clip | `ear_vs_nhan` | `todo4_dms_ear`. Lô luyện: `nhan_mat_sai` 1/1, clip đeo kính cab_9002 không bị cờ |
| (+) MAR và kịch bản | `mar_vs_nhan`, `lech_kich_ban` | `tuychon_dms_mar_kich_ban`. Lô chấm: cab_1008 124-175 là ngáp bị gán `talk`/`closed`; cab_1003 và cab_1007 lệch số sự kiện so với kịch bản |
| Xác nhận cờ DMS trên lô CAB-B01 | — | `ket-qua/issue_list.csv` I-101 đến I-108, ảnh cắt trong `ket-qua/issue/` |

Thử trước khi tin quy tắc:

- **TODO-3:** thử trên dòng sai cố ý (nhãn `Open`, `gaze` trống, sự kiện `yawning`, hai `yawn` chồng nhau) và dòng đúng (hai sự kiện liền kề không chồng, đủ các giá trị hợp lệ). Dòng sai đều bị cờ, dòng đúng không bị cờ.
- **TODO-4:** chạy ngưỡng chung 0,2 trước. Clip đeo kính cab_9002 có EAR khi mở khoảng 0,216 nên bị cờ nhầm khoảng 75–81 frame mỗi mắt. Sau đó đổi sang ngưỡng 45% trung vị EAR mở của từng clip.
- **MAR:** xem phân bố trước khi chọn ngưỡng 0,5. Miệng khép khoảng 0,05, nói chuyện thật tối đa khoảng 0,3, ngáp khoảng 1,0.

Tôi có dùng trợ lý AI để viết code. Quy tắc và ngưỡng lấy từ docstring, `cabin_chuan.py` và bảng mã QC. Mỗi cờ trong issue list đều được mở biểu đồ EAR/MAR và frame giữa đoạn trước khi quyết.

## Điều rút ra

Cùng một cờ `ear_vs_nhan` có thể cần hai cách sửa ngược nhau.

- **cab_1004 92-109 (I-101):** EAR cả hai mắt khoảng 0,05, frame 100 mắt nhắm thật. Nhãn `eye=open` sai, phải sửa thành `closed`.
- **cab_1003 154-171 (I-102):** chỉ mắt trái tụt EAR, mắt phải bình thường. Frame 162 có vệt lóa trên tròng kính trái, mắt vẫn mở. Nhãn đúng; điểm Bài 3 bám sai mí do lóa, phải đặt lại điểm 14–21.

Nếu sửa hàng loạt theo cờ, I-102 sẽ bị đổi nhầm thành mắt nhắm. Dấu hiệu phân biệt tôi dùng là hai mắt cùng tụt hay chỉ một mắt tụt, rồi mở frame để xác nhận.

Một lỗi có thể bỏ lọt là ngáp bị gán nhầm thành nói chuyện mà không có sự kiện nào. Kiểm tra sự kiện so với frame (TODO-3) không bắt được, vì nhãn frame không có `yawn`. Chỉ MAR mới thấy được: cab_1008 có MAR khoảng 0,9 suốt 52 frame. Khi xử lý, tôi đặt ngưỡng đủ cao và yêu cầu ≥ 10 frame liên tục để không cờ nhầm người đang nói chuyện thật (cab_1005).
