import sys
import json
import os
from PIL import Image, ImageDraw, ImageFont

if sys.stdout.encoding != 'utf-8':
    sys.stdout.reconfigure(encoding='utf-8')

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
TESTING_DIR = os.path.dirname(BASE_DIR)

with open(os.path.join(BASE_DIR, "arch_data.json"), "r", encoding="utf-8") as f:
    ARCH = json.load(f)
with open(os.path.join(BASE_DIR, "structural_scheme.json"), "r", encoding="utf-8") as f:
    SCHEME = json.load(f)
with open(os.path.join(BASE_DIR, "loads.json"), "r", encoding="utf-8") as f:
    LOADS = json.load(f)

W, H = 2480, 1754

C_BG = (255, 255, 255)
C_INK = (20, 30, 48)
C_MUTED = (95, 108, 125)
C_GRID = (195, 70, 55)
C_DIM = (55, 75, 105)
C_COL = (18, 42, 78)
C_COL_TUM = (35, 115, 95)
C_BEAM_MAIN = (26, 84, 148)
C_BEAM_SEC = (70, 130, 180)
C_BEAM_TIE = (130, 110, 60)
C_SLAB_BG = (242, 246, 251)
C_SLAB_ROOF2 = (230, 242, 236)
C_OPEN_BG = (250, 238, 236)
C_OPEN_LN = (185, 75, 65)
C_BORDER = (35, 50, 72)
C_HDR_BG = (232, 239, 248)
C_WARN_BG = (255, 244, 224)
C_WARN_BD = (205, 130, 30)

C_W200 = (185, 38, 32)
C_W100_BM = (210, 105, 15)
C_W100_SL = (145, 35, 165)
C_W_PARA = (40, 125, 95)

def load_font(size, bold=False):
    candidates = [
        r"C:\Windows\Fonts\arialbd.ttf" if bold else r"C:\Windows\Fonts\arial.ttf",
        r"C:\Windows\Fonts\segoeuib.ttf" if bold else r"C:\Windows\Fonts\segoeui.ttf",
    ]
    for p in candidates:
        if os.path.exists(p):
            return ImageFont.truetype(p, size)
    return ImageFont.load_default()

F_TITLE = load_font(32, True)
F_SUB = load_font(20, True)
F_H2 = load_font(19, True)
F_BODY = load_font(16, False)
F_BODY_B = load_font(16, True)
F_SM = load_font(14, False)
F_SM_B = load_font(14, True)
F_XS = load_font(12, False)
F_XS_B = load_font(12, True)

def draw_frame_and_header(draw, sheet_code, sheet_title, page_num, total_pages=5):
    draw.rectangle([30, 30, W - 30, H - 30], outline=C_BORDER, width=4)
    draw.rectangle([40, 40, W - 40, H - 40], outline=C_BORDER, width=1)
    draw.rectangle([40, 40, W - 40, 130], fill=C_HDR_BG, outline=C_BORDER, width=2)
    draw.text((64, 53), f"NHA TRANG VILLA  |  {sheet_title}", font=F_TITLE, fill=C_INK)
    draw.text((64, 96), "Bản v3 (đọc đủ 9/9 trang KT): Tầng 1 (+0.40) • Tầng 2 (+4.00) • Tầng 3 (+7.30) • Tầng Mái (+10.00 / đỉnh +11.18)  |  TCVN 2737:2023 • 5574:2018", font=F_SM, fill=C_MUTED)
    draw.rectangle([W - 360, 40, W - 40, 130], fill=(22, 50, 92), outline=C_BORDER, width=2)
    draw.text((W - 340, 55), sheet_code, font=F_SUB, fill=(255, 255, 255))
    draw.text((W - 340, 91), f"PHƯƠNG ÁN v3  •  TRANG {page_num}/{total_pages}", font=F_SM, fill=(215, 228, 248))
    draw.line([40, H - 78, W - 40, H - 78], fill=C_BORDER, width=1)
    draw.text((60, H - 65), "Tài liệu do hệ thống Multi-Agent AI lập tự động. Kết quả mang tính tham khảo, cần kỹ sư có chứng chỉ hành nghề kiểm tra trước khi thiết kế/thi công.", font=F_XS, fill=C_MUTED)
    draw.text((W - 335, H - 65), "v3 — ĐẦY ĐỦ T1, T2, T3 & TẦNG MÁI", font=F_SM_B, fill=C_GRID)

def dashed_line(draw, p1, p2, color, width=1, dash=10, gap=7):
    x1, y1 = p1
    x2, y2 = p2
    dx, dy = x2 - x1, y2 - y1
    dist = (dx*dx + dy*dy) ** 0.5
    if dist == 0:
        return
    ux, uy = dx / dist, dy / dist
    pos = 0
    while pos < dist:
        end = min(pos + dash, dist)
        draw.line([(x1 + ux*pos, y1 + uy*pos), (x1 + ux*end, y1 + uy*end)], fill=color, width=width)
        pos += dash + gap

def draw_arrow(draw, p1, p2, color, width=2):
    draw.line([p1, p2], fill=color, width=width)
    dx, dy = p2[0] - p1[0], p2[1] - p1[1]
    L = (dx*dx + dy*dy) ** 0.5
    if L == 0:
        return
    ux, uy = dx / L, dy / L
    px, py = -uy, ux
    a1 = (p2[0] - ux*12 + px*6, p2[1] - uy*12 + py*6)
    a2 = (p2[0] - ux*12 - px*6, p2[1] - uy*12 - py*6)
    draw.polygon([p2, a1, a2], fill=color)

def draw_pill_label(draw, cx, cy, text, fg, bg=(255, 255, 255), border=None, font=F_XS_B):
    tw = draw.textlength(text, font=font)
    pad_x, pad_y = 4, 2
    box = [cx - tw/2 - pad_x, cy - 7 - pad_y, cx + tw/2 + pad_x, cy + 7 + pad_y]
    draw.rectangle(box, fill=bg, outline=border or fg, width=1)
    draw.text((cx - tw/2, cy - 7), text, font=font, fill=fg)

def draw_plan_axes(draw, ox, oy, scale, grids_x, grids_y, max_x=13.0, max_y=6.23, title=""):
    def to_px(x, y):
        return (int(ox + x * scale), int(oy - y * scale))

    if title:
        draw.text((ox - 35, oy - int(max_y * scale) - 102), title, font=F_SUB, fill=C_INK)

    for gx in grids_x:
        x = gx["coord"]
        p_bot = to_px(x, -0.78)
        p_top = to_px(x, max_y + 0.55)
        dashed_line(draw, p_bot, p_top, C_GRID, width=1)
        bx, by = p_bot[0], p_bot[1] + 19
        draw.ellipse([bx - 18, by - 18, bx + 18, by + 18], fill=C_BG, outline=C_GRID, width=2)
        tw = draw.textlength(gx["id"], font=F_SM_B)
        draw.text((bx - tw/2, by - 9), gx["id"], font=F_SM_B, fill=C_GRID)

    for gy in grids_y:
        y = gy["coord"]
        p_l = to_px(-0.78, y)
        p_r = to_px(max_x + 0.55, y)
        dashed_line(draw, p_l, p_r, C_GRID, width=1)
        bx, by = p_l[0] - 19, p_l[1]
        draw.ellipse([bx - 18, by - 18, bx + 18, by + 18], fill=C_BG, outline=C_GRID, width=2)
        tw = draw.textlength(gy["id"], font=F_SM_B)
        draw.text((bx - tw/2, by - 9), gy["id"], font=F_SM_B, fill=C_GRID)

    dim_y = oy - int(max_y * scale) - 44
    xs = [g["coord"] for g in grids_x]
    for i in range(len(xs) - 1):
        xa, xb = to_px(xs[i], 0)[0], to_px(xs[i+1], 0)[0]
        draw.line([(xa, dim_y), (xb, dim_y)], fill=C_DIM, width=2)
        draw.line([(xa, dim_y - 7), (xa, dim_y + 7)], fill=C_DIM, width=2)
        draw.line([(xb, dim_y - 7), (xb, dim_y + 7)], fill=C_DIM, width=2)
        lbl = f"{int(round((xs[i+1]-xs[i])*1000))}"
        tw = draw.textlength(lbl, font=F_XS)
        draw.text(((xa + xb)/2 - tw/2, dim_y - 17), lbl, font=F_XS, fill=C_DIM)

    xa, xb = to_px(0, 0)[0], to_px(max_x, 0)[0]
    dim_y2 = dim_y - 22
    draw.line([(xa, dim_y2), (xb, dim_y2)], fill=C_INK, width=2)
    lbl = "13000 mm"
    tw = draw.textlength(lbl, font=F_XS)
    draw.text(((xa + xb)/2 - tw/2, dim_y2 - 16), lbl, font=F_XS, fill=C_INK)

    dim_x = ox + int(max_x * scale) + 78
    ys = [g["coord"] for g in grids_y]
    for i in range(len(ys) - 1):
        ya, yb = to_px(0, ys[i])[1], to_px(0, ys[i+1])[1]
        draw.line([(dim_x, ya), (dim_x, yb)], fill=C_DIM, width=2)
        draw.line([(dim_x - 7, ya), (dim_x + 7, ya)], fill=C_DIM, width=2)
        draw.line([(dim_x - 7, yb), (dim_x + 7, yb)], fill=C_DIM, width=2)
        lbl = f"{int(round((ys[i+1]-ys[i])*1000))}"
        draw.text((dim_x + 10, (ya + yb)/2 - 8), lbl, font=F_XS, fill=C_DIM)

    return to_px

STORY_ORDER = {"BASE": 0, "T1": 1, "T2": 2, "T3": 3, "MAI": 4}

def draw_structural_plan(draw, ox, oy, scale, story, title):
    to_px = draw_plan_axes(draw, ox, oy, scale, ARCH["grids_x"], ARCH["grids_y"], title=title)

    if story == "T1":
        p1, p2 = to_px(0.0, 6.23), to_px(13.0, 0.0)
        draw.rectangle([p1, p2], fill=(247, 249, 250), outline=None)
        draw_pill_label(draw, (p1[0]+p2[0])/2, (p1[1]+p2[1])/2 - 35, "NỀN TRỆT ĐẦM CHẶT + BÊ TÔNG LÓT (SL +0.400)", C_MUTED, (255, 255, 255))

    # Slabs
    for sl in SCHEME["slabs"]:
        if story in sl["stories"]:
            x1, y1, x2, y2 = sl["bounds"]
            p1, p2 = to_px(x1, y2), to_px(x2, y1)
            bg = C_SLAB_ROOF2 if sl["id"] == "S-MAI-N" else C_SLAB_BG
            draw.rectangle([p1, p2], fill=bg, outline=(180, 198, 215), width=1)
            if (x2 - x1) >= 2.5:
                cx, cy = (p1[0] + p2[0]) // 2, (p1[1] + p2[1]) // 2
                if sl["id"] == "S-MAI-S":
                    lbl = "S120 (MÁI PHẲNG SL+10.000)"
                elif sl["id"] == "S-MAI-N":
                    lbl = "S100 (MÁI DỐC i = 2%)"
                else:
                    lbl = sl["section"]
                tw = draw.textlength(lbl, font=F_BODY_B)
                draw.text((cx - tw/2, cy - 10), lbl, font=F_BODY_B, fill=(55, 85, 120))

    # On MAI: show slope arrows i=2% and 3030mm dimension from C!
    if story == "MAI":
        for ax in (5.3, 10.3):
            pa = to_px(ax, 3.35)
            pb = to_px(ax, 4.75)
            draw_arrow(draw, pa, pb, (35, 115, 85), width=2)
            draw.text((pa[0] + 6, (pa[1]+pb[1])//2 - 8), "i=2%", font=F_XS_B, fill=(35, 115, 85))
        # Outer U-shaped wing wall trace on MAI + anchor points C3, C12 at (+7.35)
        p_4a, p_1a = to_px(0, 6.23), to_px(13, 6.23)
        dashed_line(draw, p_4a, p_1a, C_BEAM_TIE, width=3)
        for px, py, cid in [(p_4a[0], p_4a[1], "C3(+7.35)"), (p_1a[0], p_1a[1], "C12(+7.35)")]:
            draw.rectangle([px - 7, py - 7, px + 7, py + 7], fill=C_BG, outline=C_BEAM_TIE, width=2)
            draw.text((px + 10, py - 18), cid, font=F_XS, fill=C_BEAM_TIE)
        draw_pill_label(draw, (p_4a[0]+p_1a[0])/2, p_4a[1] + 16, "ĐỈNH TƯỜNG MẶT ĐỨNG TRỤC A (+7.55)", C_BEAM_TIE)

    # Dashed trace of off-grid 100mm walls sitting on S120 slab (T2)
    if story == "T2":
        for w in ARCH["walls_100mm"]:
            if w["story"] == "T2" and w["support"] == "slab":
                p1 = to_px(w["start"][0], w["start"][1])
                p2 = to_px(w["end"][0], w["end"][1])
                dashed_line(draw, p1, p2, C_W100_SL, width=3, dash=7, gap=5)

    # Openings
    for op in ARCH["openings"]:
        if op["story"] == story:
            x1, y1, x2, y2 = op["bounds"]
            p1, p2 = to_px(x1, y2), to_px(x2, y1)
            draw.rectangle([p1, p2], fill=C_OPEN_BG, outline=C_OPEN_LN, width=2)
            draw.line([p1, p2], fill=C_OPEN_LN, width=2)
            draw.line([(p1[0], p2[1]), (p2[0], p1[1])], fill=C_OPEN_LN, width=2)
            if (x2 - x1) > 1.5:
                draw_pill_label(draw, (p1[0]+p2[0])/2, (p1[1]+p2[1])/2, "Ô THANG (MỞ)", C_OPEN_LN, C_OPEN_BG)
            else:
                draw.text((p2[0] + 4, p1[1] - 6), "HỘP KT", font=F_XS_B, fill=C_OPEN_LN)

    # Beams
    for bm in SCHEME["floor_beams"]:
        if story in bm["stories"]:
            s, e = bm["start"], bm["end"]
            p1, p2 = to_px(s[0], s[1]), to_px(e[0], e[1])
            if bm["section"].startswith("B200x250"):
                col, w = C_BEAM_TIE, 5
            elif bm["section"].startswith(("B200", "DK200")):
                col, w = C_BEAM_SEC, 5
            else:
                col, w = C_BEAM_MAIN, 8
            draw.line([p1, p2], fill=col, width=w)
            mx, my = (p1[0] + p2[0]) / 2, (p1[1] + p2[1]) / 2
            lbl = f"{bm['id']} ({bm['section']})" if story == "MAI" else bm["section"]
            if abs(p1[1] - p2[1]) < 4:
                off_y = 14 if s[1] < 0.1 else -14
                draw_pill_label(draw, mx, my + off_y, lbl, col, C_BG, border=(210, 222, 235), font=F_XS)
            else:
                off_x = -34 if s[0] < 0.1 else 34
                draw_pill_label(draw, mx + off_x, my, bm["section"], col, C_BG, border=(210, 222, 235), font=F_XS)

    # Columns active at this story
    st_idx = STORY_ORDER[story]
    for c in SCHEME["columns"]:
        b_idx = STORY_ORDER[c["base_story"]]
        t_idx = STORY_ORDER[c["top_story"]]
        # column reaches or passes through this story
        if b_idx < st_idx <= t_idx or (story == "T1" and b_idx == 0) or (story == "T3" and b_idx == 3):
            px, py = to_px(c["x"], c["y"])
            is_tum_col = c["id"].startswith("CT")
            col_fill = C_COL_TUM if is_tum_col else C_COL
            hw = 7 if is_tum_col else (9 if "350" in c["section"] else 8)
            hh = 9 if is_tum_col else (12 if "350" in c["section"] else 10)
            draw.rectangle([px - hw, py - hh, px + hw, py + hh], fill=col_fill, outline=(0, 0, 0), width=1)
            draw.text((px + hw + 3, py - hh - 9), c["id"], font=F_XS_B, fill=col_fill)

def draw_section_diagram(draw, x0, y0, w_box, h_box):
    """Draws schematic Section C-C (A <- B <- C) showing exact Roof SL+10.000, i=2% slope, and +11.180 peak!"""
    draw.rectangle([x0, y0, x0 + w_box, y0 + h_box], fill=(250, 252, 255), outline=C_BORDER, width=2)
    draw.text((x0 + 18, y0 + 14), "SƠ ĐỒ MẶT CẮT C-C (ĐỐI CHIẾU CAO ĐỘ TẦNG MÁI KT)", font=F_H2, fill=C_INK)

    # Coordinate mapping for C (left, y=0) -> B (y=1.98) -> M (y=3.03) -> N (y=5.05) -> A (y=6.23)
    sx = 82.0
    sy = 42.0
    ox = x0 + 140
    oy = y0 + h_box - 75  # FL +0.000

    def sp(y_m, z_m):
        return (int(ox + y_m * sx), int(oy - z_m * sy))

    # Axes C, B, A
    for lbl, ym in [("C (0.0)", 0.0), ("B (1.98)", 1.98), ("y=3.03", 3.03), ("y=5.05", 5.05), ("A (6.23)", 6.23)]:
        p_b, p_t = sp(ym, -1.0), sp(ym, 11.6)
        dashed_line(draw, p_b, p_t, C_GRID if lbl[0] in "CBA" else C_MUTED, width=1)
        draw.text((p_b[0] - 22, p_b[1] + 8), lbl, font=F_XS_B, fill=C_GRID if lbl[0] in "CBA" else C_MUTED)

    # Elevation horizontal lines
    for el, txt in [(-0.80, "BASE -0.80"), (0.40, "T1 +0.40"), (4.00, "T2 +4.00"), (7.30, "T3 +7.30"), (10.00, "MÁI +10.00"), (11.18, "ĐỈNH +11.18")]:
        pl, pr = sp(-0.3, el), sp(6.6, el)
        dashed_line(draw, pl, pr, (180, 195, 212), width=1, dash=6, gap=6)
        draw.text((x0 + 16, pl[1] - 8), txt, font=F_XS_B, fill=C_DIM)

    # Columns & floors
    for ym in (0.0, 1.98, 6.23):
        top_z = 10.00 if ym <= 2.0 else 7.30
        draw.line([sp(ym, -0.80), sp(ym, top_z)], fill=C_COL, width=7)
    for ym in (3.03, 5.05):
        top_z = 10.00 if ym == 3.03 else 9.00
        draw.line([sp(ym, 7.30), sp(ym, top_z)], fill=C_COL_TUM, width=5)

    # Floor slabs T1, T2, T3
    draw.line([sp(0, 0.40), sp(6.23, 0.40)], fill=C_BEAM_MAIN, width=6)
    draw.line([sp(0, 4.00), sp(6.23, 4.00)], fill=C_BEAM_MAIN, width=8)
    draw.line([sp(0, 7.30), sp(6.23, 7.30)], fill=C_BEAM_MAIN, width=8)

    # ROOF: Flat slab +10.00 (0 -> 3.03) + clerestory window drop + North roof (3.03 -> 5.05, +9.35 -> +9.00)
    draw.line([sp(0, 10.00), sp(3.03, 10.00)], fill=(20, 110, 80), width=9)
    draw.line([sp(3.03, 9.35), sp(5.05, 9.00)], fill=(40, 145, 105), width=7)
    # South parapet up to +11.18 & sloped facade wing wall dashed line (+11.18 at C -> +7.35 at A)
    draw.line([sp(0, 10.00), sp(0, 11.18)], fill=C_W200, width=7)
    dashed_line(draw, sp(0, 11.18), sp(6.23, 7.35), C_BEAM_TIE, width=3, dash=9, gap=6)

    draw_pill_label(draw, sp(1.5, 10.35)[0], sp(1.5, 10.35)[1], "MÁI PHẲNG S120 (+10.00)", (20, 110, 80))
    draw_pill_label(draw, sp(4.15, 9.55)[0], sp(4.15, 9.55)[1], "MÁI DỐC S100 (i=2%)", (40, 145, 105))
    draw_pill_label(draw, sp(3.4, 8.3)[0], sp(3.4, 8.3)[1], "KHO T3", C_INK, (235, 232, 252))
    draw_pill_label(draw, sp(1.0, 8.3)[0], sp(1.0, 8.3)[1], "BỒN NƯỚC", C_INK, (255, 230, 210))

def draw_load_plan_v3(draw, ox, oy, scale, story, title):
    to_px = draw_plan_axes(draw, ox, oy, scale, ARCH["grids_x"], ARCH["grids_y"], title=title)

    if story == "T1":
        zones = [((0.00, 0.00, 13.00, 6.23), (245, 247, 249), "TẦNG 1 — TẢI TƯỜNG TRUYỀN TRỰC TIẾP LÊN HỆ ĐÀ KIỀNG (SL +0.400)", "Nền trệt truyền xuống đất", (6.20, 4.30))]
    elif story == "T2":
        zones = [
            ((0.00, 0.00, 4.20, 1.98), (225, 242, 228), "P. THỜ", "1.51 | 1.50", (2.10, 0.99)),
            ((0.00, 1.98, 3.00, 6.23), (225, 242, 228), "P.N KHÁCH", "1.51 | 1.50", (1.50, 4.20)),
            ((3.00, 3.25, 7.45, 6.23), (225, 242, 228), "P. NGỦ CON", "1.51 | 1.50", (4.85, 4.85)),
            ((3.00, 1.98, 8.70, 3.25), (248, 242, 215), "HÀNH LANG", "1.51 | 3.00", (5.50, 2.60)),
            ((6.75, 4.33, 9.40, 6.23), (210, 232, 248), "WC 02 (-100)", "2.77 | 1.50", (8.08, 5.35)),
            ((8.70, 3.15, 13.00, 6.23), (225, 242, 228), "P.N MASTER", "1.51 | 1.50", (11.20, 4.80)),
            ((8.70, 0.00, 11.55, 3.15), (225, 242, 228), "CLOSET", "1.51 | 1.50", (10.12, 1.45)),
            ((11.55, 0.00, 13.00, 3.15), (210, 232, 248), "WC M", "2.77|1.50", (12.28, 1.45)),
        ]
    elif story == "T3":
        zones = [
            ((0.00, 0.00, 4.20, 6.23), (250, 244, 212), "SÂN THƯỢNG (TRƯỚC)", "1.57 | 2.00", (2.10, 3.30)),
            ((4.20, 5.05, 13.00, 6.23), (250, 244, 212), "SÂN THƯỢNG (BẮC)", "1.57 | 2.00", (8.20, 5.64)),
            ((11.55, 0.00, 13.00, 5.05), (250, 244, 212), "SÂN SAU", "1.57|2.00", (12.28, 2.60)),
            ((4.20, 1.98, 11.55, 5.05), (230, 226, 248), "KHO (TRONG TUM)", "1.57 | 3.00", (7.85, 3.55)),
            ((8.70, 0.00, 11.55, 1.98), (255, 220, 200), "P. BỒN NƯỚC", "1.57 | 5.00", (10.12, 0.99)),
        ]
    else:  # MAI
        zones = [
            ((4.20, 0.00, 11.55, 3.03), (216, 238, 232), "SÀN MÁI PHẲNG (SL +10.000)", "1.39 | 0.75", (7.85, 1.50)),
            ((4.20, 3.03, 11.55, 5.05), (228, 244, 222), "SÀN MÁI DỐC THU NƯỚC (i = 2%)", "1.39 | 0.75", (7.85, 4.05)),
        ]

    for (x1, y1, x2, y2), bg, name, vals, (lx, ly) in zones:
        p1, p2 = to_px(x1, y2), to_px(x2, y1)
        draw.rectangle([p1, p2], fill=bg, outline=(160, 175, 190), width=1)
        cx, cy = to_px(lx, ly)
        tw1 = draw.textlength(name, font=F_XS_B)
        draw.text((cx - tw1/2, cy - 13), name, font=F_XS_B, fill=C_INK)
        lbl2 = vals if story == "T1" else f"SDL|LL = {vals}"
        tw2 = draw.textlength(lbl2, font=F_XS)
        draw.text((cx - tw2/2, cy + 3), lbl2, font=F_XS, fill=(55, 75, 100))

    if story == "MAI":
        for ax in (5.4, 10.3):
            draw_arrow(draw, to_px(ax, 3.35), to_px(ax, 4.75), (35, 115, 85), width=2)

    for op in ARCH["openings"]:
        if op["story"] == story:
            x1, y1, x2, y2 = op["bounds"]
            p1, p2 = to_px(x1, y2), to_px(x2, y1)
            draw.rectangle([p1, p2], fill=C_OPEN_BG, outline=C_OPEN_LN, width=2)
            draw.line([p1, p2], fill=C_OPEN_LN, width=2)
            draw.line([(p1[0], p2[1]), (p2[0], p1[1])], fill=C_OPEN_LN, width=2)

    for seg in LOADS["line_wall_segments"]:
        if seg["story"] != story:
            continue
        p1 = to_px(seg["start"][0], seg["start"][1])
        p2 = to_px(seg["end"][0], seg["end"][1])
        if seg["wall_type"] in ("WALL_100_PARAPET", "WALL_PARAPET_200_LOW", "WALL_MAI_KERB_200", "WALL_MAI_CLERESTORY"):
            col, w = C_W_PARA, 4
        elif seg["thickness_mm"] == 200:
            col, w = C_W200, 6
        elif seg["support"] == "beam":
            col, w = C_W100_BM, 5
        else:
            col, w = C_W100_SL, 5

        draw.line([p1, p2], fill=col, width=w)
        mx, my = (p1[0] + p2[0]) / 2, (p1[1] + p2[1]) / 2
        is_horiz = abs(p1[1] - p2[1]) < 4
        qk_txt = f"{seg['q_k_kNm']}"
        tag = f"{seg['id']}:{qk_txt}" if (seg["thickness_mm"] == 100 or story == "MAI") else f"{qk_txt} kN/m"

        if is_horiz:
            sy = seg["start"][1]
            off_y = 14 if sy < 0.1 else -13
            draw_pill_label(draw, mx, my + off_y, tag, col, (255, 255, 255), font=F_XS_B)
        else:
            sx = seg["start"][0]
            off_x = -30 if sx < 0.1 else (30 if sx > 12.9 else (-34 if seg["id"] in ("P3-TUM-E", "PM-W") else (34 if seg["id"] == "PM-E" else 0)))
            off_y = -14 if seg["id"] in ("W2-05", "W2-08b") else (14 if seg["id"] in ("W2-07", "W2-06b") else 0)
            draw_pill_label(draw, mx + off_x, my + off_y, tag, col, (255, 255, 255), font=F_XS_B)

def draw_table(draw, x, y, col_widths, row_h, headers, rows, header_bg=C_HDR_BG, font_row=F_SM):
    total_w = sum(col_widths)
    draw.rectangle([x, y, x + total_w, y + row_h], fill=header_bg, outline=C_BORDER, width=2)
    cx = x
    for cw, h in zip(col_widths, headers):
        draw.text((cx + 7, y + (row_h - 15)//2), h, font=F_SM_B, fill=C_INK)
        cx += cw
        if cx < x + total_w:
            draw.line([(cx, y), (cx, y + row_h)], fill=C_BORDER, width=1)
    cy = y + row_h
    for ri, r in enumerate(rows):
        bg = (249, 251, 255) if ri % 2 == 1 else C_BG
        draw.rectangle([x, cy, x + total_w, cy + row_h], fill=bg, outline=C_BORDER, width=1)
        cx = x
        for cw, val in zip(col_widths, r):
            draw.text((cx + 7, cy + (row_h - 15)//2), str(val), font=font_row, fill=C_INK)
            cx += cw
            if cx < x + total_w:
                draw.line([(cx, cy), (cx, cy + row_h)], fill=C_BORDER, width=1)
        cy += row_h
    return cy

rx = 1560

# ==========================================================
# PAGE 1/5: KC-01A — MB KẾT CẤU TẦNG 1 (ĐÀ KIỀNG) & TẦNG 2
# ==========================================================
p1 = Image.new("RGB", (W, H), C_BG)
d1 = ImageDraw.Draw(p1)
draw_frame_and_header(d1, "KC-01A / PA KC (T1 & T2)", "MẶT BẰNG PHƯƠNG ÁN KẾT CẤU TẦNG 1 (ĐÀ KIỀNG) & TẦNG 2", 1, 5)
draw_structural_plan(d1, 150, 775, 83, "T1", "MẶT BẰNG KẾT CẤU TẦNG 1 — HỆ ĐÀ KIỀNG (SL +0.400)")
draw_structural_plan(d1, 150, 1560, 83, "T2", "MẶT BẰNG KẾT CẤU TẦNG 2 (SL +4.000)")

d1.text((rx, 165), "1. VẬT LIỆU & TIẾT DIỆN TOÀN CÔNG TRÌNH (v3)", font=F_H2, fill=C_INK)
draw_table(d1, rx, 200, [155, 135, 560], 35, ["Vật liệu", "Cấp/Mác", "Thông số chính (TCVN 5574:2018)"], [
    ["Bê tông", "B25", "Rb = 14.5 MPa; Eb = 30,000 MPa; γ = 25 kN/m³"],
    ["Thép chủ", "CB400-V", "Rs = 350 MPa"],
    ["Thép đai", "CB240-T", "Rsw = 170 MPa"],
])
draw_table(d1, rx, 370, [135, 145, 570], 35, ["Mã hiệu", "Kích thước", "Vị trí áp dụng (T1 -> Tầng Mái)"], [
    ["C220x350", "220 × 350 mm", "Cột khung chính trục 3, 2 (Móng -> T3 / Mái)"],
    ["C220x300", "220 × 300 mm", "Cột biên trục 4', 1 (kẹp tường cánh lên +11.180)"],
    ["C200x250", "200 × 250 mm", "Cột khối tum CT1..CT10 cấy từ T3 (+7.30) lên Mái (+10.00)"],
    ["DK220x400", "220 × 400 mm", "Đà kiềng khung chính Tầng 1 (SL +0.400)"],
    ["DK200x350", "200 × 350 mm", "Đà kiềng phụ đỡ tường ngăn Tầng 1"],
    ["B220x500", "220 × 500 mm", "Dầm chính nhịp 5.70 m (trục 3–2, T2 & T3)"],
    ["B220x400", "220 × 400 mm", "Dầm chính nhịp 4.25–4.30 m (trục 2–1, B–A)"],
    ["B220x350", "220 × 350 mm", "Dầm ngắn nhịp 1.98–3.00 m (trục 4'–3, C–B)"],
    ["B200x350", "200 × 350 mm", "Dầm phụ bao tum T3 & Hệ dầm Tầng Mái (+10.000)"],
    ["B200x250", "200 × 250 mm", "Giằng xiên đỉnh tường cánh mặt đứng trục 4' & 1"],
    ["S120 / S100", "Dày 120/100", "S120 sàn chính & mái phẳng +10.00; S100 WC âm & mái dốc"],
], font_row=F_XS)

d1.text((rx, 835), "CHÚ GIẢI KÝ HIỆU KẾT CẤU:", font=F_SM_B, fill=C_INK)
d1.rectangle([rx, 870, rx + 24, 892], fill=C_COL, outline=(0, 0, 0))
d1.text((rx + 32, 873), "Cột khung chính", font=F_SM, fill=C_INK)
d1.rectangle([rx + 210, 870, rx + 234, 892], fill=C_COL_TUM, outline=(0, 0, 0))
d1.text((rx + 242, 873), "Cột khối tum (T3->Mái)", font=F_SM, fill=C_COL_TUM)
d1.line([(rx + 460, 881), (rx + 510, 881)], fill=C_BEAM_MAIN, width=8)
d1.text((rx + 520, 873), "Dầm chính", font=F_SM, fill=C_INK)
dashed_line(d1, (rx + 640, 881), (rx + 690, 881), C_W100_SL, width=3)
d1.text((rx + 700, 873), "Tường 100 trên sàn", font=F_SM, fill=C_W100_SL)

# ==========================================================
# PAGE 2/5: KC-01B — MB KẾT CẤU TẦNG 3 & TẦNG MÁI (+10.000)
# ==========================================================
p2 = Image.new("RGB", (W, H), C_BG)
d2 = ImageDraw.Draw(p2)
draw_frame_and_header(d2, "KC-01B / PA KC (T3 & MÁI)", "MẶT BẰNG PHƯƠNG ÁN KẾT CẤU TẦNG 3 (+7.300) & TẦNG MÁI (+10.000 / +11.180)", 2, 5)
draw_structural_plan(d2, 150, 775, 83, "T3", "MẶT BẰNG KẾT CẤU TẦNG 3 (SL +7.300)")
draw_structural_plan(d2, 150, 1560, 83, "MAI", "MẶT BẰNG KẾT CẤU TẦNG MÁI (SL +10.000 & MÁI DỐC i=2%, ĐỈNH CÁNH +11.180)")

draw_section_diagram(d2, rx, 165, 850, 620)

d2.text((rx, 825), "THUYẾT MINH KẾT CẤU TẦNG MÁI (BỔ SUNG TỪ TRANG 4–9 PDF KT)", font=F_H2, fill=C_INK)
roof_notes = [
    "1. Sàn Mái phẳng S120 (SL +10.000): phủ từ trục C (y=0.00) đến y = 3.03 m",
    "   (khớp kích thước 3030 mm trên Mặt đứng trục A-C), che Cầu thang & P. Bồn nước.",
    "   Khoét lỗ hộp kỹ thuật 650×550 mm sát cột C7 (trục 2-C) đúng MB Mái trang 4.",
    "2. Dầm giật cấp cửa lấy sáng BM-M (B200x350 tại y = 3.03 m): đỡ hệ khung cửa",
    "   kính lấy sáng mái (cao ~0.85 m) và liên kết chuyển tiếp xuống mái phía Bắc.",
    "3. Sàn Mái dốc phía Bắc S100 (y = 3.03 -> 5.05 m): thu nước về máng biên Bắc",
    "   BM-N với độ dốc thoát nước i = 2% (khớp 3 mũi tên i=2% trên trang 4 KT).",
    "4. Hệ cột tum CT1..CT10 (C200x250): cấy từ dầm Tầng 3 (+7.300) lên đỡ hệ dầm",
    "   Tầng Mái (+10.000) dọc theo biên khối tum x = 4.20 m và x = 11.55 m.",
    "5. Tường cánh kiến trúc mặt đứng trục 4' & 1: dốc từ +11.180 (trục C) xuống",
    "   +7.350 (trục A) -> kẹp bởi cột C1, C2, C10, C11 và giằng xiên đỉnh G-4p, G-1.",
]
ry = 862
for ln in roof_notes:
    d2.text((rx, ry), ln, font=F_BODY, fill=C_INK)
    ry += 31

# ==========================================================
# PAGE 3/5: KC-02A — MB TẢI TRỌNG TẦNG 1 & TẦNG 2
# ==========================================================
p3 = Image.new("RGB", (W, H), C_BG)
d3 = ImageDraw.Draw(p3)
draw_frame_and_header(d3, "KC-02A / TẢI TRỌNG (T1 & T2)", "MẶT BẰNG TẢI TRỌNG TẦNG 1 (+0.400) & TẦNG 2 (+4.000 — ĐỦ TƯỜNG 100 MM)", 3, 5)
draw_load_plan_v3(d3, 150, 775, 83, "T1", "MẶT BẰNG TẢI TƯỜNG TRÊN HỆ ĐÀ KIỀNG TẦNG 1 (qk, kN/m)")
draw_load_plan_v3(d3, 150, 1560, 83, "T2", "MẶT BẰNG TẢI TRỌNG TẦNG 2 — SÀN & 12 ĐOẠN TƯỜNG 100 MM (qk)")

wt = LOADS["wall_types"]
d3.text((rx, 165), "1. TỔNG HỢP ĐƠN VỊ TẢI TƯỜNG TOÀN NHÀ (T1 -> MÁI)", font=F_H2, fill=C_INK)
draw_table(d3, rx, 200, [265, 85, 110, 110, 280], 34, ["Loại tường", "h_rõ", "qk (kN/m)", "qd (kN/m)", "Tầng / Vị trí"], [
    ["Tường biên 200 Tầng 1", "3.20 m", wt["WALL_T1_EXT_200"]["q_k_kNm"], wt["WALL_T1_EXT_200"]["q_d_kNm"], "Đà kiềng biên T1 (ψ=0.80)"],
    ["Tường ngăn 100 Tầng 1", "3.20 m", wt["WALL_T1_100_BEAM"]["q_k_kNm"], wt["WALL_T1_100_BEAM"]["q_d_kNm"], "W1-01..W1-05 trên đà kiềng"],
    ["Tường biên 200 Tầng 2", "2.90 m", wt["WALL_T2_EXT_200"]["q_k_kNm"], wt["WALL_T2_EXT_200"]["q_d_kNm"], "Chu vi T2 trục 4', 1, A, C"],
    ["Tường 100 trên dầm T2", "2.95 m", wt["WALL_T2_100_BEAM"]["q_k_kNm"], wt["WALL_T2_100_BEAM"]["q_d_kNm"], "W2-01, 02, 03, 08a, 08b"],
    ["Tường 100 trên sàn T2", "3.18 m", wt["WALL_T2_100_SLAB"]["q_k_kNm"], wt["WALL_T2_100_SLAB"]["q_d_kNm"], "W2-04, 05, 06a/b, 07, 09, 10"],
    ["Tường bao tum 200 Tầng 3", "2.35 m", wt["WALL_T3_TUM_200"]["q_k_kNm"], wt["WALL_T3_TUM_200"]["q_d_kNm"], "Bao Kho & Bồn nước T3->Mái"],
    ["Tường ngăn 100 Tầng 3", "2.35 m", wt["WALL_T3_100_BEAM"]["q_k_kNm"], wt["WALL_T3_100_BEAM"]["q_d_kNm"], "W3-01, 02, 03 (T3->Mái +10.0)"],
    ["Tường cánh 200 (4', 1 T3)", "2.12 m", wt["WALL_T3_WING_200"]["q_k_kNm"], wt["WALL_T3_WING_200"]["q_d_kNm"], "Cánh dốc +7.35 -> +11.18"],
    ["Tường thu hồi Mái trục C", "1.18 m", wt["WALL_MAI_C_200"]["q_k_kNm"], wt["WALL_MAI_C_200"]["q_d_kNm"], "PM-C (+10.00 -> +11.18)"],
    ["Gờ chắn nước Mái (h=0.45)", "0.45 m", wt["WALL_MAI_KERB_200"]["q_k_kNm"], wt["WALL_MAI_KERB_200"]["q_d_kNm"], "PM-W, PM-E, PM-N trên Mái"],
    ["Cửa kính lấy sáng Mái", "0.85 m", wt["WALL_MAI_CLERESTORY"]["q_k_kNm"], wt["WALL_MAI_CLERESTORY"]["q_d_kNm"], "PM-M tại dầm BM-M (y=3.03m)"],
], font_row=F_XS)

d3.text((rx, 635), "2. QUY ĐỔI ĐỀU ĐỐI CHIẾU TƯỜNG 100 TRÊN SÀN T2", font=F_H2, fill=C_INK)
eq_rows = [[sid, f"{info['slab_area_m2']} m²", f"{info['total_Fk_kN']} kN", f"+{info['q_eq_kNm2']} kN/m²"] for sid, info in LOADS["equiv_slab_wall_check_T2"].items()]
draw_table(d3, rx, 670, [190, 190, 220, 250], 35, ["Ô sàn T2", "Diện tích ô", "Tổng lực tường 100", "Tương đương q_eq"], eq_rows)

w_leg = [
    (C_W100_BM, "Tường 100 đặt trên dầm / đà kiềng"),
    (C_W100_SL, "Tường 100 đặt trực tiếp trên sàn S120"),
    (C_W200, "Tường 200 biên / bao tum / tường thu hồi"),
    (C_W_PARA, "Lan can xây / gờ chắn nước mái / cửa lấy sáng"),
]
ly = 855
d3.text((rx, 820), "CHÚ GIẢI MÀU TẢI TƯỜNG:", font=F_SM_B, fill=C_INK)
for col, txt in w_leg:
    d3.line([(rx, ly + 9), (rx + 55, ly + 9)], fill=col, width=6)
    d3.text((rx + 70, ly), txt, font=F_SM_B, fill=col)
    ly += 34

# ==========================================================
# PAGE 4/5: KC-02B — MB TẢI TRỌNG TẦNG 3 & TẦNG MÁI (+10.000)
# ==========================================================
p4 = Image.new("RGB", (W, H), C_BG)
d4 = ImageDraw.Draw(p4)
draw_frame_and_header(d4, "KC-02B / TẢI TRỌNG (T3 & MÁI)", "MẶT BẰNG TẢI TRỌNG TẦNG 3 (+7.300) & TẦNG MÁI (+10.000 / +11.180)", 4, 5)
draw_load_plan_v3(d4, 150, 775, 83, "T3", "MẶT BẰNG TẢI TRỌNG TẦNG 3 (SL +7.300 — HIỆU CHỈNH CHIỀU CAO TƯỜNG LÊN MÁI 2.70m)")
draw_load_plan_v3(d4, 150, 1560, 83, "MAI", "MẶT BẰNG TẢI TRỌNG TẦNG MÁI (SL +10.000 — SÀN MÁI BTCT & GỜ TƯỜNG MÁI)")

d4.text((rx, 165), "1. BẢNG TẢI TRỌNG PHÂN BỐ SÀN & MÁI (TCVN 2737:2023)", font=F_H2, fill=C_INK)
draw_table(d4, rx, 200, [285, 130, 130, 305], 36, ["Vùng sàn / mái", "SDL qk", "LL qk", "Căn cứ TCVN 2737:2023"], [
    ["Phòng ở, ngủ, thờ, closet (T2)", "1.51 kN/m²", "1.50 kN/m²", "Bảng 4 — Mục A (nhà ở)"],
    ["Hành lang cầu thang (T2)", "1.51 kN/m²", "3.00 kN/m²", "Bảng 4 — Hành lang, thang"],
    ["WC 02 & WC Master âm (-100)", "2.77 kN/m²", "1.50 kN/m²", "Tôn nền 100 mm + chống thấm"],
    ["Sân thượng lộ thiên (T3)", "1.57 kN/m²", "2.00 kN/m²", "Bảng 4 — Sân thượng tiếp cận"],
    ["Kho trong khối tum (T3)", "1.57 kN/m²", "3.00 kN/m²", "Kho gia đình"],
    ["Phòng bồn nước (T3)", "1.57 kN/m²", "5.00 kN/m²", "Bồn nước 2.0–2.5 m³ / 4.7 m²"],
    ["Sàn Mái BTCT phẳng (+10.000)", "1.39 kN/m²", "0.75 kN/m²", "Bảng 4 — Mái không sử dụng"],
    ["Sàn Mái BTCT dốc i=2% (Bắc)", "1.39 kN/m²", "0.75 kN/m²", "Bảng 4 — Mái không sử dụng"],
])

d4.text((rx, 540), "2. CHI TIẾT TẢI TRỌNG TẦNG MÁI (+10.000) & HIỆU CHỈNH T3", font=F_H2, fill=C_INK)
mai_load_notes = [
    "• Cấu tạo tĩnh tải hoàn thiện Sàn Mái BTCT (SDL_MAI_BTCT = 1.39 kN/m²):",
    "  - Vữa tạo dốc i = 2% + lớp bảo vệ (TB 45 mm × 18):  0.81 kN/m² (γf=1.3)",
    "  - Màng chống thấm + lớp cách nhiệt mái:            0.15 kN/m² (γf=1.2)",
    "  - Vữa trát trần mặt dưới (15 mm × 18):             0.27 kN/m² (γf=1.3)",
    "  - Hệ đèn & ống MEP treo dưới trần mái:             0.16 kN/m² (γf=1.1)",
    "  => Tổng tiêu chuẩn qk = 1.39 kN/m²  |  Tính toán qd = 1.75 kN/m².",
    "• Hoạt tải sửa chữa/bảo trì Mái không sử dụng (TCVN 2737:2023 Bảng 4):",
    "  qk = 0.75 kN/m²  (γf = 1.3  =>  qd = 0.98 kN/m²).",
    "• Tải đường trên hệ dầm Tầng Mái (+10.000):",
    "  - PM-C (trục C): tường thu hồi xây từ +10.00 lên +11.18 (h=1.18m) = 3.94 kN/m.",
    "  - PM-M (y=3.03m): hệ khung nhôm kính lấy sáng mái (h=0.85m) = 0.68 kN/m.",
    "  - PM-W, PM-E, PM-N: gờ xây chắn nước thu mái (h=0.45m) = 1.50 kN/m.",
    "• Hiệu chỉnh chuẩn xác tải tường Tầng 3 nhờ xác định đúng cốt Mái +10.000:",
    "  Chiều cao tầng T3->Mái = 2.70 m (h_rõ dưới dầm = 2.35 m) -> tường 100 T3 giảm",
    "  từ 5.15 xuống 4.10 kN/m; tường 200 bao tum T3 giảm từ 8.27 xuống 7.06 kN/m.",
]
my4 = 578
for ln in mai_load_notes:
    d4.text((rx, my4), ln, font=F_SM, fill=C_INK)
    my4 += 29

# ==========================================================
# PAGE 5/5: KC-03 — BẢNG THỐNG KÊ TOÀN BỘ TƯỜNG 100 & QA v3
# ==========================================================
p5 = Image.new("RGB", (W, H), C_BG)
d5 = ImageDraw.Draw(p5)
draw_frame_and_header(d5, "KC-03 / TỔNG HỢP & QA (v3)", "THỐNG KÊ TOÀN BỘ 23 ĐOẠN TƯỜNG 100 MM (T1, T2, T3), TẢI MÁI & HỒ SƠ QA v3", 5, 5)

d5.text((65, 160), "1. BẢNG THỐNG KÊ ĐẦY ĐỦ 23 ĐOẠN TƯỜNG DÀY 100 MM (TẦNG 1, TẦNG 2, TẦNG 3)", font=F_H2, fill=C_INK)
w100_rows = []
tot_L, tot_F = 0.0, 0.0
for seg in LOADS["line_wall_segments"]:
    if seg["thickness_mm"] == 100 and seg["story"] != "MAI":
        tot_L += seg["length_m"]
        tot_F += seg["total_Fk_kN"]
        c_str = f"({seg['start'][0]:.2f},{seg['start'][1]:.2f})->({seg['end'][0]:.2f},{seg['end'][1]:.2f})"
        sup = f"Dầm ({seg['target_element']})" if seg["support"] == "beam" else f"Sàn ({seg['target_element']})"
        w100_rows.append([seg["id"], seg["story"], c_str, f"{seg['length_m']:.2f}", sup, f"{seg['q_k_kNm']:.2f}", f"{seg['total_Fk_kN']:.2f}", seg["desc"]])
w100_rows.append(["TỔNG", "T1..T3", "23 đoạn tường 100 mm", f"{tot_L:.2f}", "-", "-", f"{tot_F:.2f}", "Đầy đủ T1, T2, T3"])

draw_table(
    d5, 65, 195, [80, 58, 215, 68, 155, 85, 85, 495], 31,
    ["Mã", "Tầng", "Tọa độ (x1,y1)->(x2,y2)", "L (m)", "Đỡ bởi", "qk", "Fk (kN)", "Vị trí tường 100 mm"],
    w100_rows, font_row=F_XS
)

rx5 = 1345
d5.text((rx5, 160), "2. BẢNG 5 MỨC CAO ĐỘ MÔ HÌNH ETABS (CHUẨN 9/9 TRANG KT)", font=F_H2, fill=C_INK)
draw_table(
    d5, rx5, 195, [95, 95, 95, 115, 675], 36,
    ["Tầng", "FL (m)", "SL (m)", "Cao tầng", "Mô tả kết cấu trong ETABS"],
    [[s["name"], f"{s['fl_m']:+.2f}", f"{s['sl_m']:+.2f}", f"{s['height_to_above_m']:.2f} m", s["note"]] for s in ARCH["stories"]],
    font_row=F_XS
)

d5.text((rx5, 445), "3. TỔ HỢP TẢI TRỌNG & THÔNG SỐ GIÓ / ĐỘNG ĐẤT", font=F_H2, fill=C_INK)
draw_table(
    d5, rx5, 480, [175, 900], 34,
    ["Tổ hợp", "Biểu thức khai báo ETABS (TCVN 2737:2023)"],
    [[c["name"], c["expr"]] for c in LOADS["combinations"]],
    font_row=F_SM
)

d5.text((rx5, 760), "4. KẾT QUẢ QA/VERIFY — VÒNG 1 (BẢN v3 ĐẦY ĐỦ 9/9 TRANG KT)", font=F_H2, fill=C_INK)
qa_v3 = [
    ["Đọc đủ 9/9 trang PDF KT độ phân giải cao", "PASS", "MB T1, T2, T3, Mái + 3 Mặt đứng + 2 Mặt cắt A-A, C-C"],
    ["Bổ sung MB Kết cấu & Tải trọng Tầng Mái", "PASS", "Mái phẳng S120 (+10.000) + Mái dốc S100 (i=2%) + Đỉnh +11.18"],
    ["Bổ sung MB Đà kiềng & Tải tường Tầng 1", "PASS", "SL +0.400, đủ tường biên 200 & 7 đoạn tường ngăn 100 T1"],
    ["Hiệu chỉnh chiều cao tường Tầng 3", "PASS", "H_tầng = 2.70m (+7.30 -> +10.00), không tính dư lên +11.18"],
    ["Đủ 100% tường 100 mm T1 + T2 + T3", "PASS", "23 đoạn tường 100 mm + 5 đoạn gờ/cửa lấy sáng Tầng Mái"],
    ["Địa điểm, ĐCCT & dung tích bồn nước", "WARN", "Tạm theo Nha Trang, ngàm EL -0.80m, bồn nước LL=5.0 kN/m²"],
]
draw_table(d5, rx5, 795, [295, 85, 695], 36, ["Hạng mục kiểm tra", "KQ", "Bằng chứng xác nhận"], qa_v3, font_row=F_XS)

pages = [p1, p2, p3, p4, p5]
for idx, img in enumerate(pages, 1):
    img.save(os.path.join(BASE_DIR, f"preview_v3_page_{idx}.png"), "PNG")

local_pdf = os.path.join(BASE_DIR, "PAKC_MB_TaiTrong_v3.pdf")
p1.save(local_pdf, "PDF", resolution=150.0, save_all=True, append_images=pages[1:])

os.makedirs(TESTING_DIR, exist_ok=True)
drive_pdf = os.path.join(TESTING_DIR, "NhaTrangVilla_PAKC_MB_TaiTrong_v3.pdf")
p1.save(drive_pdf, "PDF", resolution=150.0, save_all=True, append_images=pages[1:])
print("PDF v3 SAVED:", drive_pdf, "SIZE:", os.path.getsize(drive_pdf), "bytes")
