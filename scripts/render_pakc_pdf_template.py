import sys
import os
from PIL import Image, ImageDraw, ImageFont

if sys.stdout.encoding != 'utf-8':
    sys.stdout.reconfigure(encoding='utf-8')

"""
Reusable A3-Landscape Engineering PDF & PNG Renderer Helpers for Skill `binh-pa-kc-etabs` (Agent 04).
- Canvas: 2480 x 1754 px (A3 Landscape @ 150 DPI), zero white-on-white text.
- Mandatory output directory: G:\\My Drive\\1.TAI LIEU\\70. AI\\TESTING
- Exports PNG per page for Visual Gate (`read_file`) before saving multi-page PDF.
"""

def resolve_testing_dir():
    """Auto-detect synced Google Drive TESTING directory across Office PC, Home PC, and Laptop."""
    cur = os.path.abspath(__file__)
    for _ in range(8):
        cur = os.path.dirname(cur)
        candidate = os.path.join(cur, "1.TAI LIEU", "70. AI", "TESTING")
        if os.path.exists(os.path.join(cur, "1.TAI LIEU")):
            return candidate
    for drv in ["G:\\My Drive", "G:\\Drive của tôi", "D:\\My Drive", "E:\\My Drive", "H:\\My Drive"]:
        if os.path.exists(drv):
            return os.path.join(drv, "1.TAI LIEU", "70. AI", "TESTING")
    return r"G:\My Drive\1.TAI LIEU\70. AI\TESTING"

DEFAULT_TESTING_DIR = resolve_testing_dir()
W, H = 2480, 1754

PALETTE = {
    "BG": (255, 255, 255),
    "INK": (20, 30, 48),
    "MUTED": (95, 108, 125),
    "GRID": (195, 70, 55),
    "DIM": (55, 75, 105),
    "COL": (18, 42, 78),
    "COL_TUM": (35, 115, 95),
    "BEAM_MAIN": (26, 84, 148),
    "BEAM_SEC": (70, 130, 180),
    "BORDER": (35, 50, 72),
    "HDR_BG": (232, 239, 248),
    "W200": (185, 38, 32),
    "W100_BM": (210, 105, 15),
    "W100_SL": (145, 35, 165),
    "W_PARA": (40, 125, 95),
}


def load_vn_font(size, bold=False):
    candidates = [
        r"C:\Windows\Fonts\arialbd.ttf" if bold else r"C:\Windows\Fonts\arial.ttf",
        r"C:\Windows\Fonts\segoeuib.ttf" if bold else r"C:\Windows\Fonts\segoeui.ttf",
    ]
    for p in candidates:
        if os.path.exists(p):
            return ImageFont.truetype(p, size)
    return ImageFont.load_default()


def draw_a3_frame(draw, project_name, subtitle, sheet_code, version_str, page_num, total_pages):
    f_title = load_vn_font(32, True)
    f_sub = load_vn_font(20, True)
    f_sm = load_vn_font(14, False)
    f_sm_b = load_vn_font(14, True)
    f_xs = load_vn_font(12, False)

    draw.rectangle([30, 30, W - 30, H - 30], outline=PALETTE["BORDER"], width=4)
    draw.rectangle([40, 40, W - 40, H - 40], outline=PALETTE["BORDER"], width=1)
    draw.rectangle([40, 40, W - 40, 130], fill=PALETTE["HDR_BG"], outline=PALETTE["BORDER"], width=2)
    draw.text((64, 53), f"{project_name}  |  {subtitle}", font=f_title, fill=PALETTE["INK"])
    draw.text((64, 96), "Tiêu chuẩn: TCVN 2737:2023 • TCVN 5574:2018 • TCVN 9386:2025", font=f_sm, fill=PALETTE["MUTED"])
    draw.rectangle([W - 360, 40, W - 40, 130], fill=(22, 50, 92), outline=PALETTE["BORDER"], width=2)
    draw.text((W - 340, 55), sheet_code, font=f_sub, fill=(255, 255, 255))
    draw.text((W - 340, 91), f"PHƯƠNG ÁN {version_str}  •  TRANG {page_num}/{total_pages}", font=f_sm, fill=(215, 228, 248))
    draw.line([40, H - 78, W - 40, H - 78], fill=PALETTE["BORDER"], width=1)
    draw.text(
        (60, H - 65),
        "Tài liệu do trợ lý AI lập tự động. Kết quả mang tính tham khảo, phải được kỹ sư có chứng chỉ hành nghề kiểm tra trước khi thiết kế/thi công.",
        font=f_xs,
        fill=PALETTE["MUTED"],
    )
    draw.text((W - 340, H - 65), f"{version_str} — XEM TRƯỚC TRƯỚC ETABS", font=f_sm_b, fill=PALETTE["GRID"])


def export_pages_to_testing_pdf(pages, scratch_dir, project_slug, version_str="v1"):
    os.makedirs(scratch_dir, exist_ok=True)
    os.makedirs(DEFAULT_TESTING_DIR, exist_ok=True)

    png_paths = []
    for idx, img in enumerate(pages, 1):
        p = os.path.join(scratch_dir, f"preview_{version_str}_page_{idx}.png")
        img.save(p, "PNG")
        png_paths.append(p)

    pdf_name = f"{project_slug}_PAKC_MB_TaiTrong_{version_str}.pdf"
    drive_pdf = os.path.join(DEFAULT_TESTING_DIR, pdf_name)
    pages[0].save(drive_pdf, "PDF", resolution=150.0, save_all=True, append_images=pages[1:])
    print(f"SAVED PDF: {drive_pdf} ({os.path.getsize(drive_pdf)} bytes)")
    return drive_pdf, png_paths
