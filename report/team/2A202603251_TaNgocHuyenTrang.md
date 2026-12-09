# Báo cáo cá nhân · Day 23

- **MSSV:** 2A202603251
- **Họ và tên:** Tạ Ngọc Huyền Trang
- **Tên nhóm:** Vicieo

## Phần việc và bằng chứng

1. **Viết quy tắc bắt buộc `TODO-6` — Mặt nạ dây an toàn (Bài 2)** trong `src/kiem_cabin.py` (hàm `todo6_bai2_mat_na`):
   - Cài đặt đủ 3 mã quy tắc: `thieu_mat_na` (person `belt=fastened` thiếu mặt nạ `part=diagonal`), `mat_na_phu_tay` (cổ tay pose `10, 11` Visible nằm trong mặt nạ dây chéo, định dạng `ann=<mask>;<person>`), `mat_na_trung` (2 mặt nạ trùng nhau `> 30%` diện tích mặt nạ nhỏ hơn bằng `PIL.ImageDraw.polygon` + `numpy`).
   - Xử lý tránh cờ chéo với các lỗi khác: không cờ nhầm `thieu_mat_na` khi person đã có dây chéo chồng lên box (lỗi `seat_theo_hong`) hoặc cả 2 vai đều không Visible (lỗi `belt_khong_can_cu`).
   - Kết quả chấm trên lô luyện `luyen/CAB-L01`: `mask_phu_tay` **1/1**, `that_day_khong_mask` **1/1**, **0 cờ nhầm**.
2. **Viết quy tắc điểm cộng OMS nâng cao (`tuychon_oms_nang_cao`)** trong `src/kiem_cabin.py`:
   - Cài đặt đủ 4 mã: `seat_theo_hong` (trung điểm hông 12–13 so với `so_do_ghe.json`), `belt_khong_can_cu` (`belt=fastened` khi 2 vai 6, 7 không Visible), `ghe_tre_lech` (person nằm trong box `child_seat` nhưng lệch `seat`), `ghe_tre_khong_tre` (cờ mức thấp cho `child_seat` chưa có `person` child).
   - Kết quả chấm trên lô luyện `luyen/CAB-L01`: bắt đủ **3/3** lỗi điểm cộng OMS (`belt_doan` 1/1, `seat_theo_dau` 1/1, `thieu_tre` 1/1).
3. **Mở ảnh xác nhận cờ OMS trên lô chấm `lo/CAB-B01`** bằng `src/xem.py`, cắt ảnh vào `ket-qua/issue/` và ghi `ket-qua/issue_list.csv` (dải mã `I-301` đến `I-314`):
   - Đã xác nhận **toàn bộ 6/6 cờ OMS mức `cao`** từ phần cơ bản và Bài 2 (`I-301` ảnh 3 `trung_ghe`, `I-302` ảnh 9 `tre_ghe_lai`, `I-303` ảnh 12 `thieu_thuoc_tinh`, `I-304` ảnh 17 `thieu_mat_na`, `I-305` ảnh 19 `mat_na_trung`, `I-306` ảnh 21 `mat_na_phu_tay`) — cả 6 đều là `loi_that`.
   - Đã xác nhận thêm **8 cờ OMS nâng cao** (`I-307`..`I-314`), phân biệt rõ **4 `loi_that`** (ảnh `15` `ghe_tre_lech`, ảnh `33` `belt_khong_can_cu`, ảnh `38` `seat_theo_hong`, ảnh `36` thiếu nhãn trẻ trong ghế trẻ em) và **4 `hop_le`** (ghế trẻ em trống thật ở ảnh `10, 18, 37, 39`).
4. **Hoàn thiện quy tắc nhờ AI** trong `ket-qua/prompt_ai.md`: prompt đủ 4 phần cho quy tắc `mat_na_phu_tay`, thử nghiệm đạt **5/5** ca sai cố ý và **0/5** ca đúng, ghi rõ 4 lỗi đã rà soát và sửa từ code AI.

## Điều rút ra

- **Cờ cần kiểm tay — `ghe_tre_khong_tre` (`I-310` ảnh 36 vs `I-311` ảnh 10 trên `lo/CAB-B01`):** Vì script QC chỉ đọc file JSON/CSV mà không nhìn ảnh, máy không thể tự phân biệt một `child_seat` không có `person` đi kèm là *ghế trống thật* hay *bỏ sót nhãn trẻ*. Khi mở 5 ảnh bị gắn cờ `ghe_tre_khong_tre` bằng `xem.py`, 4 ảnh (`10, 18, 37, 39`) là ghế trống **hợp lệ**, nhưng ảnh `36` (`ann=237`, `I-310`) lộ rõ có một trẻ em ngồi bên trong ghế trẻ em S3 bị thiếu hẳn nhãn `person` và pose. Đây là minh chứng rõ ràng cho nguyên tắc *"báo cáo là câu hỏi — mở ảnh rồi mới quyết"*: nếu chỉ tin mù quáng vào script hoặc xóa cờ mức thấp thì sẽ bỏ lọt lỗi nghiêm trọng về an toàn trẻ em, còn nếu sửa hàng loạt theo cờ thì sẽ gán nhầm trẻ vào ghế trống.
- **Tương tác giữa các quy tắc và lỗi dễ bỏ lọt:** Khi viết `thieu_mat_na`, nếu chỉ đối chiếu `seat` của `person` với `seat` của `seatbelt` sẽ dễ cờ nhầm ở ca `seat_theo_dau` (ảnh `3` lô luyện, ảnh `38` lô chấm) hoặc ca `belt_doan` bị che ngực (ảnh `13` lô luyện, ảnh `33` lô chấm). Ngoài ra, script OMS hiện chưa tự phát hiện được trường hợp thiếu hoàn toàn cả box `person` lẫn `child_seat` hoặc box vẽ quá lỏng — những lỗi này cần được kiểm soát bằng việc lấy mẫu ngẫu nhiên ngoài cờ khi chốt Ô 4.
