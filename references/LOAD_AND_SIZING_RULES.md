# Quy tắc Chọn Sơ bộ Tiết diện & Tính Tải trọng (`LOAD_AND_SIZING_RULES.md`)

Áp dụng cho giai đoạn **Binh Phương án Kết cấu sơ bộ (Agent 02)** và **Lập Mặt bằng Tải trọng (Agent 03)** trước khi kiểm chứng nội lực bằng ETABS.

---

## 1. Quy tắc Chọn Sơ bộ Tiết diện (`TCVN 5574:2018`)

- **Cấp bền bê tông thực tế:**
  - Nhà phố / Biệt thự thấp tầng (`≤ 4` tầng): ưu tiên `B25` ($R_b = 14.5\text{ MPa}$, $E_b = 30{,}000\text{ MPa}$).
  - Nhà nhiều tầng (`5–15` tầng): `B30` – `B35`.
  - Thép dọc chủ: `CB400-V` ($R_s = 350\text{ MPa}$) hoặc `CB500-V` ($R_s = 435\text{ MPa}$); thép đai `CB240-T` ($R_{sw} = 170\text{ MPa}$).
- **Dầm khung chính & dầm phụ:**
  - Dầm chính một nhịp / liên tục: $h_d \approx \left(\frac{1}{10} \div \frac{1}{12}\right) L$, bề rộng $b_d \in \{200, 220, 250, 300\}\text{ mm}$ (làm tròn $h_d$ theo bội số `50 mm`).
  - Dầm phụ / dầm khóa biên ô thang / dầm mái tum nhẹ: $h_d \approx \left(\frac{1}{12} \div \frac{1}{15}\right) L$, tối thiểu `200×300` hoặc `200×350 mm`.
  - Đà kiềng Tầng 1 đỡ tường xây: `220×400 mm` (trục chính) và `200×350 mm` (đỡ tường ngăn 100 mm).
- **Bản sàn BTCT toàn khối:**
  - Sàn 2 phương nhịp `4.0 – 5.8 m`: chọn sơ bộ `S120` (`t = 120 mm`) để đảm bảo độ cứng chống võng và chịu được tường ngăn `100 mm` xây trực tiếp trên sàn (kèm gia cường `2Ø12` dưới chân tường).
  - Sàn khu vệ sinh hạ cốt (`-50` đến `-100 mm`) hoặc sàn mái dốc nhịp nhỏ: `S100` (`t = 100 mm`).
- **Cột BTCT:**
  - Biệt thự `3–4` tầng nhịp đến `5.7 m`: cột biên `220×300 mm`, cột giữa `220×350` hoặc `220×400 mm`; cột cấy tầng tum đỡ mái `200×250 mm`.

---

## 2. Công thức Tính Tải trọng Tường Xây (`TCVN 2737:2023`)

### 2.1 Trọng lượng đơn vị diện tích mặt tường (gồm vữa trát 2 mặt dày `15 mm`)
Với gạch rỗng đất sét nung ($\gamma_{\text{gạch}} = 14.0\text{ kN/m}^3$ — hoặc thay bằng `18.0 kN/m³` nếu hồ sơ chỉ định gạch đặc) và vữa xi măng ($\gamma_{\text{vữa}} = 18.0\text{ kN/m}^3$):
- **Tường dày `100 mm`:**
  $$g_{100} = 0.10 \times 14.0 + 2 \times 0.015 \times 18.0 = 1.40 + 0.54 = 1.94\text{ kN/m}^2$$
- **Tường dày `200 mm`:**
  $$g_{200} = 0.20 \times 14.0 + 2 \times 0.015 \times 18.0 = 2.80 + 0.54 = 3.34\text{ kN/m}^2$$

### 2.2 Tải phân bố dài trên dầm hoặc trên sàn (`kN/m`)
$$q_k = h_{\text{rõ}} \times g_{\text{tường}} \times \psi, \qquad q_d = \gamma_f \times q_k \quad (\gamma_f = 1.1)$$
Trong đó:
- **Tường đặt trên dầm:** $h_{\text{rõ}} = H_{\text{tầng}} - h_{\text{dầm}}$.
- **Tường `100 mm` đặt trực tiếp trên sàn:** $h_{\text{rõ}} = H_{\text{tầng}} - h_{\text{sàn}}$.
- **Hệ số giảm tải lỗ cửa $\psi$:**
  - Tường đặc không cửa / lan can / tường thu hồi mái: $\psi = 1.00$.
  - Tường ngăn phòng có cửa đi tiêu chuẩn: $\psi = 0.90$.
  - Tường biên mặt tiền nhiều cửa sổ / vách kính lớn: $\psi = 0.80 \div 0.85$.

### 2.3 Xử lý Tường `100 mm` trên Sàn trong PDF & ETABS
1. **Trên bản vẽ PDF (`KC-02` & `KC-03`):** Bắt buộc vẽ đúng vị trí từng đoạn tường `(x1, y1) → (x2, y2)` kèm nhãn `Mã:qk` (`kN/m`), đồng thời lập bảng quy đổi đều đối chiếu trên từng ô sàn:
   $$q_{\text{eq}} = \frac{\sum (q_{k,i} \cdot L_i)}{A_{\text{ô sàn}}} \quad (\text{kN/m}^2)$$
2. **Trong mô hình ETABS (Agent 05):** Dựng phần tử dầm ảo (`None` property, trọng lượng = 0, độ cứng = 0) trùng đúng tọa độ tường trên sàn và gán trực tiếp tải đường `WALL` (`kN/m`) để mô hình phản ánh đúng vị trí lực truyền lên bản sàn chia lưới phần tử hữu hạn (FEM).

---

## 3. Hoạt tải Sử dụng Thường gặp cho Nhà ở / Biệt thự (`TCVN 2737:2023 — Bảng 4`)

| Khu vực công năng | $q_k$ ($\text{kN/m}^2$) | $\gamma_f$ | $q_d$ ($\text{kN/m}^2$) | Ghi chú |
|---|---:|---:|---:|---|
| Phòng ở, phòng ngủ, phòng khách, phòng thờ, closet, WC | `1.50` | `1.3` | `1.95` | Bảng 4 — Mục A |
| Cầu thang bộ, hành lang chung, sảnh chính | `3.00` | `1.3` | `3.90` | Bảng 4 — Nhà ở |
| Ban công, sân thượng có tiếp cận sử dụng | `2.00` | `1.3` | `2.60` | Bảng 4 — Sân thượng (kiểm tra dải biên nếu cần) |
| Kho gia đình nhẹ (tầng tum) | `3.00` | `1.3` | `3.90` | Ghi rõ giả định nếu CĐT chưa chốt tải kho |
| Khu đặt bồn nước mái / tầng áp mái | `5.00` *(hoặc tính thực)* | `1.2` | `6.00` | Đối chiếu dung tích bồn thực tế / diện tích đỡ |
| Mái BTCT không sử dụng (chỉ lên bảo trì/sửa chữa) | `0.75` | `1.3` | `0.98` | Bảng 4 — Mái không sử dụng |
