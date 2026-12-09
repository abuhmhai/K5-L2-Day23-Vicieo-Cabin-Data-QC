# Báo cáo cá nhân · Day 23

- MSSV: 2A202603305
- Họ và tên: Lâm Hoài Kim Ngân
- Tên nhóm: Vicieo

## Phần việc và bằng chứng

Phụ trách phần hồ sơ (Ô 1, Ô 2, Ô 3) trong `src/kiem_cabin.py`.

| Phần việc | Mã quy tắc | Bằng chứng |
| --- | --- | --- |
| TODO-1: kiểm phiếu đồng ý (`todo1_hoso_phieu`) | `thieu_phieu`, `phieu_khong_ton_tai`, `phieu_sai_nguoi`, `phieu_khong_hop_le` | Chỉ xét dòng `source=real`. Phiếu phải tồn tại, đúng `person_id`, đủ 6 ô tick, `nguoi_tick=nguoi_tham_gia`, không `da_rut`. Lô luyện: `thieu_phieu` 1/1, `phieu_da_rut` 1/1, `phieu_thieu_muc` 1/1 |
| TODO-2: chia tập và ma trận phủ (`todo2_hoso_chia_tap_ma_tran`) | `synth_trong_test`, `ro_ri_nguoi`, `o_thieu` | Lô luyện: `synth_trong_test` 2/2, `ro_ri_nguoi` 1/1, `o_thieu` 3/3. Duyệt đủ 3 hàng × 5 cột trong `muc_tieu.json` nên bắt được cả ô 0 clip |
| Kết quả trên lô chấm CAB-B01 | | 27 cờ hồ sơ: `phieu_khong_hop_le` 14 (phiếu C021 đã rút, C045 do nhân viên tick, C026 thiếu ô rút lại), `thieu_phieu` 2, `phieu_sai_nguoi` 1, `synth_trong_test` 3, `ro_ri_nguoi` 1 (P002), `o_thieu` 3, `danh_tinh` 3. Đối chiếu trong `ket-qua/issue_list.csv` I-001 đến I-012 |

Sau khi TODO-1 lên fork, nhóm gỡ checker thiếu phiếu cơ bản khỏi `main()`. Lô luyện bớt 21 cờ nhầm trên ảnh synthetic, precision bắt buộc tăng từ 33,3% lên 94,7%.

## Điều rút ra

Cờ `danh_tinh` ở `cab_2019.mp4` (I-003) là cờ đúng mẫu nhưng không phải lỗi. Checker cơ bản bắt chữ "GPS" trong ghi chú, mà ghi chú dòng này là "GPS tắt khi thu": không có tọa độ nên không lộ vị trí. Ngược lại `cab_2252.mp4` (I-002) ghi "GPS 21.0285,105.8542" là lộ vị trí thật. Hai dòng cùng chữ GPS nhưng một lỗi thật, một hợp lệ, nên phải đọc ghi chú trước khi quyết. Quy tắc nâng cao nên chỉ cờ khi có cặp số thập phân dạng tọa độ.
