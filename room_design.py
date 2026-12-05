import pygame

from algorithms import draw_dda, draw_polygon_outline, polygon_fill, flood_fill
from config import (
    WIDTH, HEIGHT, BACKGROUND, BLACK, WALL_BACK, WALL_SIDE, GRID_COLOR,
    FLOOR_COLORS, DEFAULT_FLOOR, BACK_WALL, SIDE_WALL, RIGHT_WALL, FLOOR,
    OUTLINE_THICKNESS, FLOOR_SEED, GRID_ROWS, GRID_COLS
)

# Furniture palette (RGB).  The room geometry and Team 1 algorithms remain unchanged.
WOOD = (126, 79, 46)
WOOD_LIGHT = (169, 116, 73)
WOOD_TOP = (190, 139, 91)
WOOD_DARK = (83, 53, 37)
CREAM = (244, 235, 218)
WHITE_LINEN = (250, 246, 237)
PINK = (190, 119, 128)
PINK_LIGHT = (222, 171, 172)
DARK = (45, 39, 35)
GREEN = (76, 112, 69)
GREEN_LIGHT = (120, 151, 91)
GOLD = (176, 132, 75)

# ---- أماكن الأثاث (عدلي الأرقام دي لو عايزة تحركي حاجة) ----
BED_X, BED_Y = 297, 355   # السرير في الكورنر: X يمين/شمال - Y مكان لزقته في الحيطة الخلفية
BED_SCALE = 0.9           # حجم السرير والكومودينو (1.0 = الحجم الأصلي، أصغر = أصغر)
SOFA_Y = 490              # مكان الطرف القريب للكنبة (الرقم الأكبر = لتحت)
SOFA_GAP = 5              # المسافة بين الكنبة والحيطة الشمال
SOFA_SCALE = 1.1
SOFA_HEIGHT_SCALE = 1.75

def _poly(surface, points, color, outline=WOOD_DARK, width=1):
    """Small 2D polygon helper; uses Team 1's polygon fill and DDA outline."""
    polygon_fill(surface, color, points)
    if outline:
        draw_polygon_outline(surface, outline, points, width)


def _line(surface, color, start, end, width=1):
    """Draw a line with the original DDA algorithm."""
    if width <= 1:
        draw_dda(surface, color, start[0], start[1], end[0], end[1])
    else:
        for offset in range(width):
            draw_dda(surface, color, start[0], start[1] + offset, end[0], end[1] + offset)


def _ellipse(surface, color, rect, outline=None, width=1):
    pygame.draw.ellipse(surface, color, rect)
    if outline:
        pygame.draw.ellipse(surface, outline, rect, width)


def _rect(surface, color, rect, outline=None, width=1, border_radius=0):
    pygame.draw.rect(surface, color, rect, border_radius=border_radius)
    if outline:
        pygame.draw.rect(surface, outline, rect, width, border_radius=border_radius)


def _draw_plant(surface, x, y, scale=1.0, pot_color=(190, 157, 125)):
    """Compact decorative potted plant, drawn entirely in 2D."""
    w, h = int(20 * scale), int(16 * scale)
    _poly(surface, [(x-w//2, y), (x+w//2, y), (x+w//3, y+h), (x-w//3, y+h)], pot_color)
    _line(surface, WOOD_DARK, (x-w//2, y), (x+w//2, y), 1)
    for dx, dy, rx, ry in [(-7,-17,7,4), (0,-23,7,5), (7,-17,7,4), (-2,-12,6,4), (10,-10,5,4)]:
        r = max(2, int(rx*scale))
        _ellipse(surface, GREEN if dx % 2 else GREEN_LIGHT,
                 (int(x+(dx-rx)*scale), int(y+(dy-ry)*scale), 2*r, max(3,int(2*ry*scale))))


def _draw_wall_decor(surface):
    """Wall shelf, books and framed botanical prints."""
    # Floating shelf on the back wall
    _poly(surface, [(420, 190), (548, 190), (548, 196), (420, 196)], WOOD_TOP)
    _poly(surface, [(424, 196), (429, 196), (429, 205), (424, 205)], WOOD)
    _poly(surface, [(539, 196), (544, 196), (544, 205), (539, 205)], WOOD)
    # Books and a small horizontal stack
    for x, h, c in [(438,25,(224,211,190)), (445,29,(190,177,158)), (452,26,(236,228,211)),
                    (488,24,(205,192,174)), (495,28,(231,220,201)), (502,25,(173,160,144))]:
        _rect(surface, c, (x, 190-h, 5, h), WOOD_DARK, 1)
        _line(surface, (120,91,67), (x+1, 190-h+5), (x+4, 190-h+5))
    _rect(surface, (220,211,194), (462,178,22,6), WOOD_DARK, 1)
    _rect(surface, (194,181,163), (460,184,25,5), WOOD_DARK, 1)
    # Trailing plant
    _draw_plant(surface, 421, 188, 0.8)
    for i in range(5):
        yy = 198 + i*7
        xx = 420 + (i%2)*3
        _line(surface, GREEN, (xx, yy), (xx-2, yy+7), 2)
        _ellipse(surface, GREEN_LIGHT, (xx-8, yy+1, 7, 4))
        _ellipse(surface, GREEN, (xx+1, yy+4, 7, 4))

    # Three framed pictures, aligned to the existing back wall
    frames = [(590, 135, 43, 52), (642, 126, 51, 63), (703, 135, 43, 52)]
    for x, y, w, h in frames:
        _rect(surface, WOOD, (x, y, w, h), WOOD_DARK, 1)
        _rect(surface, (248, 241, 229), (x+4, y+4, w-8, h-8), (205,190,171), 1)
    # Abstract botanical artwork
    _ellipse(surface, (222,181,174), (601,148,20,25))
    _ellipse(surface, (205,151,148), (610,157,15,22))
    _line(surface, (116,76,68), (667, 177), (667, 143), 2)
    for yy, side in [(151,-1),(158,1),(166,-1),(173,1)]:
        _ellipse(surface, (157,91,83), (667 + side*7-4, yy, 10, 6))


def _draw_desk(surface, rotation=0):
    rotation = rotation % 360
    if rotation in (0, 180):
        # 0°: Front view (facing viewer), 180°: Back view (facing away)
        _poly(surface, [(514, 374), (520, 374), (520, 412), (514, 412)], WOOD_DARK)
        _poly(surface, [(610, 374), (616, 374), (616, 412), (610, 412)], WOOD_DARK)
        _poly(surface, [(504, 374), (511, 374), (511, 422), (504, 422)], WOOD)
        _poly(surface, [(619, 374), (626, 374), (626, 422), (619, 422)], WOOD)

        _poly(surface, [(508, 350), (622, 350), (632, 368), (498, 368)], WOOD_TOP)
        _poly(surface, [(498, 368), (632, 368), (632, 374), (498, 374)], WOOD)

        if rotation == 0:
            _poly(surface, [(545, 320), (585, 320), (585, 348), (545, 348)], DARK, BLACK, 2)
            _poly(surface, [(540, 348), (590, 348), (594, 355), (536, 355)], (150, 150, 150), BLACK, 1)
        else:
            # Back of monitor
            _poly(surface, [(545, 320), (585, 320), (585, 348), (545, 348)], (70, 68, 66), BLACK, 2)
            _poly(surface, [(561, 348), (569, 348), (569, 355), (561, 355)], (120, 120, 120), BLACK, 1)
    else:
        # 90° / 270°: Side profile (upright, turned around vertical Y-axis)
        _poly(surface, [(542, 374), (549, 374), (549, 422), (542, 422)], WOOD)
        _poly(surface, [(581, 374), (588, 374), (588, 422), (581, 422)], WOOD_DARK)
        _poly(surface, [(538, 352), (592, 352), (596, 368), (534, 368)], WOOD_TOP)
        _poly(surface, [(534, 368), (596, 368), (596, 374), (534, 374)], WOOD_LIGHT)
        # Side profile of monitor
        mx = 555 if rotation == 90 else 571
        _poly(surface, [(mx, 320), (mx + 6, 320), (mx + 6, 348), (mx, 348)], DARK, BLACK, 2)
        _poly(surface, [(mx - 4, 348), (mx + 10, 348), (mx + 12, 355), (mx - 6, 355)], (150, 150, 150), BLACK, 1)


def _draw_chair(surface, rotation=0):
    rotation = rotation % 360
    # 4 straight vertical legs in all orientations
    _poly(surface, [(553, 410), (556, 410), (556, 434), (553, 434)], WOOD_DARK)
    _poly(surface, [(582, 410), (585, 410), (585, 434), (582, 434)], WOOD_DARK)
    _poly(surface, [(550, 416), (554, 416), (554, 440), (550, 440)], WOOD_DARK)
    _poly(surface, [(584, 416), (588, 416), (588, 440), (584, 440)], WOOD_DARK)

    if rotation == 0:
        _rect(surface, PINK, (549, 374, 40, 34), (112, 70, 67), 2, 8)
        _poly(surface, [(551, 403), (587, 403), (591, 416), (547, 416)], PINK, (112, 70, 67), 2)
    elif rotation == 180:
        # Back view: full backrest hides seat back
        _poly(surface, [(551, 408), (587, 408), (589, 416), (549, 416)], (165, 102, 110), (112, 70, 67), 2)
        _rect(surface, PINK, (549, 374, 40, 38), (112, 70, 67), 2, 8)
    elif rotation == 90:
        # Side profile facing right (backrest on left)
        _poly(surface, [(550, 406), (586, 406), (588, 416), (550, 416)], PINK, (112, 70, 67), 2)
        _rect(surface, (175, 108, 116), (549, 374, 11, 38), (112, 70, 67), 2, 4)
    else:
        # 270°: Side profile facing left (backrest on right)
        _poly(surface, [(550, 406), (586, 406), (588, 416), (550, 416)], PINK, (112, 70, 67), 2)
        _rect(surface, (175, 108, 116), (578, 374, 11, 38), (112, 70, 67), 2, 4)


def _draw_desk_and_chair(surface):
    _draw_desk(surface)
    _draw_chair(surface)


def _draw_bed_side_view(surface, facing_right=True):
    """Clean, realistic side elevation of a bed with headboard, footboard, legs, mattress, pillow, and blanket."""
    # Canvas region: x in [250, 410] (width 160), y in [310, 410] (height 100)
    x0, x1 = 250, 410
    y_floor = 410
    y_rail_bot = 394
    y_rail_top = 382
    y_mattress_top = 364

    # 4 straight vertical wooden legs (back pair slightly darker, front pair main wood)
    for lx in (x0 + 6, x1 - 14):
        _poly(surface, [(lx + 3, y_rail_bot), (lx + 9, y_rail_bot), (lx + 9, y_floor - 2), (lx + 3, y_floor - 2)], WOOD_DARK)
    for lx in (x0 + 3, x1 - 11):
        _poly(surface, [(lx, y_rail_bot), (lx + 8, y_rail_bot), (lx + 8, y_floor), (lx, y_floor)], WOOD)

    # Headboard (tall, with inner recessed panel) and Footboard (lower)
    if facing_right:
        hb_x0, hb_x1 = x0, x0 + 14
        fb_x0, fb_x1 = x1 - 10, x1
        matt_x0, matt_x1 = hb_x1, fb_x0
        pil_pts = [(matt_x0 + 4, y_mattress_top), (matt_x0 + 38, y_mattress_top - 4),
                   (matt_x0 + 42, y_mattress_top - 12), (matt_x0 + 6, y_mattress_top - 14)]
        blanket_x0, blanket_x1 = matt_x0 + 46, matt_x1
        fold_x0, fold_x1 = blanket_x0, blanket_x0 + 14
    else:
        hb_x0, hb_x1 = x1 - 14, x1
        fb_x0, fb_x1 = x0, x0 + 10
        matt_x0, matt_x1 = fb_x1, hb_x0
        pil_pts = [(matt_x1 - 4, y_mattress_top), (matt_x1 - 38, y_mattress_top - 4),
                   (matt_x1 - 42, y_mattress_top - 12), (matt_x1 - 6, y_mattress_top - 14)]
        blanket_x0, blanket_x1 = matt_x0, matt_x1 - 46
        fold_x0, fold_x1 = blanket_x1 - 14, blanket_x1

    # Mattress (thick, clean cream)
    _poly(surface, [(matt_x0, y_mattress_top), (matt_x1, y_mattress_top),
                    (matt_x1, y_rail_top), (matt_x0, y_rail_top)],
          (250, 245, 236), (178, 151, 126), 1)
    # Subtle lower mattress shading
    _poly(surface, [(matt_x0, y_rail_top - 6), (matt_x1, y_rail_top - 6),
                    (matt_x1, y_rail_top), (matt_x0, y_rail_top)],
          (236, 226, 208), (178, 151, 126), 1)

    # Draped blanket / duvet over the mattress
    _poly(surface, [(blanket_x0, y_mattress_top - 3), (blanket_x1, y_mattress_top - 3),
                    (blanket_x1, y_rail_top + 2), (blanket_x0, y_rail_top + 2)],
          PINK_LIGHT, (145, 91, 86), 1)
    # Side drape shading
    _poly(surface, [(blanket_x0, y_mattress_top + 6), (blanket_x1, y_mattress_top + 6),
                    (blanket_x1, y_rail_top + 2), (blanket_x0, y_rail_top + 2)],
          PINK, (145, 91, 86), 1)
    # Blanket fold
    _poly(surface, [(fold_x0, y_mattress_top - 4), (fold_x1, y_mattress_top - 4),
                    (fold_x1, y_rail_top), (fold_x0, y_rail_top)],
          (240, 215, 205), (145, 91, 86), 1)

    # Natural sloped pillow against headboard
    _poly(surface, pil_pts, (250, 244, 231), (185, 170, 150), 1)

    # Bed frame side rail
    _poly(surface, [(hb_x1 - 2, y_rail_top), (fb_x0 + 2, y_rail_top),
                    (fb_x0 + 2, y_rail_bot), (hb_x1 - 2, y_rail_bot)],
          WOOD, WOOD_DARK, 1)

    # Headboard & Footboard (drawn cleanly over rail ends)
    _poly(surface, [(hb_x0, 326), (hb_x1, 326), (hb_x1, y_rail_bot), (hb_x0, y_rail_bot)],
          WOOD_TOP, WOOD_DARK, 1)
    _poly(surface, [(hb_x0 + 3, 334), (hb_x1 - 3, 334), (hb_x1 - 3, y_rail_top), (hb_x0 + 3, y_rail_top)],
          WOOD_LIGHT, WOOD_DARK, 1)
    _poly(surface, [(fb_x0, 354), (fb_x1, 354), (fb_x1, y_rail_bot), (fb_x0, y_rail_bot)],
          WOOD_TOP, WOOD_DARK, 1)


def _draw_bed_and_nightstands(surface, x=None, y=None, scale=None, rotation=0):
    rot = rotation % 360
    if rot == 90:
        _draw_bed_side_view(surface, facing_right=True)
        return
    if rot == 270:
        _draw_bed_side_view(surface, facing_right=False)
        return

    # سرير واقعي في الكورنر الشمال، راسه على الحيطة الخلفية (حيطة الشباك)
    S = -0.40   # ميل العمق عشان يبان منظور (الرجلين تميل ناحية الشمال)
    bed_x = BED_X if x is None else x
    bed_y = BED_Y if y is None else y
    bed_scale = BED_SCALE if scale is None else scale

    def _rot_uv(u, v):
        if rot == 180:
            return (188 - u, 74 - v)
        return (u, v)

    def P(u, v, z):
        """u: عرض، v: بعد عن الحيطة الخلفية (ناحية الكاميرا)، z: ارتفاع"""
        ru, rv = _rot_uv(u, v)
        k = bed_scale
        return (int(bed_x + k * (ru + S * rv)), int(bed_y + k * (rv - z)))

    def P_raw(ru, rv, z):
        k = bed_scale
        return (int(bed_x + k * (ru + S * rv)), int(bed_y + k * (rv - z)))

    def box(u0, u1, v0, v1, z0, z1, top, front, side, out=WOOD_DARK):
        ru0, rv0 = _rot_uv(u0, v0)
        ru1, rv1 = _rot_uv(u1, v1)
        ua, ub = min(ru0, ru1), max(ru0, ru1)
        va, vb = min(rv0, rv1), max(rv0, rv1)
        # الجنب اللي ناحية اليمين
        _poly(surface, [P_raw(ub, va, z0), P_raw(ub, vb, z0), P_raw(ub, vb, z1), P_raw(ub, va, z1)], side, out, 1)
        # الوش اللي ناحية الكاميرا
        _poly(surface, [P_raw(ua, vb, z0), P_raw(ub, vb, z0), P_raw(ub, vb, z1), P_raw(ua, vb, z1)], front, out, 1)
        # السطح اللي فوق
        _poly(surface, [P_raw(ua, va, z1), P_raw(ub, va, z1), P_raw(ub, vb, z1), P_raw(ua, vb, z1)], top, out, 1)

    # ظل على الأرض
    _poly(surface, [P(0, 70, 0), P(158, 70, 0), P(164, 84, 0), P(4, 84, 0)],
          (150, 125, 100), None)

    # راس السرير (خشب عالي على الحيطة) + لوح مزخرف
    box(0, 150, 0, 6, 0, 52, WOOD_TOP, WOOD, WOOD_LIGHT)
    _poly(surface, [P(10, 6, 22), P(140, 6, 22), P(140, 6, 46), P(10, 6, 46)],
          WOOD_LIGHT, WOOD_DARK, 1)

    # فريم السرير
    box(0, 150, 0, 74, 0, 13, WOOD_TOP, WOOD, WOOD_LIGHT)

    # المرتبة
    box(3, 147, 6, 72, 13, 25, (252, 247, 238), (236, 226, 208), (222, 210, 190), (178, 151, 126))

    # المخدات (مرتبة بشكل طبيعي عند رأس السرير)
    box(14, 70, 8, 26, 25, 31, (250, 244, 231), (238, 228, 210), (222, 210, 190), (190, 176, 157))
    box(80, 136, 8, 26, 25, 31, (250, 244, 231), (238, 228, 210), (222, 210, 190), (190, 176, 157))

    # البطانية (مفرودة بنعومة وتناسق على السرير بدون أشكال بارزة غير طبيعية)
    box(2, 148, 30, 74, 13, 27, PINK_LIGHT, PINK, (165, 102, 110), (145, 91, 86))
    # طية البطانية الفاتحة (متناسقة مع السطح)
    box(2, 148, 30, 39, 25, 28, (240, 215, 205), (226, 190, 185), (200, 160, 160), (145, 91, 86))

    # الكومودينو على يمين السرير
    box(158, 188, 4, 34, 0, 36, WOOD_TOP, WOOD, WOOD_LIGHT)
    _line(surface, WOOD_DARK, P(161, 34, 22), P(185, 34, 22), 1)
    kx, ky = P(173, 34, 12)
    _ellipse(surface, GOLD, (kx - 2, ky - 2, 4, 4))

    # أباجورة بشكل الأباجورة الأصلية على الكومودينو
    lamp_x, lamp_y = P(164, 18, 37)
    _ellipse(surface, WOOD_DARK, (lamp_x - 6, lamp_y - 3, 12, 6))
    _line(surface, GOLD, P(164, 18, 39), P(164, 18, 57), 3)
    _poly(surface, [P(154, 18, 57), P(174, 18, 57),
                    P(171, 18, 72), P(158, 18, 72)],
          (250, 222, 166), GOLD, 1)

    # وردة صغيرة على الكومودينو
    flower_x, flower_y = P(182, 18, 36)
    _draw_plant(surface, flower_x, flower_y, 0.55, (190, 157, 125))


def _draw_wall_shelf(surface):
    """Floating shelf and books on the back wall above the bed."""
    S = -0.40
    k = BED_SCALE

    def P(u, v, z):
        return (int(BED_X + k * (u + S * v)), int(BED_Y + k * (v - z)))

    def box(u0, u1, v0, v1, z0, z1, top, front, side, out=WOOD_DARK):
        _poly(surface, [P(u1, v0, z0), P(u1, v1, z0), P(u1, v1, z1), P(u1, v0, z1)], side, out, 1)
        _poly(surface, [P(u0, v1, z0), P(u1, v1, z0), P(u1, v1, z1), P(u0, v1, z1)], front, out, 1)
        _poly(surface, [P(u0, v0, z1), P(u1, v0, z1), P(u1, v1, z1), P(u0, v1, z1)], top, out, 1)

    _poly(surface, [P(8, 0, 88), P(148, 0, 88), P(148, 8, 88), P(8, 8, 88)], WOOD_TOP)
    _poly(surface, [P(12, 7, 88), P(18, 7, 88), P(18, 7, 78), P(12, 7, 78)], WOOD)
    _poly(surface, [P(138, 7, 88), P(144, 7, 88), P(144, 7, 78), P(138, 7, 78)], WOOD)

    box(18, 27, 2, 7, 88, 104, (180, 70, 60), WOOD_DARK, (145, 55, 48), WOOD_DARK)
    box(34, 43, 2, 7, 88, 108, (65, 100, 150), WOOD_DARK, (48, 75, 120), WOOD_DARK)
    box(51, 61, 2, 7, 88, 102, (210, 170, 70), WOOD_DARK, (170, 130, 50), WOOD_DARK)
    box(70, 80, 2, 7, 88, 106, (70, 125, 85), WOOD_DARK, (52, 96, 65), WOOD_DARK)
    box(91, 101, 2, 7, 88, 103, (150, 75, 60), WOOD_DARK, (120, 55, 45), WOOD_DARK)

def _draw_rug(surface, rotation=0):
    # سجادة في منتصف الغرفة بشكل شبه منحرف يتبع منظور الأرضية
    if rotation % 180 == 0:
        _poly(surface, [(410, 420), (690, 420), (710, 480), (390, 480)],
              (238, 229, 214), (181, 160, 139), 1)
        _poly(surface, [(428, 428), (672, 428), (685, 472), (415, 472)],
              (216, 181, 170), None)
        _poly(surface, [(444, 435), (656, 435), (666, 465), (434, 465)],
              (238, 229, 214), None)
    else:
        # 90° / 270°: rotated horizontally on the floor plane (deeper, narrower trapezoid)
        _poly(surface, [(505, 380), (595, 380), (615, 480), (485, 480)],
              (238, 229, 214), (181, 160, 139), 1)
        _poly(surface, [(515, 392), (585, 392), (600, 468), (500, 468)],
              (216, 181, 170), None)
        _poly(surface, [(523, 404), (577, 404), (588, 456), (512, 456)],
              (238, 229, 214), None)


def _wall_x(y):
    """x of the left wall/floor edge at height y (front-left to back-left of FLOOR)."""
    return 294 - 0.712 * (y - 357)


def _draw_sofa_side_view(surface, facing_right=True):
    """Clean, realistic side elevation of a sofa with legs, base, sloped backrest, cushion, and rounded armrest."""
    OUT = (40, 60, 75)
    TOP = (125, 158, 176)
    FRONT = (79, 108, 127)
    SIDE = (65, 91, 108)
    SEAT_TOP = (160, 186, 196)

    x0, x1 = 500, 605
    y_floor = 460
    y_base_bot = 450
    y_base_top = 434

    # 4 short wooden legs
    for lx in (x0 + 8, x1 - 16):
        _poly(surface, [(lx, y_base_bot), (lx + 8, y_base_bot), (lx + 6, y_floor), (lx + 2, y_floor)], WOOD_DARK)

    # Upholstered base frame
    _poly(surface, [(x0, y_base_top), (x1, y_base_top), (x1, y_base_bot), (x0, y_base_bot)], FRONT, OUT, 1)

    if facing_right:
        # Backrest on left, seat extending right
        back_pts = [(x0, y_base_top), (x0 + 2, 384), (x0 + 24, 384), (x0 + 28, y_base_top)]
        back_cushion = [(x0 + 22, 392), (x0 + 36, 394), (x0 + 38, 422), (x0 + 22, 424)]
        seat_rect = (x0 + 24, 418, x1 - (x0 + 26), 18)
        arm_rect = (x0 + 18, 408, x1 - (x0 + 20), 28)
    else:
        # Backrest on right, seat extending left
        back_pts = [(x1, y_base_top), (x1 - 2, 384), (x1 - 24, 384), (x1 - 28, y_base_top)]
        back_cushion = [(x1 - 22, 392), (x1 - 36, 394), (x1 - 38, 422), (x1 - 22, 424)]
        seat_rect = (x0 + 2, 418, x1 - (x0 + 26), 18)
        arm_rect = (x0 + 2, 408, x1 - (x0 + 20), 28)

    # Backrest frame
    _poly(surface, back_pts, SIDE, OUT, 1)
    # Plush seat cushion (rounded)
    _rect(surface, SEAT_TOP, seat_rect, OUT, 1, border_radius=5)
    # Plush back cushion
    _poly(surface, back_cushion, SEAT_TOP, OUT, 1)
    # Near-side armrest with comfortable rounded top
    _rect(surface, TOP, arm_rect, OUT, 1, border_radius=7)
    _rect(surface, FRONT, (arm_rect[0] + 2, arm_rect[1] + 6, arm_rect[2] - 4, arm_rect[3] - 6), OUT, 1, border_radius=5)


def _draw_sofa_front_view(surface, facing_front=True):
    """Clean front/back elevation of a 2-cushion sofa for 180° orientation."""
    OUT = (40, 60, 75)
    TOP = (125, 158, 176)
    FRONT = (79, 108, 127)
    SIDE = (65, 91, 108)
    SEAT_TOP = (160, 186, 196)

    x0, x1 = 490, 610
    y_floor = 460
    for lx in (x0 + 8, x1 - 16):
        _poly(surface, [(lx, 450), (lx + 8, 450), (lx + 6, y_floor), (lx + 2, y_floor)], WOOD_DARK)

    if facing_front:
        _rect(surface, SIDE, (x0 + 10, 386, x1 - x0 - 20, 48), OUT, 1, border_radius=6)
        _rect(surface, FRONT, (x0 + 10, 430, x1 - x0 - 20, 20), OUT, 1, border_radius=3)
        mid = (x0 + x1) // 2
        _rect(surface, SEAT_TOP, (x0 + 14, 416, mid - x0 - 15, 16), OUT, 1, border_radius=4)
        _rect(surface, SEAT_TOP, (mid + 1, 416, x1 - mid - 15, 16), OUT, 1, border_radius=4)
        _rect(surface, TOP, (x0, 408, 14, 42), OUT, 1, border_radius=5)
        _rect(surface, TOP, (x1 - 14, 408, 14, 42), OUT, 1, border_radius=5)
    else:
        _rect(surface, SIDE, (x0, 386, x1 - x0, 64), OUT, 1, border_radius=6)


def _draw_sofa(surface, target_x=None, target_y=None, rotation=0):
    rot = rotation % 360
    if rot == 90:
        _draw_sofa_side_view(surface, facing_right=True)
        return
    if rot == 270:
        _draw_sofa_side_view(surface, facing_right=False)
        return
    if rot == 180:
        _draw_sofa_front_view(surface, facing_front=True)
        return

    # كنبة ملزوقة في الحيطة الشمال ووشها ناحية اليمين (ناحية الباب)
    OUT = (40, 60, 75)
    TOP = (125, 158, 176)      # الأسطح اللي فوق
    FRONT = (79, 108, 127)     # الوش اللي ناحية الكاميرا
    SIDE = (65, 91, 108)       # الجنب اللي ناحية الباب
    SEAT_TOP = (160, 186, 196)

    y_near = SOFA_Y            # الطرف القريب من الكاميرا
    LEN = 58                  # طول الكنبة (على امتداد الحيطة)
    original_x = int(_wall_x(y_near) + SOFA_GAP)
    offset_x = 0 if target_x is None else target_x - original_x
    offset_y = 0 if target_y is None else target_y - y_near

    def P_raw(ru, rv, z):
        yf = y_near - rv * SOFA_SCALE
        return (
            int(_wall_x(yf) + SOFA_GAP + ru * SOFA_SCALE + offset_x),
            int(yf - z * SOFA_SCALE + offset_y)
        )

    def P(u, v, z):
        """u: بعد عن الحيطة، v: مسافة للورا، z: ارتفاع"""
        return P_raw(u, v, z)

    def box(u0, u1, v0, v1, z0, z1, top, front, side):
        ua, ub = min(u0, u1), max(u0, u1)
        va, vb = min(v0, v1), max(v0, v1)
        # الجنب اللي ناحية الباب
        _poly(surface, [P_raw(ub, va, z0), P_raw(ub, vb, z0), P_raw(ub, vb, z1), P_raw(ub, va, z1)], side, OUT, 1)
        # الوش اللي ناحية الكاميرا
        _poly(surface, [P_raw(ua, va, z0), P_raw(ub, va, z0), P_raw(ub, va, z1), P_raw(ua, va, z1)], front, OUT, 1)
        # السطح اللي فوق
        _poly(surface, [P_raw(ua, va, z1), P_raw(ub, va, z1), P_raw(ub, vb, z1), P_raw(ua, vb, z1)], top, OUT, 1)

    # ظل على الأرض
    _poly(surface, [P(-3, -3, 0), P(62, -3, 0), P(62, LEN + 3, 0), P(-3, LEN + 3, 0)],
          (150, 125, 100), None)

    # القاعدة
    box(0, 56, 0, LEN, 0, 12, TOP, FRONT, SIDE)
    # مسند الضهر (على الحيطة)
    box(0, 14, 0, LEN, 12, 40, TOP, FRONT, SIDE)
    # الدراع البعيد
    box(14, 56, LEN - 8, LEN, 12, 28, TOP, FRONT, SIDE)
    # مخدة القعدة
    box(14, 54, 8, LEN - 8, 12, 21, SEAT_TOP, FRONT, SIDE)
    # الدراع القريب
    box(14, 56, 0, 8, 12, 28, TOP, FRONT, SIDE)




def _draw_bookcase(surface, rotation=0):
    rotation = rotation % 360
    if rotation == 0:
        # مكتبة الكتب على الحائط الخلفي يمين الشباك
        _rect(surface, WOOD, (650, 260, 65, 90), WOOD_DARK, 2)

        for y in (280, 303, 326):
            _line(surface, WOOD_DARK, (654, y), (711, y), 2)

        for x, y, color in [
            (658, 264, (180, 70, 60)),
            (670, 264, (65, 100, 150)),
            (684, 264, (210, 170, 70)),
            (698, 264, (70, 125, 85)),
            (660, 287, (210, 170, 70)),
            (675, 287, (150, 75, 60)),
            (692, 287, (65, 100, 150)),
            (658, 310, (70, 125, 85)),
            (675, 310, (210, 170, 70)),
            (694, 310, (150, 75, 60))
        ]:
            _rect(surface, color, (x, y, 8, 17), WOOD_DARK, 1)
    elif rotation == 180:
        _rect(surface, WOOD_LIGHT, (650, 260, 65, 90), WOOD_DARK, 2)
    else:
        _rect(surface, WOOD, (668, 260, 28, 90), WOOD_DARK, 2)


def _draw_wardrobe(surface, rotation=0):
    rotation = rotation % 360
    if rotation == 0:
        # دولاب بجانب المكتبة
        _rect(surface, (205, 180, 145), (725, 230, 65, 120), (110, 85, 60), 2)
        _line(surface, (110, 85, 60), (757, 232), (757, 348), 2)
        _ellipse(surface, GOLD, (750, 285, 4, 4))
        _ellipse(surface, GOLD, (762, 285, 4, 4))
    elif rotation == 180:
        _rect(surface, (190, 165, 130), (725, 230, 65, 120), (110, 85, 60), 2)
    else:
        _rect(surface, (195, 170, 135), (743, 230, 28, 120), (110, 85, 60), 2)


def _draw_floor_plant(surface, rotation=0):
    # نبتة بجانب الباب
    _draw_plant(surface, 850, 455, 1.5, (150, 85, 55))


def _draw_storage_and_plant(surface):
    _draw_bookcase(surface)
    _draw_wardrobe(surface)
    _draw_floor_plant(surface)


def draw_furniture(surface):
    _draw_rug(surface)
    _draw_bed_and_nightstands(surface)
    _draw_sofa(surface)
    _draw_desk_and_chair(surface)
    _draw_storage_and_plant(surface)


def draw_room(surface, floor_color):
    """Fill the walls and the floor (Polygon Filling), then draw outlines (DDA)."""
    # نافذة أصغر
    window_frame = [(468, 205), (617, 205), (617, 305), (468, 305)]
    polygon_fill(surface, (115, 85, 65), window_frame)

    window_glass = [(475, 212), (610, 212), (610, 298), (475, 298)]
    polygon_fill(surface, (190, 220, 230), window_glass)
    draw_polygon_outline(surface, (245, 245, 235), window_glass, 2)

    draw_dda(surface, (245, 245, 235), 542, 212, 542, 298)
    draw_dda(surface, (245, 245, 235), 475, 255, 610, 255)

    left_curtain = [(448, 200), (468, 205), (468, 310), (448, 320)]
    right_curtain = [(617, 205), (637, 200), (637, 320), (617, 310)]
    polygon_fill(surface, (125, 45, 60), left_curtain)
    polygon_fill(surface, (125, 45, 60), right_curtain)
    draw_polygon_outline(surface, (75, 35, 40), left_curtain)
    draw_polygon_outline(surface, (75, 35, 40), right_curtain)
    
        # باب على الحائط اليمين
    door_frame = [(825, 215), (868, 232), (868, 445), (825, 382)]
    polygon_fill(surface, (245, 240, 230), door_frame)
    draw_polygon_outline(surface, (70, 55, 45), door_frame, 3)

    door = [(831, 223), (862, 237), (862, 437), (831, 388)]
    polygon_fill(surface, (100, 57, 39), door)
    draw_polygon_outline(surface, (65, 40, 30), door, 2)

    # مقبض الباب
    pygame.draw.circle(surface, (220, 180, 75), (856, 320), 5)

    for shape in (BACK_WALL, SIDE_WALL, RIGHT_WALL, FLOOR):
        draw_polygon_outline(surface, BLACK, shape, OUTLINE_THICKNESS)


_ORIGINAL_ASSET_CACHE = {}


def _draw_original_asset(surface, item, drawing_function, crop_area=None):
    crop_key = tuple(crop_area) if crop_area is not None else None
    cache_key = (
        item.kind.lower(),
        item.width,
        item.height,
        item.rotation,
        id(drawing_function),
        crop_key,
    )

    image = _ORIGINAL_ASSET_CACHE.get(cache_key)

    if image is None:
        temporary = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        drawing_function(temporary, rotation=item.rotation)

        rect = (
            pygame.Rect(crop_area)
            if crop_area is not None
            else temporary.get_bounding_rect()
        )

        if rect.width == 0 or rect.height == 0:
            return

        image = temporary.subsurface(rect).copy()

        scale = min(
            item.width / image.get_width(),
            item.height / image.get_height()
        )
        new_size = (
            max(1, int(image.get_width() * scale)),
            max(1, int(image.get_height() * scale))
        )
        image = pygame.transform.smoothscale(image, new_size)
        _ORIGINAL_ASSET_CACHE[cache_key] = image

    draw_x = item.x + (item.width - image.get_width()) // 2
    draw_y = item.y + (item.height - image.get_height()) // 2
    surface.blit(image, (draw_x, draw_y))

_FURNITURE_ASSETS = {
    "rug": _draw_rug,
    "carpet": _draw_rug,
    "bed": _draw_bed_and_nightstands,
    "sofa": _draw_sofa,
    "desk": _draw_desk,
    "chair": _draw_chair,
    "bookcase": _draw_bookcase,
    "wardrobe": _draw_wardrobe,
    "plant": _draw_floor_plant,
}


def draw_furniture_item(surface, item):
    drawing_function = _FURNITURE_ASSETS.get(item.kind.lower())
    if drawing_function is not None:
        _draw_original_asset(surface, item, drawing_function)


def draw_grid(surface):
    """Perspective grid on the floor, drawn with DDA (follows the FLOOR points)."""
    fl, fr, br, bl = FLOOR   # front-left, front-right, back-right, back-left

    # Lines parallel to the front edge of the floor
    for i in range(1, GRID_ROWS):
        t = i / GRID_ROWS
        x1 = fl[0] + (bl[0] - fl[0]) * t
        y1 = fl[1] + (bl[1] - fl[1]) * t
        x2 = fr[0] + (br[0] - fr[0]) * t
        y2 = fr[1] + (br[1] - fr[1]) * t
        draw_dda(surface, GRID_COLOR, x1, y1, x2, y2)

    # Lines going from the front edge to the back edge
    for i in range(1, GRID_COLS):
        t = i / GRID_COLS
        x1 = fl[0] + (fr[0] - fl[0]) * t
        x2 = bl[0] + (br[0] - bl[0]) * t
        draw_dda(surface, GRID_COLOR, x1, fl[1], x2, bl[1])


def new_room():
    """A fresh room (original look): default floor color, no grid yet."""
    base = pygame.Surface((WIDTH, HEIGHT))
    base.fill(BACKGROUND)
    draw_room(base, FLOOR_COLORS[DEFAULT_FLOOR])
    return base


def change_floor_color(base, color):
    """Change the floor color with Flood Fill (before the grid is drawn)."""
    flood_fill(base, FLOOR_SEED[0], FLOOR_SEED[1], color)


# ---- Room floor boundaries, wall snapping, and collision detection (screen coords) ----
FLOOR_TOP_Y = 350
FLOOR_BOTTOM_Y = 490
SNAP_TOLERANCE = 14

_FOOTPRINT_DEPTH = {
    "bed": 70,
    "sofa": 58,
    "desk": 34,
    "chair": 17,
    "bookcase": 22,
    "wardrobe": 26,
    "plant": 18,
}


def floor_x_bounds(y):
    """Return (x_left, x_right) of the perspective floor on screen at height y."""
    t = (y - FLOOR_TOP_Y) / float(FLOOR_BOTTOM_Y - FLOOR_TOP_Y)
    x_left = 250.0 - 100.0 * t
    x_right = 750.0 + 100.0 * t
    return x_left, x_right


def get_footprint_rect(item):
    """Return the 2D floor-contact rectangle for collision and boundary checks."""
    kind = item.kind.lower()
    if kind in ("carpet", "rug"):
        return pygame.Rect(item.x, item.y, item.width, item.height)

    depth = min(item.height, _FOOTPRINT_DEPTH.get(kind, 24))
    if item.rotation % 180 != 0:
        if kind == "bed":
            depth = min(item.height, 50)
        elif kind == "sofa":
            depth = min(item.height, 48)
        elif kind == "desk":
            depth = min(item.height, 36)
    fy = item.y + item.height - depth
    return pygame.Rect(item.x, fy, item.width, depth)


_WALL_CABINETS = ("bookcase", "wardrobe")


def is_inside_room(item):
    """Return True iff the item's floor footprint lies completely inside the perspective floor."""
    fp = get_footprint_rect(item)
    kind = item.kind.lower()

    if fp.bottom > FLOOR_BOTTOM_Y:
        return False

    if kind in _WALL_CABINETS:
        if fp.bottom < FLOOR_TOP_Y:
            return False
        xl_bot, xr_bot = floor_x_bounds(fp.bottom)
        return fp.left >= xl_bot - 1 and fp.right <= xr_bot + 1

    # Floor-standing furniture (bed, sofa, desk, chair, carpet, plant):
    # entire floor footprint [fp.top, fp.bottom] must lie on the floor [350, 490].
    if fp.top < FLOOR_TOP_Y:
        return False

    xl_top, xr_top = floor_x_bounds(fp.top)
    xl_bot, xr_bot = floor_x_bounds(fp.bottom)

    # Oblique corner items (0°/180° bed or 0° sofa) slant left as y increases
    if (kind == "bed" and item.rotation % 180 == 0) or (kind == "sofa" and item.rotation % 360 == 0):
        return fp.left >= xl_bot - 1 and fp.right <= xr_top + 1

    return (
        fp.left >= xl_top - 1
        and fp.right <= xr_top + 1
        and fp.left >= xl_bot - 1
        and fp.right <= xr_bot + 1
    )


def snap_to_walls(item, tolerance=SNAP_TOLERANCE):
    """Snap item cleanly to the nearest wall if within tolerance."""
    fp = get_footprint_rect(item)
    kind = item.kind.lower()

    if kind in _WALL_CABINETS:
        if abs(fp.bottom - FLOOR_TOP_Y) <= tolerance:
            item.y = FLOOR_TOP_Y - item.height
    else:
        if abs(fp.top - FLOOR_TOP_Y) <= tolerance:
            # Align the back edge of the floor footprint flush with y = 350
            item.y += FLOOR_TOP_Y - fp.top

    fp = get_footprint_rect(item)
    if kind in _WALL_CABINETS:
        xl, xr = floor_x_bounds(max(FLOOR_TOP_Y, min(FLOOR_BOTTOM_Y, fp.bottom)))
    else:
        xl_top, xr_top = floor_x_bounds(max(FLOOR_TOP_Y, min(FLOOR_BOTTOM_Y, fp.top)))
        xl_bot, xr_bot = floor_x_bounds(max(FLOOR_TOP_Y, min(FLOOR_BOTTOM_Y, fp.bottom)))
        if (kind == "bed" and item.rotation % 180 == 0) or (kind == "sofa" and item.rotation % 360 == 0):
            xl, xr = xl_bot, xr_top
        else:
            xl, xr = xl_top, xr_top

    if abs(fp.left - xl) <= tolerance:
        item.x = round(xl)
    elif abs(fp.right - xr) <= tolerance:
        item.x = round(xr) - item.width


def check_collision(item, others):
    """Return True if item's floor footprint overlaps any other item."""
    fp = get_footprint_rect(item)
    is_rug = item.kind.lower() in ("carpet", "rug")

    for other in others:
        if other is item:
            continue
        other_is_rug = other.kind.lower() in ("carpet", "rug")
        # Rugs sit flat under solid furniture, but collide with other rugs
        if is_rug != other_is_rug:
            continue
        if fp.colliderect(get_footprint_rect(other)):
            return True
    return False


def validate_placement(item, others):
    """Return True iff item is inside the room and does not collide with other furniture."""
    return is_inside_room(item) and not check_collision(item, others)


def build_scene(base):
    """Room + original grid + wall shelf; floor furniture is managed as interactive objects."""
    scene = base.copy()
    draw_grid(scene)
    _draw_wall_shelf(scene)
    return scene