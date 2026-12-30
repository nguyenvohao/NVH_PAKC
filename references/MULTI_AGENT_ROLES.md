# Phân vai Chi tiết Hệ thống Multi-Agent (`binh-pa-kc-etabs`)

Tài liệu này quy định ranh giới trách nhiệm và quy tắc bàn giao giữa 7 vai trò Agent trong pipeline **Kiến trúc → PA KC & MB Tải trọng (PDF) → ETABS**.

---

## 1. Agent 00 — Orchestrator (Điều phối trung tâm)
- Kiểm tra thông tin đầu vào, điều phối tuần tự `Agent 01 → 02 → 03 → 04 → 06 (Vòng 1)`.
- Duy trì **Nguồn dữ liệu duy nhất (SSOT)** thông qua 3 file JSON chuẩn (`arch_data.json`, `structural_scheme.json`, `loads.json`).
- **Giữ chốt Review Gate:** Tuyệt đối không cho phép `Agent 05 (ETABS)` chạy khi chưa có xác nhận rõ ràng (`Đồng ý` / `OK` / `Duyệt`) của Kỹ sư trên bản PDF xem trước.
- Khi Kỹ sư phản hồi chỉnh sửa (ví dụ khoanh mũi tên đỏ trên PDF-XChange Editor), định tuyến quay lại đúng Agent cần cập nhật và tăng số phiên bản `v1 → v2 → v3`.

---

## 2. Agent 01 — KT Reader (Đọc & Bóc tách Kiến trúc)
- **Quy tắc số 1:** Phải đọc **đủ 100% số trang (`N/N`) ở `MediaResolution: "high"`**. Nghiêm cấm chỉ đọc vài trang đầu rồi suy đoán tầng mái.
- Trích xuất:
  1. Hệ lưới trục X, Y (quy về gốc `(0, 0)` thống nhất).
  2. Toàn bộ cao độ các tầng từ Mặt đứng & Mặt cắt (`BASE`, `T1`, `T2`, ..., `MAI`, cao độ sàn âm WC, cao độ mái phẳng, mái dốc `i = 2%`, đỉnh tường thu hồi / tường cánh mặt đứng).
  3. Lỗ mở sàn (ô cầu thang bộ, giếng trời, thông tầng, hộp kỹ thuật xuyên sàn/mái).
  4. Ranh giới và diện tích từng phòng/khu chức năng (dùng diện tích in trên KT để kiểm tra chéo tọa độ tường lệch trục).
  5. **Danh mục đầy đủ 100% tường xây (`100 mm` và `200 mm`) trên mọi tầng**, ghi rõ tọa độ điểm đầu `start [x1, y1]`, điểm cuối `end [x2, y2]` và loại đỡ dự kiến (`beam` hay `slab`).
  6. Ghi rõ mọi điểm thiếu hoặc mâu thuẫn vào `data_missing`.

---

## 3. Agent 02 — Binh PA KC (Thiết kế Phương án Kết cấu Sơ bộ)
- Đề xuất hệ kết cấu chịu lực chính theo `TCVN 5574:2018` cho **toàn bộ các tầng từ Đà kiềng Tầng 1 đến Tầng Mái**.
- Bố trí cột khung chính, cột cấy khối tum (nếu tầng tum thu hẹp lùi khỏi lưới trục chính), và cột/giằng kẹp tường cánh kiến trúc cao trên mái.
- Bố trí dầm khung chính, đà kiềng Tầng 1, dầm phụ khóa biên ô thang, dầm phụ đỡ tường bao khối tum, dầm giật cấp cửa lấy sáng mái.
- Chọn sơ bộ cấp bền bê tông thực tế (`B25`, `B30`, ...), cốt thép (`CB400-V` / `CB500-V`, `CB240-T`) và tiết diện theo bội số `50 mm` (sàn bội số `10–20 mm`).

---

## 4. Agent 03 — Tải trọng (Tính toán Tải trọng Xác định)
- Chạy script Python để tính toán toàn bộ `SDL`, `WALL`, `LL`, thông số gió/động đất sơ bộ và tổ hợp tải trọng theo `TCVN 2737:2023` và `TCVN 9386:2025`.
- Bắt buộc xuất mảng `Calculation_Logs` lưu công thức và kết quả trung gian của từng loại tải và từng đoạn tường.
- Không cộng trùng trọng lượng bản thân kết cấu BTCT (`DL` dùng `self_weight_mult = 1.0`).

---

## 5. Agent 04 — CAD/PDF (Xuất Bản vẽ Xem trước khổ A3)
- Kết xuất bộ bản vẽ PDF khổ **A3 ngang** lưu trực tiếp vào `G:\My Drive\1.TAI LIEU\70. AI\TESTING\<TenDuAn>_PAKC_MB_TaiTrong_v<N>.pdf`.
- Thể hiện đầy đủ:
  - Tất cả mặt bằng Kết cấu (`T1 Đà kiềng` → `Tầng Mái`) + **Sơ đồ Mặt cắt đối chiếu cao độ**.
  - Tất cả mặt bằng Tải trọng (`T1` → `Tầng Mái`) với phân vùng màu công năng và nhãn pill `Mã:qk` trên từng đoạn tường (cả ngang lẫn đứng).
  - Trang thống kê chi tiết từng đoạn tường `100 mm`, bảng cao độ ETABS, tổ hợp tải trọng, cảnh báo `Data Missing` và dòng miễn trừ trách nhiệm.

---

## 6. Agent 05 — ETABS (Mô hình hóa qua ETABS MCP)
- **Chỉ kích hoạt sau Review Gate.**
- Trình tự chuẩn khi gọi `etabs` MCP tools:
  1. `etabs_connect` / `etabs_new_model` → `etabs_set_units` (`kN_m_C`).
  2. `etabs_set_stories` (khớp bảng `stories` trong `arch_data.json`).
  3. `etabs_define_material` → `etabs_define_frame_section` (cột, dầm, đà kiềng, và tiết diện `None` / null beam) → `etabs_define_area_section` (sàn, mái).
  4. `etabs_add_frames` (cột, dầm, đà kiềng + các đoạn dầm ảo `None` tại vị trí tường `100 mm` nằm trực tiếp trên sàn) → `etabs_add_areas` (sàn các tầng + sàn mái, trừ đúng ô mở).
  5. `etabs_set_restraints` (chân cột `BASE`) → `etabs_assign_diaphragm` (`T2`, `T3`, `MAI`).
  6. `etabs_define_load_patterns` → `etabs_define_combinations` → `etabs_assign_loads` (`SDL` & `LL` lên sàn; `WALL` lên dầm thực và dầm ảo trên sàn).
  7. `etabs_save_model` → `etabs_render_view` / `etabs_screenshot`.

---

## 7. Agent 06 — QA/Verify (Thẩm tra Độc lập 2 Vòng)
- **Vòng 1 (Trước Review Gate):** Kiểm tra đã đọc `N/N` trang KT, đủ mặt bằng đến Tầng Mái, đủ 100% đoạn tường `100 mm`, chiều cao tường khớp hiệu số cao độ tầng thực tế, có `Calculation_Logs`, và đã kiểm tra trực quan `100%` ảnh PNG không lỗi chồng chữ.
- **Vòng 2 (Sau Agent 05):** Kiểm tra số lượng tầng, cột, dầm, diện tích sàn và tổng phản lực tĩnh tải/hoạt tải trong ETABS khớp với tính toán trong `loads.json`.
