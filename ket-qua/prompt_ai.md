# Nhờ trợ lý AI viết quy tắc kiểm QC — Mặt nạ dây an toàn phủ tay (`mat_na_phu_tay`)

- **Người thực hiện:** Tạ Ngọc Huyền Trang (`2A202603251`) — Nhóm **Vicieo**
- **Quy tắc chọn viết:** `mat_na_phu_tay` (Bài 2 × Bài 4, thuộc `todo6_bai2_mat_na` trong `src/kiem_cabin.py`)
- **Lưu ý bảo mật dữ liệu:** Chỉ cung cấp schema JSON/CSV và tọa độ giả lập cho trợ lý AI; **không dán ảnh mặt hay video**.

---

## 1. Prompt đã dùng (đủ 4 phần)

> **1. Dữ liệu vào:**
> - `oms/instances_default.json` (COCO 1.0): danh sách ảnh có `id`, `width` (1280), `height` (800); danh sách `annotations` có `id`, `image_id`, `category_id` (`person` hoặc `seatbelt`), `bbox`, `segmentation` (list polygon `[x1, y1, x2, y2, ...]`), `attributes` (`seatbelt` có `part` ∈ `{"diagonal", "lap"}`, `seat` ∈ `{"S1".."S5"}`).
> - `oms/pose_points.csv`: các cột `image_id, person_ann_id, point, x, y, occluded, outside, scope`. Điểm cổ tay là `point = 10` (`co_tay_R`) và `point = 11` (`co_tay_L`), đơn vị pixel trên ảnh 1280×800. Nối pose với box `person` qua `person_ann_id`.
> - Hàm được gọi trong `src/kiem_cabin.py` nhận dict `L` đã nạp sẵn (`L["coco"]`, `L["ten_lop"]`, `L["anh"]`, `L["pose"]`).
>
> **2. Quy tắc (theo guideline Bài 2 · Day22-OMS & Bài 4 · Human Pose 17):**
> - Mặt nạ dây an toàn chỉ được tô **pixel nhìn thấy**; nếu bàn tay/cổ tay che ngang dây chéo thì phải cắt tách mặt nạ thành nhiều polygon chừa vùng tay.
> - Với mỗi ảnh, duyệt mọi `person` và kiểm tra 2 điểm cổ tay `point in (10, 11)`.
> - Chỉ xét điểm **Visible**: `x != ""` và `occluded == "0"` và `outside == "0"`.
> - Nếu pixel `(round(x), round(y))` của cổ tay Visible nằm bên trong bất kỳ mặt nạ `seatbelt` có `attributes["part"] == "diagonal"` nào trong cùng ảnh, phát cờ `mat_na_phu_tay`.
> - Nếu cả 2 cổ tay của cùng một `person` rơi vào cùng một mặt nạ, chỉ báo 1 cờ cho cặp `(mask_id, person_id)`.
>
> **3. Kết quả ra:**
> - Gọi hàm `flag(phan, doi_tuong, vi_tri, quy_tac, muc, bai, chi_tiet)` có sẵn trong `src/kiem_cabin.py` để ghi vào `report.csv` (`ket-qua/report_CAB-B01.csv`):
>   - `phan="oms"`, `doi_tuong=str(img_id)`, `vi_tri=f"ann={mask_id};{person_id}"`, `quy_tac="mat_na_phu_tay"`, `muc="cao"`, `bai="Bài 2"`, `chi_tiet` nêu rõ mã mặt nạ, mã person, số điểm cổ tay và tọa độ pixel.
>
> **4. Ràng buộc:**
> - Chỉ dùng `Pillow` (`PIL.Image`, `PIL.ImageDraw.polygon`) và `numpy` (đã có trong `requirements.txt`), đặt import cục bộ trong hàm để không sửa đầu file chung của nhóm.
> - Không đọc ảnh `.jpg` hay video `.mp4`; vẽ polygon ra ảnh nhị phân `mode="L"` kích thước `(w, h)` theo metadata ảnh trong COCO.
> - Kiểm tra biên `0 <= xi < w` và `0 <= yi < h` trước khi truy cập mảng `mask[yi, xi]`.

---

## 2. Kết quả thử trước khi tin (5 ca sai cố ý + 5 ca đúng)

Bộ kiểm thử giả lập (dữ liệu tọa độ nhân tạo trên lưới 1280×800) chạy trực tiếp hàm `todo6_bai2_mat_na(L)` trong `src/kiem_cabin.py`:

### Bộ 5 ca SAI cố ý — Kết quả: **5/5 cờ** (đạt)

| Mã ca | Mô tả dữ liệu thử | Kết quả script | `vi_tri` xuất ra |
| --- | --- | --- | --- |
| `SAI-1` | Cổ tay phải (`point=10`, Visible) tại `(982, 600)` nằm giữa mặt nạ dây chéo S1 (`#201`) | 1 cờ `mat_na_phu_tay` | `ann=201;101` |
| `SAI-2` | Cổ tay trái (`point=11`, Visible) tại `(950, 645)` nằm trong mặt nạ dây chéo S1 (`#202`) | 1 cờ `mat_na_phu_tay` | `ann=202;102` |
| `SAI-3` | Cổ tay phải (`point=10`, Visible) tại `(1038, 520)` gần mép trên mặt nạ dây chéo (`#203`) | 1 cờ `mat_na_phu_tay` | `ann=203;103` |
| `SAI-4` | Cổ tay trái (`point=11`, Visible) tại `(292, 600)` nằm trong mặt nạ dây chéo ghế S2 (`#204`) | 1 cờ `mat_na_phu_tay` | `ann=204;104` |
| `SAI-5` | Cổ tay phải (`point=10`, Visible, tọa độ thập phân `938.4, 660.2`) nằm trong polygon thứ 2 của dây chéo tách đoạn (`#205`) | 1 cờ `mat_na_phu_tay` | `ann=205;105` |

### Bộ 5 ca ĐÚNG — Kết quả: **0/5 cờ** (đạt)

| Mã ca | Mô tả dữ liệu thử | Kết quả script | Lý do không cờ |
| --- | --- | --- | --- |
| `DUNG-1` | Hai cổ tay `10, 11` Visible nằm ngoài mặt nạ dây chéo S1 | 0 cờ | Điểm nằm ngoài vùng polygon |
| `DUNG-2` | Mặt nạ dây chéo tách 2 polygon chừa khoảng trống quanh cổ tay `10` tại `(982, 600)` (tay đặt trên dây / khoanh tay đúng chuẩn) | 0 cờ | Pixel cổ tay nằm ở khe hở giữa 2 polygon |
| `DUNG-3` | Cổ tay `10` trùng tọa độ mặt nạ nhưng `occluded=1` | 0 cờ | Điểm bị che không phải Visible |
| `DUNG-4` | Cổ tay `10` có `outside=1` và tọa độ trống `x=""` | 0 cờ | Bỏ qua điểm Outside/trống tọa độ |
| `DUNG-5` | Cổ tay `10` Visible nằm trên mặt nạ `part=lap` (dây ngang hông) | 0 cờ | Quy tắc chỉ kiểm `part=diagonal` |

### Kiểm chứng thực tế trên lô luyện và lô chấm
- **Lô luyện `luyen/CAB-L01`:** Bắt trúng **1/1** lỗi `mask_phu_tay` (ảnh `9`, `ann=49;48`) và **0 cờ nhầm** trên ảnh `11` (người khoanh tay hợp lệ có mặt nạ tách 2 polygon).
- **Lô chấm `lo/CAB-B01`:** Bắt **1 cờ** mức `cao` tại ảnh `21` (`ann=146;145`), đã mở ảnh bằng `xem.py` xác nhận lỗi thật (`I-306`), và **0 cờ nhầm** trên ảnh `22`, `24` (dây chéo tách 2 polygon hợp lệ).

---

## 3. Những chỗ phải rà soát và sửa lại từ code AI gợi ý ban đầu

1. **Thứ tự chỉ số mảng numpy `(y, x)` thay vì `(x, y)`:** Bản nháp đầu của AI kiểm tra `mask[xi, yi]` dễ gây lỗi sai vị trí hoặc `IndexError` do ảnh rộng `1280` cao `800`. Đã sửa thành `mask[yi, xi]` kèm điều kiện biên `0 <= xi < w and 0 <= yi < h`.
2. **Định dạng `vi_tri` cần cả hai mã annotation:** Bản nháp đầu chỉ ghi `ann=<mask_id>`. Theo bảng mã QC và yêu cầu grader, cần ghi đủ cả mã mặt nạ và mã person dạng `ann=<mask_id>;<person_id>` và khử trùng lặp bằng tập `da_bao` nếu cả 2 cổ tay cùng nằm trong 1 mặt nạ.
3. **Mặt nạ đa polygon (`segmentation` có >1 phần tử):** Cần duyệt vòng lặp qua mọi `poly` trong `b.get("segmentation")` khi vẽ lên cùng một ảnh nhị phân, tránh chỉ lấy `segmentation[0]` sẽ bỏ sót lỗi như ca `SAI-5` và làm sai diện tích khi kiểm tra `mat_na_trung`.
4. **Kiểu dữ liệu `occluded` / `outside` từ `csv.DictReader`:** Trong `pose_points.csv`, các cột đọc lên là chuỗi `"0"` / `"1"` (không phải số nguyên `0` / `1`). Đã chuẩn hóa so sánh chuỗi `r["occluded"] != "0" or r["outside"] != "0"` và kiểm tra `r["x"] != ""` trước khi ép `float`.
