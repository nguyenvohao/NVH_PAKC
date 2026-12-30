---
name: NVH_PAKC
description: >-
  Hệ thống Multi-Agent đọc bản vẽ Kiến trúc (.pdf/.dwg/.dxf/ảnh), tự động binh
  Phương án Kết cấu sơ bộ (PA KC), tính toán và lập Mặt bằng Tải trọng đầy đủ tất cả
  các tầng (từ Đà kiềng Tầng 1 đến Tầng Mái, bao gồm toàn bộ tường ngăn 100 mm trên
  dầm và trên sàn), xuất hồ sơ PDF khổ A3 lưu vào G:\My Drive\1.TAI LIEU\70. AI\TESTING
  để kỹ sư duyệt trên PDF-XChange Editor trước khi tự động dựng mô hình 3D qua ETABS MCP.
  Kích hoạt khi người dùng gửi mặt bằng kiến trúc và yêu cầu: binh phương án kết cấu,
  lập mặt bằng tải trọng, xuất PDF PA KC xem trước, hoặc dựng mô hình ETABS từ bản vẽ KT.
---

# Skill: Hệ Thống Multi-Agent Binh PA KC → MB Tải Trọng (PDF) → Mô Hình ETABS (`binh-pa-kc-etabs`)

Quy trình 7 bước phối hợp **6 Agent chuyên môn + 1 Orchestrator** để chuyển hồ sơ Kiến trúc thành hồ sơ PDF **Phương án Kết cấu & Mặt bằng Tải trọng** chuẩn xác để Kỹ sư kiểm duyệt trước khi tự động hóa dựng mô hình **ETABS (`.edb`)**.

---

## Đầu vào & Đầu ra mặc định (Tương thích Đa Máy qua Google Drive)

> **Lưu ý đồng bộ 3 máy (PC Công ty / PC Nhà / Laptop cá nhân):** Không hardcode đường dẫn cục bộ `C:\Users\...`. Luôn ưu tiên lưu workspace dữ liệu JSON trung gian và file PDF đầu ra trên **Google Drive** (tự động nhận diện gốc `My Drive` / `Drive của tôi` chứa thư mục `1.TAI LIEU`), để có thể làm tiếp trên bất kỳ máy nào.

- **Đầu vào:** File bản vẽ Kiến trúc (`.pdf`, `.dwg`, `.dxf` hoặc ảnh mặt bằng/mặt cắt) do Kỹ sư cung cấp.
- **Thư mục làm việc dự án (JSON, script & PNG kiểm tra — đồng bộ qua Drive):** `<DriveRoot>\1.TAI LIEU\70. AI\TESTING\<TenDuAn>_Workspace\` (`arch_data.json`, `structural_scheme.json`, `loads.json`, `qa_report.md`).
- **Thư mục xuất PDF xem trước (BẮT BUỘC MẶC ĐỊNH):**
  `<DriveRoot>\1.TAI LIEU\70. AI\TESTING\<TenDuAn>_PAKC_MB_TaiTrong_v<N>.pdf` (ví dụ: `G:\My Drive\1.TAI LIEU\70. AI\TESTING\...`).
- **Phần mềm mở xem/duyệt PDF ưu tiên:**
  **PDF-XChange Editor** (`C:\Program Files\Tracker Software\PDF Editor\PDFXEdit.exe`, tự dò `Program Files (x86)` hoặc trình xem mặc định nếu máy khác cài khác đường dẫn).
- **Tiêu chuẩn khóa phiên bản:** `TCVN 2737:2023` (Tải trọng & tác động), `TCVN 5574:2018` (Kết cấu BTCT), `TCVN 9386:2025` (Kháng chấn).

---

## Kiến trúc Phân vai Multi-Agent

Chi tiết nhiệm vụ và giới hạn của từng Agent xem tại [MULTI_AGENT_ROLES.md](./references/MULTI_AGENT_ROLES.md):

| Mã | Agent | Đầu vào | Đầu ra chuẩn |
|---|---|---|---|
| `00` | **Orchestrator** *(Điều phối)* | Hồ sơ KT + yêu cầu Kỹ sư | Quản lý luồng chạy, kiểm soát `Data Missing` & **Review Gate** |
| `01` | **KT Reader** *(Đọc Kiến trúc)* | `100%` trang KT (`high` res) | `arch_data.json` (lưới, cao độ, lỗ mở, công năng, toàn bộ tường 100/200) |
| `02` | **Binh PA KC** *(Thiết kế sơ bộ)* | `arch_data.json` | `structural_scheme.json` (vật liệu, cột, dầm chính/phụ, đà kiềng, sàn, mái) |
| `03` | **Tải trọng** *(Tính tải Python)* | `arch_data.json` + `structural_scheme.json` | `loads.json` (bắt buộc có `Calculation_Logs` & `Standard_Method`) |
| `04` | **CAD/PDF** *(Xuất bản vẽ A3)* | 3 file JSON chuẩn | `<TenDuAn>_PAKC_MB_TaiTrong_v<N>.pdf` tại thư mục `TESTING` |
| `06` | **QA/Verify** *(Thẩm tra chéo)* | JSON + PDF (Vòng 1) / ETABS (Vòng 2) | `qa_report.md` (`PASS` / `WARN` / `FAIL`) |
| `05` | **ETABS** *(Mô hình hóa 3D)* | **Xác nhận duyệt PDF** + 3 file JSON | `Model.edb` + ảnh chụp 3D & mặt bằng gán tải từ ETABS MCP |

---

## Quy trình thực hiện chuẩn (7 bước)

### Bước 1 — Đọc ĐẦY ĐỦ 100% trang Kiến trúc ở độ phân giải cao (Agent 01)
1. Đọc lướt tổng thể để nắm số lượng trang, sau đó **bắt buộc đọc `MediaResolution: "high"` toàn bộ 100% các trang (`N/N`)**:
   - Toàn bộ mặt bằng: Hầm (nếu có), **Tầng 1 (Đà kiềng/nền trệt)**, các tầng lầu, và **Tầng Mái** (tuyệt đối không bỏ sót trang Mặt bằng Mái).
   - Toàn bộ **Mặt đứng** và **Mặt cắt** để chốt chính xác cao độ từng sàn, phần mái phẳng, mái dốc (`i = 2%`), dầm giật cấp cửa lấy sáng, hộp kỹ thuật, sàn âm WC (`-100 mm`) và tường cánh kiến trúc mặt đứng.
2. Đối chiếu diện tích phòng in trên KT với tọa độ `(x, y)` để định vị chính xác mọi vách ngăn lệch trục.
3. Vết đầy đủ **100% đoạn tường xây dày `100 mm` và `200 mm`** trên tất cả các tầng (cả tường nằm trên trục dầm lẫn tường ngăn xây trực tiếp trên sàn).
4. Xuất `arch_data.json` theo đúng cấu trúc tại [HANDOFF_SCHEMA.md](./references/HANDOFF_SCHEMA.md). Mọi mâu thuẫn (ví dụ tên file khác địa điểm trong khung tên) hoặc thiếu dữ kiện (ĐCCT, dung tích bồn nước) phải đưa vào `data_missing`, **cấm tự bịa âm thầm**.

### Bước 2 — Binh Phương án Kết cấu sơ bộ cho TẤT CẢ các tầng (Agent 02)
Áp dụng quy tắc chọn sơ bộ tiết diện tại [LOAD_AND_SIZING_RULES.md](./references/LOAD_AND_SIZING_RULES.md):
1. Lập phương án đầy đủ cho **mọi cao trình**: từ **Hệ Đà kiềng Tầng 1**, các sàn tầng lầu, khối tum đến **Hệ dầm – sàn Tầng Mái** (bao gồm cả cột cấy khối tum nếu biên tum lùi vào trong và cột/giằng kẹp tường cánh mặt đứng).
2. Không đặt cột thừa ở hai trục quá sát nhau (`≤ 1.2 m`) nếu có thể vượt nhịp dầm hợp lý.
3. Bổ sung **dầm phụ khóa biên ô cầu thang** và **dầm phụ đỡ tường bao khối tum**. Với các tường ngăn `100 mm` xây trực tiếp trên sàn `S120`, thể hiện vết tường nét đứt trên MB Kết cấu kèm ghi chú gia cường `2Ø12` dưới chân tường.
4. Xuất `structural_scheme.json`.

### Bước 3 — Tính tải trọng bằng Script Python xác định (Agent 03)
1. **Cấm nhẩm tay.** Sử dụng/tùy biến script mẫu [calc_loads_template.py](./scripts/calc_loads_template.py) để tính toán và xuất `loads.json` kèm `Calculation_Logs`.
2. Phân tách chính xác chiều cao tường theo điều kiện đỡ và chiều cao thực từng tầng (xem chi tiết tại [LOAD_AND_SIZING_RULES.md](./references/LOAD_AND_SIZING_RULES.md)):
   - Tường trên dầm: $h_{\text{rõ}} = H_{\text{tầng}} - h_{\text{dầm}}$.
   - Tường `100 mm` trực tiếp trên sàn: $h_{\text{rõ}} = H_{\text{tầng}} - h_{\text{sàn}}$ (đồng thời tính tải quy đổi tương đương $q_{\text{eq}}$ trên từng ô sàn để đối chiếu).
   - Chiều cao tường tầng áp mái (ví dụ Tầng 3 lên Tầng Mái) phải tính đến đúng cốt **Sàn Mái thực tế**, không tính vọt lên đỉnh tường thu hồi.
   - Đầy đủ tải gờ chắn nước mái, tường thu hồi, cửa kính lấy sáng mái và hoạt tải mái (`0.75 kN/m²` cho mái không sử dụng, `5.0 kN/m²` hoặc theo dung tích thực cho phòng bồn nước).

### Bước 4 — Xuất hồ sơ PDF khổ A3 vào thư mục `TESTING` (Agent 04)
1. Sử dụng/tùy biến script mẫu [render_pakc_pdf_template.py](./scripts/render_pakc_pdf_template.py) để sinh bộ bản vẽ khổ **A3 ngang** gồm đầy đủ:
   - **Các tờ `KC-01...`:** Mặt bằng PA KC của **tất cả các tầng (T1 Đà kiềng → T2 → T3 → ... → Tầng Mái)** + **Sơ đồ Mặt cắt đối chiếu cao độ** + Bảng thống kê vật liệu & tiết diện.
   - **Các tờ `KC-02...`:** Mặt bằng Tải trọng của **tất cả các tầng (T1 → Tầng Mái)**, phân màu trực quan `SDL | LL` (`kN/m²`) và gắn nhãn pill `Mã:qk` (`kN/m`) cho **cả tường ngang lẫn tường đứng (100 mm và 200 mm)**.
   - **Tờ `KC-03`:** Bảng thống kê chi tiết tọa độ, chiều dài, giá trị tải của từng đoạn tường `100 mm`, bảng cao độ ETABS, tổ hợp tải trọng và bảng QA vòng 1.
2. Lưu trực tiếp file PDF vào:
   `G:\My Drive\1.TAI LIEU\70. AI\TESTING\<TenDuAn>_PAKC_MB_TaiTrong_v<N>.pdf`

### Bước 5 — Kiểm tra trực quan (Visual Gate) & Thẩm tra QA Vòng 1 (Agent 06)
1. **Bắt buộc** đọc lại toàn bộ các ảnh preview `.png` của từng trang PDF bằng `read_file` để kiểm tra:
   - Không có nhãn dầm/tường nào đè lên tiêu đề, đường kích thước hoặc khung tên.
   - Đầy đủ 100% các tầng (đặc biệt kiểm tra đã có **Tầng Mái** và **Đà kiềng Tầng 1** chưa).
   - Không chữ trắng trên nền trắng.
2. Nếu phát hiện lỗi hiển thị → chỉnh lại tọa độ nhãn/tỷ lệ và xuất lại PDF ngay trước khi báo cáo.
3. Ghi kết quả kiểm tra vào `qa_report.md` và mở sẵn file PDF trên **PDF-XChange Editor** nếu người dùng đang làm việc trực tiếp trên máy:
   ```powershell
   Start-Process -FilePath "C:\Program Files\Tracker Software\PDF Editor\PDFXEdit.exe" `
     -ArgumentList '"G:\My Drive\1.TAI LIEU\70. AI\TESTING\<TenDuAn>_PAKC_MB_TaiTrong_v<N>.pdf"'
   ```

### Bước 6 — Cổng Kiểm duyệt của Kỹ sư (Review Gate — BẮT BUỘC DỪNG)
1. Trình bày ngắn gọn ra chat:
   - Link `file:///` trỏ tới file PDF trong `G:\My Drive\1.TAI LIEU\70. AI\TESTING\`.
   - Tóm tắt lưới trục, cao độ các tầng (đến Tầng Mái), tiết diện sơ bộ, các mức tải chính (`SDL`, `LL`, `WALL 100/200`) và danh sách `Data Missing` / `UNVERIFIED`.
2. Hỏi rõ Kỹ sư:
   > *"Anh/chị có đồng ý với phương án kết cấu và mặt bằng tải trọng bản `v<N>` này để tôi tiến hành dựng mô hình ETABS không?"*
3. Nếu Kỹ sư gửi ảnh khoanh sửa hoặc yêu cầu điều chỉnh → cập nhật JSON và xuất bản `v<N+1>` (không ghi đè mất lịch sử phiên bản cũ nếu cần đối chiếu), mở lại trên PDF-XChange Editor.
4. **Chỉ chuyển sang Bước 7 khi Kỹ sư xác nhận rõ ràng (`Đồng ý`, `OK`, `Duyệt`, `Approved`).**

### Bước 7 — Dựng mô hình ETABS tự động & QA Vòng 2 (Agent 05 & Agent 06)
1. Đọc hướng dẫn của `etabs` MCP server và thực hiện đúng trình tự trong [MULTI_AGENT_ROLES.md](./references/MULTI_AGENT_ROLES.md):
   - Khởi tạo/kết nối model, đặt đơn vị `kN_m_C`, khai báo stories (đủ từ `BASE` → `T1` → ... → `MAI`).
   - Khai báo vật liệu, tiết diện cột/dầm/đà kiềng/sàn.
   - Dựng cột, dầm chính, dầm phụ, sàn và khoét đúng các lỗ mở cầu thang / hộp kỹ thuật.
   - Với **tường ngăn `100 mm` nằm trực tiếp trên sàn**: dựng dầm ảo (`None` / null property) theo đúng tọa độ `(x1, y1) → (x2, y2)` trong `loads.json` để gán chính xác tải đường `WALL` (`kN/m`) lên sàn.
   - Khai báo `Load Patterns` (`DL` có `SelfWeightMultiplier = 1.0`; `SDL`, `WALL`, `LL` = `0.0`), tổ hợp tải trọng, restraints chân cột và diaphragm.
   - Lưu file `.edb`, chụp ảnh 3D + mặt bằng tải trọng bằng `etabs_render_view` / `etabs_screenshot`.
2. Chạy **Agent 06 (QA Vòng 2)** đối chiếu số lượng tầng, cấu kiện và tổng tải trọng giữa `loads.json` ↔ ETABS trước khi bàn giao hoàn tất.

---

## Checklist nghiệm thu bắt buộc trước khi trình PDF

- [ ] Đã đọc High-Res đủ `100%` số trang (`N/N`) của file Kiến trúc gốc.
- [ ] Hồ sơ PDF có đủ mặt bằng từ **Tầng 1 (Đà kiềng)** đến **Tầng Mái** + sơ đồ Mặt cắt đối chiếu cao độ.
- [ ] Đã gán đủ 100% các đoạn tường dày `100 mm` (cả ngang lẫn đứng, cả trên dầm lẫn trên sàn) và hiệu chỉnh đúng chiều cao tường từng tầng.
- [ ] `loads.json` được xuất từ script Python có đầy đủ `Calculation_Logs`.
- [ ] Đã xem trực quan `100%` các trang PNG bằng `read_file` — không chồng chữ, không cắt bảng.
- [ ] File PDF đã lưu thành công (`> 0 bytes`) tại `G:\My Drive\1.TAI LIEU\70. AI\TESTING\`.
