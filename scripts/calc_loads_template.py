import sys
import json
import math
import argparse

if sys.stdout.encoding != 'utf-8':
    sys.stdout.reconfigure(encoding='utf-8')

"""
Reusable Deterministic Load Calculator Engine for Skill `binh-pa-kc-etabs` (Agent 03).
Reads `arch_data.json` and computes `loads.json` with full `Calculation_Logs`
according to TCVN 2737:2023.
"""


def calc_sdl(logs, name, layers, note=""):
    total_char, total_design = 0.0, 0.0
    details = []
    for desc, t, w, gf, is_area in layers:
        q_k = w if is_area else round(t * w, 3)
        q_d = round(q_k * gf, 3)
        total_char += q_k
        total_design += q_d
        details.append({
            "layer": desc, "t_m": t, "gamma_kNm3": None if is_area else w,
            "q_k_kNm2": q_k, "gamma_f": gf, "q_d_kNm2": q_d
        })
    res = {
        "name": name, "q_k_kNm2": round(total_char, 2),
        "q_d_kNm2": round(total_design, 2), "layers": details, "note": note
    }
    logs.append({
        "type": "SDL", "target": name, "formula": "sum(t_i * gamma_i)",
        "result_k": res["q_k_kNm2"], "result_d": res["q_d_kNm2"], "details": details
    })
    return res


def calc_wall_unit(logs, name, t_wall_m, h_clear_m, unit_weight_kNm3=14.0, plaster_both_kNm2=0.54, opening_factor=0.90, gamma_f=1.1):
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


def compute_wall_segment(logs, seg_id, story, start, end, wall_type_obj, support="beam", target_element="", desc=""):
    L = round(math.hypot(end[0] - start[0], end[1] - start[1]), 2)
    F_k = round(L * wall_type_obj["q_k_kNm"], 2)
    seg = {
        "id": seg_id,
        "story": story,
        "thickness_mm": wall_type_obj["t_mm"],
        "wall_type": wall_type_obj["name"],
        "support": support,
        "target_element": target_element,
        "start": start,
        "end": end,
        "length_m": L,
        "q_k_kNm": wall_type_obj["q_k_kNm"],
        "q_d_kNm": wall_type_obj["q_d_kNm"],
        "total_Fk_kN": F_k,
        "desc": desc,
    }
    logs.append({
        "type": "WALL_SEGMENT", "id": seg_id, "story": story,
        "length_m": L, "q_k_kNm": seg["q_k_kNm"], "total_Fk_kN": F_k, "support": support
    })
    return seg


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Deterministic TCVN 2737:2023 load calculator helper.")
    parser.add_argument("--arch", required=True, help="Absolute path to arch_data.json")
    parser.add_argument("--out", required=True, help="Absolute path to output loads.json")
    args = parser.parse_args()

    with open(args.arch, "r", encoding="utf-8") as f:
        arch = json.load(f)

    logs = []
    # Default residential SDL presets (customize per project script when needed)
    sdl_types = {
        "SDL_PHONG_O": calc_sdl(logs, "SDL_PHONG_O", [
            ("Gach lat + keo dan (20mm)", 0.020, 20.0, 1.1, False),
            ("Vua can nen (30mm)", 0.030, 18.0, 1.3, False),
            ("Vua trat tran (15mm)", 0.015, 18.0, 1.3, False),
            ("Tran thach cao + MEP", 0.000, 0.30, 1.1, True),
        ]),
        "SDL_WC_SAN_AM": calc_sdl(logs, "SDL_WC_SAN_AM", [
            ("Gach chong truot + chong tham", 0.020, 20.0, 1.1, False),
            ("Vua tao doc & ton nen san am (100mm)", 0.100, 18.0, 1.3, False),
            ("Vua trat tran (15mm)", 0.015, 18.0, 1.3, False),
            ("Tran chong am + ong MEP", 0.000, 0.30, 1.1, True),
        ]),
        "SDL_SAN_THUONG": calc_sdl(logs, "SDL_SAN_THUONG", [
            ("Gach ngoai troi (20mm)", 0.020, 20.0, 1.1, False),
            ("Vua tao doc + chong tham (50mm)", 0.050, 18.0, 1.3, False),
            ("Vua trat tran (15mm)", 0.015, 18.0, 1.3, False),
        ]),
        "SDL_MAI_BTCT": calc_sdl(logs, "SDL_MAI_BTCT", [
            ("Vua tao doc + bao ve chong tham (45mm)", 0.045, 18.0, 1.3, False),
            ("Mang chong tham + cach nhiet", 0.000, 0.15, 1.2, True),
            ("Vua trat tran (15mm)", 0.015, 18.0, 1.3, False),
            ("He den & MEP duoi mai", 0.000, 0.16, 1.1, True),
        ]),
    }

    story_h = {s["name"]: s["height_to_above_m"] for s in arch.get("stories", [])}
    wall_types = {}
    segments = []
    for w in arch.get("walls_100mm", []):
        st = w["story"]
        H_st = story_h.get(st, 3.30)
        if w.get("parapet"):
            key, h_clr, psi = "WALL_100_PARAPET", 1.10, 1.00
        elif w.get("support") == "slab":
            key, h_clr, psi = f"WALL_{st}_100_SLAB", round(max(H_st - 0.12, 1.0), 2), 0.90
        else:
            key, h_clr, psi = f"WALL_{st}_100_BEAM", round(max(H_st - 0.35, 1.0), 2), 0.90
        if key not in wall_types:
            wall_types[key] = calc_wall_unit(logs, key, 0.10, h_clr, 14.0, 0.54, psi, 1.1)
        segments.append(compute_wall_segment(
            logs, w["id"], st, w["start"], w["end"], wall_types[key],
            w.get("support", "beam"), w.get("beam_id") or w.get("slab_id", ""), w.get("desc", "")
        ))

    out_obj = {
        "Standard_Method": "TCVN 2737:2023",
        "load_patterns": [
            {"name": "DL", "type": "Dead", "self_weight_mult": 1.0},
            {"name": "SDL", "type": "SuperDead", "self_weight_mult": 0.0},
            {"name": "WALL", "type": "SuperDead", "self_weight_mult": 0.0},
            {"name": "LL", "type": "Live", "self_weight_mult": 0.0},
        ],
        "sdl_types": sdl_types,
        "wall_types": wall_types,
        "line_wall_segments": segments,
        "Calculation_Logs": logs,
        "data_missing": arch.get("data_missing", []),
    }
    with open(args.out, "w", encoding="utf-8") as f:
        json.dump(out_obj, f, ensure_ascii=False, indent=2)
    print(f"OK: wrote {args.out} with {len(logs)} Calculation_Logs.")
