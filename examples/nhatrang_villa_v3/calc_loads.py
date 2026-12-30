import sys
import json
import math
import os

if sys.stdout.encoding != 'utf-8':
    sys.stdout.reconfigure(encoding='utf-8')

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
with open(os.path.join(BASE_DIR, "arch_data.json"), "r", encoding="utf-8") as f:
    ARCH = json.load(f)

OUTPUT_PATH = os.path.join(BASE_DIR, "loads.json")
logs = []

def calc_sdl(name, layers, note=""):
    total_char, total_design = 0.0, 0.0
    details = []
    for desc, t, w, gf, is_area in layers:
        q_k = w if is_area else round(t * w, 3)
        q_d = round(q_k * gf, 3)
        total_char += q_k
        total_design += q_d
        details.append({"layer": desc, "t_m": t, "gamma_kNm3": None if is_area else w, "q_k_kNm2": q_k, "gamma_f": gf, "q_d_kNm2": q_d})
    res = {"name": name, "q_k_kNm2": round(total_char, 2), "q_d_kNm2": round(total_design, 2), "layers": details, "note": note}
    logs.append({"type": "SDL", "target": name, "result_k": res["q_k_kNm2"], "result_d": res["q_d_kNm2"], "details": details})
    return res

def calc_wall_unit(name, t_wall_m, h_clear_m, unit_weight_kNm3=14.0, plaster_both_kNm2=0.54, opening_factor=0.90, gamma_f=1.1):
    unit_area_kNm2 = round(t_wall_m * unit_weight_kNm3 + plaster_both_kNm2, 3)
    q_k = round(h_clear_m * unit_area_kNm2 * opening_factor, 2)
    q_d = round(q_k * gamma_f, 2)
    logs.append({
        "type": "WALL_TYPE", "target": name,
        "formula": f"{h_clear_m}*({t_wall_m}*{unit_weight_kNm3}+{plaster_both_kNm2})*{opening_factor}",
        "h_clear_m": h_clear_m, "q_k_kNm": q_k, "q_d_kNm": q_d
    })
    return {
        "name": name, "t_mm": int(round(t_wall_m * 1000)),
        "unit_area_kNm2": unit_area_kNm2, "h_clear_m": h_clear_m,
        "opening_factor": opening_factor, "q_k_kNm": q_k, "q_d_kNm": q_d, "gamma_f": gamma_f
    }

# 1. SDL across T2, T3, MAI
sdl_room = calc_sdl("SDL_PHONG_O", [
    ("Gach lat + keo dan (20mm)", 0.020, 20.0, 1.1, False),
    ("Vua can nen (30mm)", 0.030, 18.0, 1.3, False),
    ("Vua trat tran (15mm)", 0.015, 18.0, 1.3, False),
    ("Tran thach cao + MEP", 0.000, 0.30, 1.1, True),
], "Phong o, phong ngu, phong tho, closet, hanh lang")

sdl_wc = calc_sdl("SDL_WC_SAN_AM", [
    ("Gach chong truot + chong tham", 0.020, 20.0, 1.1, False),
    ("Vua tao doc & ton nen san am (100mm)", 0.100, 18.0, 1.3, False),
    ("Vua trat tran (15mm)", 0.015, 18.0, 1.3, False),
    ("Tran chong am + ong MEP", 0.000, 0.30, 1.1, True),
], "WC 02 & WC Master (ha cot -100mm)")

sdl_terrace = calc_sdl("SDL_SAN_THUONG", [
    ("Gach ngoai troi (20mm)", 0.020, 20.0, 1.1, False),
    ("Vua tao doc + chong tham (50mm)", 0.050, 18.0, 1.3, False),
    ("Vua trat tran (15mm)", 0.015, 18.0, 1.3, False),
], "San thuong / Kho / P. Bon nuoc T3")

sdl_roof_rc = calc_sdl("SDL_MAI_BTCT", [
    ("Vua tao doc i=2% + lop bao ve chong tham (45mm)", 0.045, 18.0, 1.3, False),
    ("Mang chong tham + cach nhiet mai", 0.000, 0.15, 1.2, True),
    ("Vua trat tran (15mm)", 0.015, 18.0, 1.3, False),
    ("Tran + den MEP duoi mai", 0.000, 0.16, 1.1, True),
], "San Mai BTCT +10.000 & Mai doc i=2% phia Bac")

# 2. WALL TYPES across T1 (H=3.60m), T2 (H=3.30m), T3 (H=2.70m to Mai +10.000), MAI (parapets up to +11.180)
wall_types = {
    # T1 (SL+0.40 -> T2 SL+4.00, H=3.60m)
    "WALL_T1_EXT_200": calc_wall_unit("WALL_T1_EXT_200", 0.20, 3.20, 14.0, 0.54, 0.80, 1.1),
    "WALL_T1_100_BEAM": calc_wall_unit("WALL_T1_100_BEAM", 0.10, 3.20, 14.0, 0.54, 0.90, 1.1),
    # T2 (SL+4.00 -> T3 SL+7.30, H=3.30m)
    "WALL_T2_EXT_200": calc_wall_unit("WALL_T2_EXT_200", 0.20, 2.90, 14.0, 0.54, 0.85, 1.1),
    "WALL_T2_100_BEAM": calc_wall_unit("WALL_T2_100_BEAM", 0.10, 2.95, 14.0, 0.54, 0.90, 1.1),
    "WALL_T2_100_SLAB": calc_wall_unit("WALL_T2_100_SLAB", 0.10, 3.18, 14.0, 0.54, 0.90, 1.1),
    # T3 (SL+7.30 -> MAI SL+10.00, H=2.70m -> clear under B200x350 = 2.35m!)
    "WALL_T3_TUM_200": calc_wall_unit("WALL_T3_TUM_200", 0.20, 2.35, 14.0, 0.54, 0.90, 1.1),
    "WALL_T3_100_BEAM": calc_wall_unit("WALL_T3_100_BEAM", 0.10, 2.35, 14.0, 0.54, 0.90, 1.1),
    "WALL_100_PARAPET": calc_wall_unit("WALL_100_PARAPET", 0.10, 1.10, 14.0, 0.54, 1.00, 1.1),
    "WALL_PARAPET_200_LOW": calc_wall_unit("WALL_PARAPET_200_LOW", 0.20, 1.10, 14.0, 0.54, 1.00, 1.1),
    # Facade sloped wing walls on axes 4' & 1 (sloping from +7.35 at A to +11.18 at C -> avg h = 2.12m)
    "WALL_T3_WING_200": calc_wall_unit("WALL_T3_WING_200", 0.20, 2.12, 14.0, 0.54, 1.00, 1.1),
    # MAI (+10.000) roof parapet & clerestory loads
    "WALL_MAI_C_200": calc_wall_unit("WALL_MAI_C_200", 0.20, 1.18, 14.0, 0.54, 1.00, 1.1),
    "WALL_MAI_KERB_200": calc_wall_unit("WALL_MAI_KERB_200", 0.20, 0.45, 14.0, 0.54, 1.00, 1.1),
    "WALL_MAI_CLERESTORY": {"name": "WALL_MAI_CLERESTORY", "t_mm": 100, "unit_area_kNm2": 0.80, "h_clear_m": 0.85, "opening_factor": 1.0, "q_k_kNm": 0.68, "q_d_kNm": 0.82, "gamma_f": 1.2},
}
logs.append({"type": "WALL_TYPE", "target": "WALL_MAI_CLERESTORY", "formula": "0.85m * 0.80 kN/m2", "q_k_kNm": 0.68, "q_d_kNm": 0.82})

line_wall_segments = []

# 200mm & Roof parapet segments across T1, T2, T3, MAI
other_segments = [
    # T1 perimeter 200mm on grade beams
    ("P1-C", "T1", [0.00, 0.00], [13.00, 0.00], "WALL_T1_EXT_200", "beam", "Tuong bien T1 truc C"),
    ("P1-A", "T1", [0.00, 6.23], [13.00, 6.23], "WALL_T1_EXT_200", "beam", "Tuong bien T1 truc A"),
    ("P1-4p", "T1", [0.00, 0.00], [0.00, 6.23], "WALL_T1_EXT_200", "beam", "Tuong bien T1 truc 4'"),
    ("P1-1", "T1", [13.00, 0.00], [13.00, 6.23], "WALL_T1_EXT_200", "beam", "Tuong bien T1 truc 1"),

    # T2 perimeter 200mm
    ("P2-C", "T2", [0.00, 0.00], [13.00, 0.00], "WALL_T2_EXT_200", "beam", "Tuong bien T2 truc C"),
    ("P2-A", "T2", [0.00, 6.23], [13.00, 6.23], "WALL_T2_EXT_200", "beam", "Tuong bien T2 truc A"),
    ("P2-4p", "T2", [0.00, 0.00], [0.00, 6.23], "WALL_T2_EXT_200", "beam", "Tuong bien T2 truc 4'"),
    ("P2-1", "T2", [13.00, 0.00], [13.00, 6.23], "WALL_T2_EXT_200", "beam", "Tuong bien T2 truc 1"),

    # T3 tum 200mm & terrace parapets
    ("P3-C-TER", "T3", [0.00, 0.00], [4.20, 0.00], "WALL_PARAPET_200_LOW", "beam", "Lan can bien T3 truc C (4'->4.2)"),
    ("P3-C-TUM", "T3", [4.20, 0.00], [11.55, 0.00], "WALL_T3_TUM_200", "beam", "Tuong nam khoi tum T3 (h=2.35m)"),
    ("P3-C-BK", "T3", [11.55, 0.00], [13.00, 0.00], "WALL_PARAPET_200_LOW", "beam", "Lan can sau T3 truc C"),
    ("P3-TUM-W", "T3", [4.20, 1.98], [4.20, 5.05], "WALL_T3_TUM_200", "beam", "Tuong tay khoi tum T3"),
    ("P3-TUM-N", "T3", [4.20, 5.05], [11.55, 5.05], "WALL_T3_TUM_200", "beam", "Tuong bac khoi tum T3"),
    ("P3-TUM-E", "T3", [11.55, 0.00], [11.55, 5.05], "WALL_T3_TUM_200", "beam", "Tuong dong khoi tum T3"),
    ("P3-A", "T3", [0.00, 6.23], [13.00, 6.23], "WALL_PARAPET_200_LOW", "beam", "Lan can san thuong T3 truc A"),
    ("P3-4p", "T3", [0.00, 0.00], [0.00, 6.23], "WALL_T3_WING_200", "beam", "Tuong canh mat dung truc 4' (TB 2.12m)"),
    ("P3-1", "T3", [13.00, 0.00], [13.00, 6.23], "WALL_T3_WING_200", "beam", "Tuong canh mat dung truc 1 (TB 2.12m)"),

    # MAI (+10.000) roof beams loads: south parapet up to +11.180, kerbs, clerestory window at y=3.03m
    ("PM-C", "MAI", [4.20, 0.00], [11.55, 0.00], "WALL_MAI_C_200", "beam", "Tuong thu hoi Mai truc C (+10.00->+11.18, h=1.18m)"),
    ("PM-M", "MAI", [4.20, 3.03], [11.55, 3.03], "WALL_MAI_CLERESTORY", "beam", "Cua kinh lay sang Mai tai y=3.03m (h=0.85m)"),
    ("PM-N", "MAI", [4.20, 5.05], [11.55, 5.05], "WALL_MAI_KERB_200", "beam", "Go chan nuoc / seno bien Bac Mai (h=0.45m)"),
    ("PM-W", "MAI", [4.20, 0.00], [4.20, 5.05], "WALL_MAI_KERB_200", "beam", "Go xay bien Tay Mai (h=0.45m)"),
    ("PM-E", "MAI", [11.55, 0.00], [11.55, 5.05], "WALL_MAI_KERB_200", "beam", "Go xay bien Dong Mai (h=0.45m)"),
]

for wid, st, s, e, wtype, sup, desc in other_segments:
    L = round(math.hypot(e[0] - s[0], e[1] - s[1]), 2)
    wt = wall_types[wtype]
    F_k = round(L * wt["q_k_kNm"], 2)
    line_wall_segments.append({
        "id": wid, "story": st, "thickness_mm": wt["t_mm"], "wall_type": wtype,
        "support": sup, "start": s, "end": e, "length_m": L,
        "q_k_kNm": wt["q_k_kNm"], "q_d_kNm": wt["q_d_kNm"], "total_Fk_kN": F_k, "desc": desc
    })

# 100mm interior walls across T1, T2, T3
slab_wall_force_check = {}
for w in ARCH["walls_100mm"]:
    s, e = w["start"], w["end"]
    L = round(math.hypot(e[0] - s[0], e[1] - s[1]), 2)
    if w.get("parapet"):
        wtype = "WALL_100_PARAPET"
    elif w["story"] == "T1":
        wtype = "WALL_T1_100_BEAM"
    elif w["story"] == "T3":
        wtype = "WALL_T3_100_BEAM"
    elif w["support"] == "beam":
        wtype = "WALL_T2_100_BEAM"
    else:
        wtype = "WALL_T2_100_SLAB"

    wt = wall_types[wtype]
    F_k = round(L * wt["q_k_kNm"], 2)
    line_wall_segments.append({
        "id": w["id"], "story": w["story"], "thickness_mm": 100, "wall_type": wtype,
        "support": w["support"], "target_element": w.get("beam_id") or w.get("slab_id"),
        "start": s, "end": e, "length_m": L,
        "q_k_kNm": wt["q_k_kNm"], "q_d_kNm": wt["q_d_kNm"], "total_Fk_kN": F_k, "desc": w["desc"]
    })
    logs.append({
        "type": "WALL_100_SEGMENT", "id": w["id"], "story": w["story"],
        "length_m": L, "q_k_kNm": wt["q_k_kNm"], "total_Fk_kN": F_k, "support": w["support"]
    })
    if w["story"] == "T2" and w["support"] == "slab":
        sid = w["slab_id"]
        slab_wall_force_check[sid] = round(slab_wall_force_check.get(sid, 0.0) + F_k, 2)

slab_areas_T2 = {"S-32-BA": 24.23, "S-21-BA": 18.28, "S-21-CB": 8.51}
equiv_slab_wall_check = {
    sid: {"total_Fk_kN": fk, "slab_area_m2": slab_areas_T2[sid], "q_eq_kNm2": round(fk / slab_areas_T2[sid], 2)}
    for sid, fk in slab_wall_force_check.items()
}

live_loads = {
    "LL_PHONG_O": {"q_k_kNm2": 1.50, "gamma_f": 1.3, "q_d_kNm2": 1.95, "citation": "TCVN 2737:2023 — Bang 4 — Muc A (nha o)"},
    "LL_HANH_LANG_THANG": {"q_k_kNm2": 3.00, "gamma_f": 1.3, "q_d_kNm2": 3.90, "citation": "TCVN 2737:2023 — Bang 4 — Hanh lang, cau thang"},
    "LL_KHO_NHE": {"q_k_kNm2": 3.00, "gamma_f": 1.3, "q_d_kNm2": 3.90, "citation": "TCVN 2737:2023 — Bang 4 — Kho gia dinh"},
    "LL_BON_NUOC": {"q_k_kNm2": 5.00, "gamma_f": 1.2, "q_d_kNm2": 6.00, "citation": "Gia dinh bon nuoc 2.0-2.5 m3 tren san 4.7 m2"},
    "LL_SAN_THUONG": {"q_k_kNm2": 2.00, "gamma_f": 1.3, "q_d_kNm2": 2.60, "citation": "TCVN 2737:2023 — Bang 4 — San thuong"},
    "LL_MAI_KHONG_SD": {"q_k_kNm2": 0.75, "gamma_f": 1.3, "q_d_kNm2": 0.98, "citation": "TCVN 2737:2023 — Bang 4 — Mai khong su dung (bao tri)"}
}

loads = {
    "version": "v3",
    "Standard_Method": "TCVN 2737:2023",
    "load_patterns": [
        {"name": "DL", "type": "Dead", "self_weight_mult": 1.0},
        {"name": "SDL", "type": "SuperDead", "self_weight_mult": 0.0},
        {"name": "WALL", "type": "SuperDead", "self_weight_mult": 0.0},
        {"name": "LL", "type": "Live", "self_weight_mult": 0.0},
        {"name": "WX", "type": "Wind", "self_weight_mult": 0.0},
        {"name": "WY", "type": "Wind", "self_weight_mult": 0.0},
        {"name": "EQX", "type": "Seismic", "self_weight_mult": 0.0},
        {"name": "EQY", "type": "Seismic", "self_weight_mult": 0.0}
    ],
    "sdl_types": {
        "SDL_PHONG_O": sdl_room,
        "SDL_WC_SAN_AM": sdl_wc,
        "SDL_SAN_THUONG": sdl_terrace,
        "SDL_MAI_BTCT": sdl_roof_rc
    },
    "wall_types": wall_types,
    "line_wall_segments": line_wall_segments,
    "equiv_slab_wall_check_T2": equiv_slab_wall_check,
    "live_loads": live_loads,
    "lateral_params": {
        "wind": {"standard": "TCVN 2737:2023", "location": "TP. Nha Trang, Khanh Hoa", "wind_zone": "Vung III (W0 = 1.25 kN/m2), dia hinh B", "W0_kNm2": 1.25},
        "seismic": {"standard": "TCVN 9386:2025", "a_gR_g": 0.06, "soil_class": "Tam gia dinh nen C"}
    },
    "combinations": [
        {"name": "ULS1", "expr": "1.1*DL + 1.2*SDL + 1.1*WALL + 1.3*LL"},
        {"name": "ULS2_WX+", "expr": "1.1*DL + 1.2*SDL + 1.1*WALL + 0.9*1.3*LL + 2.1*WX"},
        {"name": "ULS3_WX-", "expr": "1.1*DL + 1.2*SDL + 1.1*WALL + 0.9*1.3*LL - 2.1*WX"},
        {"name": "ULS4_WY+", "expr": "1.1*DL + 1.2*SDL + 1.1*WALL + 0.9*1.3*LL + 2.1*WY"},
        {"name": "ULS5_WY-", "expr": "1.1*DL + 1.2*SDL + 1.1*WALL + 0.9*1.3*LL - 2.1*WY"},
        {"name": "SLS1", "expr": "1.0*DL + 1.0*SDL + 1.0*WALL + 1.0*LL"}
    ],
    "Calculation_Logs": logs,
    "data_missing": ARCH["data_missing"]
}

with open(OUTPUT_PATH, "w", encoding="utf-8") as f:
    json.dump(loads, f, ensure_ascii=False, indent=2)

print("SAVED v3:", OUTPUT_PATH)
print("SDL_MAI_BTCT:", sdl_roof_rc["q_k_kNm2"], "kN/m2 (qd =", sdl_roof_rc["q_d_kNm2"], ")")
for k, v in wall_types.items():
    print(f"  {k}: qk={v['q_k_kNm']} | qd={v['q_d_kNm']}")
print("Total segments across T1, T2, T3, MAI:", len(line_wall_segments))
