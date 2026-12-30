# Chuẩn Dữ liệu Bàn giao JSON (`HANDOFF_SCHEMA.md`)

Hệ đơn vị thống nhất trong toàn bộ JSON: tọa độ & chiều dài `m`, kích thước tiết diện `mm`, lực tập trung `kN`, tải đường `kN/m`, tải phân bố diện tích `kN/m²`.

---

## 1. `arch_data.json` (Đầu ra của Agent 01)
```json
{
  "project_name": "NHA TRANG VILLA",
  "version": "v3",
  "source_file": "G:\\My Drive\\...\\KT.pdf",
  "pages_verified_high_res": "9/9",
  "title_block": {
    "address": "...",
    "owner": "...",
    "architect": "...",
    "issue_date": "DD/MM/YYYY"
  },
  "units": "m",
  "grids_x": [{ "id": "4'", "coord": 0.0 }, { "id": "3", "coord": 3.0 }],
  "grids_y": [{ "id": "C", "coord": 0.0 }, { "id": "B", "coord": 1.98 }, { "id": "A", "coord": 6.23 }],
  "stories": [
    { "name": "BASE", "fl_m": -0.80, "sl_m": -0.80, "height_to_above_m": 1.20, "note": "Dinh mong gia dinh" },
    { "name": "T1", "fl_m": 0.45, "sl_m": 0.40, "height_to_above_m": 3.60, "note": "He da kieng Tang 1" },
    { "name": "T2", "fl_m": 4.05, "sl_m": 4.00, "height_to_above_m": 3.30, "note": "San Tang 2" },
    { "name": "T3", "fl_m": 7.35, "sl_m": 7.30, "height_to_above_m": 2.70, "note": "San Tang 3 len San Mai +10.00" },
    { "name": "MAI", "fl_m": 10.00, "sl_m": 10.00, "height_to_above_m": 1.18, "note": "San Mai phang +10.00 & mai doc i=2%" }
  ],
  "openings": [
    { "story": "T2", "type": "stair_opening", "label": "O THANG (MO)", "bounds": [4.20, 0.00, 8.70, 1.98] },
    { "story": "MAI", "type": "shaft_opening", "label": "HOP KT", "bounds": [8.80, 0.00, 9.45, 0.55] }
  ],
  "walls_100mm": [
    {
      "id": "W2-04",
      "story": "T2",
      "start": [3.00, 3.25],
      "end": [7.45, 3.25],
      "support": "slab",
      "slab_id": "S-32-BA",
      "desc": "Tuong hanh lang P. Ngu con"
    }
  ],
  "roof_details": {},
  "data_missing": []
}
```

---

## 2. `structural_scheme.json` (Đầu ra của Agent 02)
```json
{
  "version": "v3",
  "standard_method": "TCVN 5574:2018",
  "structural_system": "Khung BTCT toan khoi",
  "materials": [
    { "name": "B25", "type": "Concrete", "Rb_MPa": 14.5, "Eb_MPa": 30000, "density_kNm3": 25.0 },
    { "name": "CB400-V", "type": "Rebar (main)", "Rs_MPa": 350.0 }
  ],
  "sections": {
    "columns": [{ "name": "C220x350", "b_mm": 220, "h_mm": 350, "material": "B25", "note": "..." }],
    "beams": [{ "name": "B220x500", "b_mm": 220, "h_mm": 500, "material": "B25", "note": "..." }],
    "slabs": [{ "name": "S120", "t_mm": 120, "material": "B25", "note": "..." }]
  },
  "columns": [
    { "id": "C1", "grid": "4'-C", "x": 0.0, "y": 0.0, "section": "C220x300", "base_story": "BASE", "top_story": "MAI" }
  ],
  "floor_beams": [
    { "id": "BX-C2", "start": [3.0, 0.0], "end": [8.7, 0.0], "section": "B220x500", "stories": ["T2", "T3"] }
  ],
  "slabs": [
    { "id": "S-MAI-S", "bounds": [4.20, 0.00, 11.55, 3.03], "section": "S120", "stories": ["MAI"], "note": "..." }
  ],
  "base_restraint": "Fixed",
  "diaphragm": "Rigid",
  "notes": []
}
```

---

## 3. `loads.json` (Đầu ra của Agent 03)
Bắt buộc phải có hai trường kiểm toán `Standard_Method` và `Calculation_Logs`:
```json
{
  "version": "v3",
  "Standard_Method": "TCVN 2737:2023",
  "load_patterns": [
    { "name": "DL", "type": "Dead", "self_weight_mult": 1.0 },
    { "name": "SDL", "type": "SuperDead", "self_weight_mult": 0.0 },
    { "name": "WALL", "type": "SuperDead", "self_weight_mult": 0.0 },
    { "name": "LL", "type": "Live", "self_weight_mult": 0.0 }
  ],
  "sdl_types": {},
  "wall_types": {},
  "line_wall_segments": [
    {
      "id": "W2-04",
      "story": "T2",
      "thickness_mm": 100,
      "wall_type": "WALL_T2_100_SLAB",
      "support": "slab",
      "target_element": "S-32-BA",
      "start": [3.00, 3.25],
      "end": [7.45, 3.25],
      "length_m": 4.45,
      "q_k_kNm": 5.55,
      "q_d_kNm": 6.11,
      "total_Fk_kN": 24.70,
      "desc": "Tuong hanh lang P. Ngu con"
    }
  ],
  "equiv_slab_wall_check_T2": {},
  "live_loads": {},
  "lateral_params": {},
  "combinations": [],
  "Calculation_Logs": [
    { "type": "WALL_TYPE", "target": "WALL_T2_100_SLAB", "formula": "...", "q_k_kNm": 5.55, "q_d_kNm": 6.11 }
  ],
  "data_missing": []
}
```
