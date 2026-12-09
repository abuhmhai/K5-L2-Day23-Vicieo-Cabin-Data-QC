# Nhóm Day 23 · Cabin Data QC

- Tên nhóm: Vicieo
- Level/lớp: AI20K K5 · L2, ca chiều
- URL fork public: https://github.com/abuhmhai/K5-L2-Day23-Vicieo-Cabin-Data-QC

| MSSV | Họ và tên | Phần việc | Người kiểm chéo |
| --- | --- | --- | --- |
| 2A202603275 | Hoàng Minh Hải | Trưởng nhóm: fork, tích hợp `src/kiem_cabin.py`, chấm lô luyện sau mỗi lần gộp, chạy `ket-qua/report_CAB-B01.csv`, Ô 4 và quyết định lô, soát hồ sơ nộp | Tạ Ngọc Huyền Trang |
| 2A202603305 | Lâm Hoài Kim Ngân | Hồ sơ: TODO-1 phiếu đồng ý, TODO-2 chia tập và ma trận phủ, xác nhận cờ hồ sơ (issue I-001…) | Đặng Gia Tuấn |
| 2A202603272 | Nguyễn Thị Hồng Hạnh | DMS: TODO-3 sự kiện so với nhãn frame, TODO-4 EAR theo từng clip, xác nhận cờ DMS (issue I-101…) | Lâm Hoài Kim Ngân |
| 2A202603067 | Đặng Gia Tuấn | Điểm mặt và pose: TODO-5 cấu trúc Bài 3, TODO-7 pose Bài 4, xác nhận cờ Bài 3 và pose (issue I-201…) | Nguyễn Thị Hồng Hạnh |
| 2A202603251 | Tạ Ngọc Huyền Trang | OMS: TODO-6 mặt nạ dây an toàn, xác nhận toàn bộ cờ OMS mức cao (issue I-301…), `ket-qua/prompt_ai.md` | Hoàng Minh Hải |

| Việc | Người phụ trách | Bằng chứng |
| --- | --- | --- |
| Setup và tích hợp script | Hoàng Minh Hải | `src/kiem_cabin.py`; lô luyện sau TODO-3/4: 35 cờ, precision bắt buộc 33,3%, recall 42,3% (11/26) theo `src/cham_report.py` |
| Đối chiếu cờ DMS, OMS và hồ sơ | Nguyễn Thị Hồng Hạnh (DMS), Tạ Ngọc Huyền Trang (OMS), Lâm Hoài Kim Ngân (hồ sơ), Đặng Gia Tuấn (Bài 3, pose) | `ket-qua/issue_list.csv`, ảnh cắt trong `ket-qua/issue/` |
| Tổng hợp Ô 4 và quyết định lô | Hoàng Minh Hải | `report/team/group_report.md` |
| Soát fork và hồ sơ nộp | Hoàng Minh Hải | `ket-qua/report_CAB-B01.csv` chạy lại từ commit cuối |
