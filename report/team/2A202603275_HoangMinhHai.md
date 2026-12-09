# Báo cáo cá nhân · Day 23

- MSSV: 2A202603275
- Họ và tên: Hoàng Minh Hải
- Tên nhóm: Vicieo

## Phần việc và bằng chứng

Trưởng nhóm, phụ trách tích hợp script, chấm lô luyện, Ô 4 và soát hồ sơ nộp.

- Tạo fork, điền `TEAM.md` (MSSV, phần việc, người kiểm chéo), chia TODO: Ngân TODO-1/2, Hạnh TODO-3/4, Tuấn TODO-5/7, Trang TODO-6.
- Gộp code của bốn bạn vào `src/kiem_cabin.py`, gỡ `hoso_thieu_phieu_co_ban` khỏi `main()` sau khi TODO-1 lên fork (commit "Bo checker thieu phieu co ban").
- Chấm lô luyện sau mỗi lần gộp bằng `src/cham_report.py`: bản gốc precision 26,7%, recall 30,8%; sau TODO-3/4 là 33,3% và 42,3%; sau TODO-1/5/7 là 94,7% và 69,2%; sau TODO-2 là 96,0% và 92,3%; sau TODO-6 là 96,3% và 100% (26/26). Báo từng loại lỗi còn 0/1 cho người phụ trách.
- Chạy `ket-qua/report_CAB-B01.csv` từ bản đủ 7 TODO (63 cờ), bổ sung issue hồ sơ I-001…I-012 (đối chiếu `manifest.csv`, `phieu_dong_y.csv`, `chia_tap.csv`) và Bài 3 I-201…I-204 (đối chiếu tọa độ `face_points.csv`), kiểm 42 dòng issue đủ 11 cột.
- Điền Ô 4 trong `report/team/group_report.md`: số liệu quét, 47 cờ đã mở (42 lỗi thật, 5 hợp lệ), mẫu 10 clip hồ sơ ngoài cờ, rủi ro và quyết định Hold kèm mã issue.

## Điều rút ra

Cờ I-102 (`ear_vs_nhan`, cab_1003 frame 154-171) là ca "cờ đúng nhưng sửa khác chỗ". Script thấy nhãn `eye=open` mà EAR mắt trái chỉ khoảng 0,04, thấp hơn nhiều mức mở của clip. Nếu tin cờ và đổi nhãn sang `closed` thì làm sai thêm: mắt phải vẫn ở mức mở bình thường và ảnh cho thấy mắt mở, chỉ các điểm 14–21 bị kéo vào vệt lóa trên kính. Việc đúng là sửa điểm Bài 3, giữ nhãn. Từ ca này em giữ nguyên tắc: report là câu hỏi, phải xem cả hai mắt và ảnh rồi mới quyết sửa nhãn hay sửa điểm.
