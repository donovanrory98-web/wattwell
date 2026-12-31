"""Draws Wattwell's pictures: the cutaway house, the heat pump, the three types, solar, batteries and the grants.
    pip install --break-system-packages cairosvg uharfbuzz fonttools pillow
    python3 tools/drawings.py
Every price and rule on a picture is copied from the guide it sits on. If a guide changes, change the words here and run it again."""
import json, math, os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); SITE = os.path.join(ROOT, "site"); sys.path.insert(0, os.path.join(ROOT, "tools", "carto"))
from sketch import *
INK, INK2, INK3, L1, L2, W1, W2 = "#13203A", "#45506A", "#6A7387", "#C3CBD6", "#D9DFE7", "#F3F5F8", "#E8ECF2"
AMB, AMB2, TINT, WARM = "#F2A900", "#B87F00", "#FFF3D1", "#FFE7AE"
B, M, X = "schib-700", "schib-500", "schib-800"


def label(a, x, y, big, small, k=1.0, anchor="start", to=None, elbow=None):
    """Two lines of words, with a thin line to the thing they name."""
    L = [big] + ([small] if isinstance(small, str) else list(small or []))
    if to:
        pts = [(x + (-12 if anchor == "start" else 12) * k, y - 9 * k)] + ([elbow] if elbow else []) + [to]
        a.line(pts, INK, 1.7 * k); a.circle(to[0], to[1], 5 * k, "#fff", INK, 1.7 * k)
    a.text(x, y, L[0], 27 * k, B, INK, anchor)
    for i, t in enumerate(L[1:]): a.text(x, y + (30 + 27 * i) * k, t, 21 * k, M, INK2, anchor)


def badge(a, x, y, num, r=25):
    a.circle(x, y, r + 3, "#fff"); a.circle(x, y, r, INK); a.text(x, y + r * .36, str(num), r * 1.05, X, "#fff", "middle")


def radiator(a, x, y, w, h, hot=True):
    a.rect(x, y, w, h, AMB if hot else L1, r=4); q = w / max(1, round(w / 15)); i = q
    while i < w - 2: a.line([(x + i, y + 6), (x + i, y + h - 6)], AMB2 if hot else INK3, 2, opacity=".55"); i += q
    a.rect(x - 3, y + 5, w + 6, 6, AMB2 if hot else INK3, r=3, opacity=".9"); a.rect(x - 3, y + h - 11, w + 6, 6, AMB2 if hot else INK3, r=3, opacity=".9")


def pump(a, x, y, k=1.0, fan=True):
    """An outdoor heat pump unit. x, y is the bottom left; 150 by 112 at k = 1."""
    w, h = 150 * k, 112 * k; a.rect(x + 10 * k, y - 8 * k, 26 * k, 8 * k, INK); a.rect(x + w - 36 * k, y - 8 * k, 26 * k, 8 * k, INK)
    y0 = y - h - 6 * k; a.rect(x, y0, w, h, "#fff", INK, 3.4 * k, r=6 * k); cx, cy, r = x + 58 * k, y0 + h / 2, 43 * k
    a.circle(cx, cy, r, W2, INK, 3 * k)
    for i in range(5):
        t = math.radians(i * 72 - 20); t2 = t + .75
        a.path(f"M{cx:.1f} {cy:.1f}Q{cx + r * .75 * math.cos(t - .15):.1f} {cy + r * .75 * math.sin(t - .15):.1f} {cx + r * .88 * math.cos(t):.1f} {cy + r * .88 * math.sin(t):.1f}A{r * .88:.1f} {r * .88:.1f} 0 0 1 {cx + r * .88 * math.cos(t2):.1f} {cy + r * .88 * math.sin(t2):.1f}Z", INK3)
    a.circle(cx, cy, r * .2, INK)
    for i in range(3): a.circle(cx, cy, r * (.45 + .22 * i), None, INK, 1.2 * k, opacity=".45")
    for i in range(6): a.line([(x + 113 * k, y0 + (20 + 13 * i) * k), (x + 138 * k, y0 + (20 + 13 * i) * k)], INK3, 3 * k)


def air(a, x, y, w, col="#8FA3C4", sw=7, head=13):
    """Moving air: a soft wave with an arrow head on the right."""
    a.path(f"M{x} {y}q{w * .2:.0f} -16 {w * .4:.0f} 0t{w * .4:.0f} 0", None, col, sw); arrow(a, x + w * .86, y + 3, 14, head, col)


def house(kind="desk"):
    """Front of the house taken off, so you can see what does what. Amber is anything that makes, stores or carries energy."""
    a = Art(1600, 1150); g = 1040                               # ground level
    # sun, in the energy colour
    sx, sy, sr = (1408, 128, 54) if kind != "phone" else (262, 214, 46)
    a.circle(sx, sy, sr, AMB)
    for i in range(12):
        t = math.radians(i * 30 + 15); a.line([(sx + sr * 1.33 * math.cos(t), sy + sr * 1.33 * math.sin(t)), (sx + sr * 1.7 * math.cos(t), sy + sr * 1.7 * math.sin(t))], AMB, 6)
    # soft hills and a hedge behind
    a.path("M20 1040Q150 880 330 876T660 870T1080 850T1400 900T1580 1040Z", W1); a.path(f"M1276 {g}v-52q14 -26 38 -20 16 -26 46 -14 24 -22 50 0 30 -12 42 16 26 0 26 28v42Z", W2); a.path(f"M1492 {g}v-26q12 -18 30 -12 20 -14 34 8 14 4 12 30Z", W2)
    # ground, in section
    a.rect(0, g, 1600, 110, W1); a.rect(0, g, 1600, 7, INK)
    for i in range(0, 1600, 46): a.line([(i, g + 44), (i + 18, g + 26)], L1, 3)
    # ---- the shell
    x0, x1 = 400, 1240; T = 20
    a.rect(x0, 462, x1 - x0, g - 462, "#fff")
    rooms = [(420, 732, 752, g, TINT), (742, 902, 752, g, "#FFFAEB"), (912, 1220, 752, g, TINT), (420, 732, 474, 732, "#FFFAEB"), (742, 902, 474, 732, TINT), (912, 1220, 474, 732, "#FFFAEB")]
    for a0, a1, b0, b1, c in rooms: a.rect(a0, b0, a1 - a0, b1 - b0, c)
    # loft
    a.poly([(380, 462), (380, 228), (750, 228), (802, 462)], W2)
    for x in range(420, 770, 58): a.line([(x, 244), (x, 456)], L1, 7)
    a.rect(690, 392, 58, 40, "#fff", INK3, 2.5); a.line([(690, 408), (748, 408)], INK3, 2); a.rect(700, 360, 44, 32, L2, INK3, 2.5)
    x = 404; d = f"M404 454V428"
    while x < 676: d += "q17 -26 34 0"; x += 34
    a.path(d + f"V454Z", WARM, AMB2, 2.5)
    for x in range(404, 676, 34): a.path(f"M{x + 6} 452q11 -20 22 0", None, AMB2, 2, opacity=".6")
    # roof tiles, with the near side cut away on the left
    a.clip("roof", "M748 226L1268 226L1268 458L804 458Z"); a.open(clip_path="url(#roof)"); a.rect(740, 226, 540, 250, INK2)
    for r in range(11):
        y = 226 + r * 23; a.line([(740, y), (1280, y)], INK, 2, opacity=".55")
        for x in range(740 + (r % 2) * 14, 1280, 28): a.line([(x, y), (x, y + 23)], INK, 1.6, opacity=".35")
    a.close(); a.line([(748, 230), (800, 454)], INK, 11); a.rect(368, 218, 912, 14, INK, r=3); a.line([(380, 456), (380, 230)], INK, 10); a.line([(1266, 456), (1266, 230)], INK, 6)
    # chimney
    a.rect(1146, 150, 62, 74, INK2); a.rect(1138, 142, 78, 14, INK); a.rect(1154, 122, 18, 20, INK3); a.rect(1182, 122, 18, 20, INK3)
    # solar panels
    a.grad("glass", [(0, "#2C4270"), (1, "#101B33")], 0, 0, 1, 1)
    for i in range(4):
        for j in range(2):
            x, y = 836 + i * 92, 256 + j * 92; a.rect(x, y, 84, 84, "url(#glass)", AMB, 3.4, r=2)
            for q in (28, 56): a.line([(x + q, y + 3), (x + q, y + 81)], "#6F86B4", 1.6, opacity=".7"); a.line([(x + 3, y + q), (x + 81, y + q)], "#6F86B4", 1.6, opacity=".7")
            a.line([(x + 10, y + 34), (x + 34, y + 10)], "#fff", 3, opacity=".28")
    # sunlight onto the panels
    if kind != "phone":
        for x_, y_, ex, ey in ((1352, 176, 1216, 282), (1378, 196, 1218, 360)): a.line([(x_, y_), (ex, ey)], AMB, 4, stroke_dasharray="4 13")
    # walls and floors, solid where they are cut
    for b in ((x0, 452, T, g - 452), (x1 - T, 452, T, g - 452), (x0, 732, x1 - x0, T), (x0, 454, x1 - x0, T), (x0 - 28, 452, x1 - x0 + 56, 12), (732, 752, 10, 288), (902, 752, 10, 288), (732, 474, 10, 258), (902, 474, 10, 258), (x0 - 6, g, x1 - x0 + 12, 24)): a.rect(*b, INK)
    # windows on the back wall
    for x, y, w, h in ((452, 536, 118, 96), (452, 806, 132, 104), (1016, 552, 80, 62), (1006, 800, 110, 84)):
        a.rect(x, y, w, h, "#CFDAEA", INK, 4); a.line([(x + w / 2, y), (x + w / 2, y + h)], INK, 3); a.line([(x + 14, y + h - 16), (x + w / 2 - 12, y + 18)], "#fff", 5, opacity=".6"); a.rect(x - 7, y + h, w + 14, 7, INK)
    # ---- heat: amber pipes from the pump to the radiators and the cylinder
    P = lambda pts, sw=8: a.line(pts, AMB, sw)
    P([(352, 992), (434, 992), (434, 1024), (940, 1024)]); P([(518, 1024), (518, 1004)]); P([(724, 1024), (724, 716), (860, 716)]); P([(724, 716), (510, 716), (510, 700)]); P([(822, 716), (822, 700)]); P([(860, 716), (1172, 716), (1172, 700)]); P([(940, 1024), (940, 1004)])
    # living room
    radiator(a, 462, 930, 114, 72)
    a.line([(690, 1030), (690, 822)], INK2, 5); a.path("M664 822l12 -40h28l12 40Z", AMB, None); a.rect(676, 1030, 28, 8, INK2)
    a.path("M560 1036v-66q0 -20 20 -20h14v52h70v-34q0 -18 16 -18h0v86Z", INK2); a.path("M594 958q34 -18 70 0v44h-70Z", INK3)
    # person reading
    a.circle(630, 912, 17, "#C98B66"); a.path("M612 912q-4 -26 20 -26 20 0 18 20 -10 -8 -20 -4 -8 2 -18 10Z", INK); a.path("M608 1000v-44q0 -24 23 -24t23 24v44Z", AMB2); a.path("M604 992h56l-6 44h-12l-4 -30h-14l-4 30h-14Z", INK); a.path("M610 966l28 14 24 -14v-16l-24 12 -28 -12Z", "#fff", INK, 2.5)
    a.rect(612, 800, 54, 42, "#fff", INK2, 3); a.path("M618 836l14 -18 10 12 8 -10 12 16Z", L1)
    # hall and stairs
    d = "M750 1038"
    for i in range(9): d += f"v-32h16"
    a.path(d + "V1038Z", INK3); d = "M750 1006"
    for i in range(8): d += "h16v-32"
    a.path(d, None, INK, 4); a.line([(752, 948), (892, 668 + 92)], INK, 5)
    a.circle(786, 836, 18, "#fff", INK, 4); a.path("M775 840a11 11 0 0 1 20 -6", None, AMB, 5)
    # kitchen
    radiator(a, 922, 932, 66, 70); a.rect(1006, 958, 148, 80, "#fff", INK, 3.4); a.rect(1000, 948, 160, 11, INK); a.line([(1056, 962), (1056, 1036)], INK, 2.5); a.line([(1106, 962), (1106, 1036)], INK, 2.5)
    for x in (1046, 1066, 1116): a.line([(x, 976), (x, 992)], INK3, 4)
    a.path("M1022 948v-20q0 -10 12 -10h14q12 0 12 10v20Z", INK2); a.path("M1060 926q12 2 10 12", None, INK2, 4); a.line([(1030, 916), (1050, 916)], INK2, 4); a.path("M1040 908q-7 -9 0 -17t0 -17", None, L1, 4)
    a.path("M1092 948l5 -20h22l5 20Z", AMB2); a.path("M1108 928q-16 -22 -4 -36 10 10 4 36 4 -24 18 -24 0 18 -18 24Z", INK2)
    a.line([(1070, 752), (1070, 778)], INK2, 3); a.path("M1050 792q0 -16 20 -16t20 16Z", INK2)
    # battery and fuse box on the wall
    a.rect(1168, 868, 46, 128, INK, r=7); a.rect(1178, 882, 26, 100, "#0A1224", r=3)
    for i in range(4): a.rect(1181, 960 - i * 24, 20, 18, AMB if i < 3 else "#3A4866", r=2)
    a.rect(1172, 790, 38, 44, "#fff", INK, 3.4, r=3); a.rect(1179, 802, 24, 9, AMB); a.line([(1191, 834), (1191, 868)], AMB, 7)
    # solar cable down the outside wall
    a.line([(1204, 440), (1252, 440), (1252, 812), (1210, 812)], AMB, 7)
    # bedroom
    radiator(a, 456, 646, 110, 56); a.rect(600, 676, 124, 26, "#fff", INK, 3.4, r=4); a.rect(594, 700, 134, 12, INK); a.rect(598, 712, 9, 18, INK); a.rect(716, 712, 9, 18, INK)
    a.path("M600 690v-14q0 -16 18 -16h64q14 0 14 16v14Z", INK2); a.rect(690, 656, 32, 20, "#fff", INK, 3, r=6); a.rect(722, 616, 9, 114, INK)
    # cylinder cupboard
    a.rect(774, 508, 98, 194, "#fff", INK, 3.4, r=0); a.grad("tank", [(0, AMB), (.62, "#FFD873"), (1, "#EAF0F8")]); a.path("M786 560q0 -34 37 -34t37 34v112q0 20 -37 20t-37 -20Z", "url(#tank)", INK, 3.4)
    a.path("M786 574q37 14 74 0", None, INK, 2, opacity=".4"); a.circle(823, 640, 8, "#fff", INK, 3)
    # bathroom
    a.path("M944 652h172q0 48 -34 50h-104q-34 -2 -34 -50Z", "#fff", INK, 3.4); a.rect(938, 644, 184, 11, INK, r=5); a.rect(968, 702, 10, 28, INK); a.rect(1082, 702, 10, 28, INK)
    a.path("M1104 644v-24q0 -12 -14 -12h-10v12", None, INK, 6); a.path("M958 642q12 -20 30 -10 14 -20 34 -4 20 -12 30 14Z", W2, L1, 2.5)
    for i in range(5): a.line([(1150, 560 + i * 34), (1194, 560 + i * 34)], AMB, 8)
    a.line([(1150, 552), (1150, 704)], AMB2, 6); a.line([(1194, 552), (1194, 704)], AMB2, 6)
    # the pump, its slab and the air going in
    a.rect(176, g - 12, 190, 12, INK); pump(a, 196, g - 12)
    for i, y in enumerate((936, 974, 1012)): air(a, 56 + i * 8, y, 118) if kind != "phone" else air(a, 142, y, 46, sw=6, head=10)
    N = [("Solar panels", "about £7,600", (990, 300)), ("Loft insulation", "keeps the heat in", (520, 436)), ("Hot water cylinder", "needs an 80 by 80cm cupboard", (823, 560)), ("Radiators", "some may need to be larger", (512, 672)), ("Heat pump", "£7,500 grant", (250, 958)), ("Home battery", "£5,000 to £8,000", (1192, 930))]
    if kind == "bare": return a, N
    if kind == "phone":
        for i, (x, y) in enumerate(((1008, 344), (540, 392), (823, 606), (512, 674), (256, 966), (1190, 930))): badge(a, x, y, i + 1, 30)
        return a, N
    label(a, 1300, 332, "Solar panels", "about £7,600", 1.0, to=(1190, 392), elbow=(1236, 340)); label(a, 344, 372, "Loft insulation", "keeps the heat in", 1.0, "end", to=(470, 440), elbow=(400, 380))
    label(a, 344, 560, "Radiators", ("some may need", "to be larger"), 1.0, "end", to=(470, 676), elbow=(376, 552)); label(a, 344, 800, "Heat pump", "£7,500 grant", 1.0, "end") if False else None
    label(a, 60, 800, "Heat pump", ("£7,500 grant in", "England and Wales"), 1.0); a.line([(262, 850), (262, 918)], INK, 1.7); a.circle(262, 918, 5, "#fff", INK, 1.7)
    label(a, 1300, 512, "Hot water cylinder", ("needs an 80 by", "80cm cupboard"), 1.0, to=(850, 552), elbow=(1246, 503)); label(a, 1300, 850, "Home battery", "£5,000 to £8,000", 1.0, to=(1192, 900), elbow=(1256, 842))
    return a, N


def heatpump(phone=False):
    """How a heat pump works, in the four steps the guide describes."""
    W, H = (1600, 760) if not phone else (900, 1250); a = Art(W, H)
    if not phone:
        g = 600; a.rect(0, g, W, H - g, W1); a.rect(0, g, W, 6, INK)
        # inside of the house on the right, cut wall in the middle
        a.rect(700, 106, 840, g - 106, TINT); a.rect(676, 96, 24, g - 96 + 26, INK); a.rect(1540, 96, 24, g - 96 + 26, INK); a.rect(652, 84, 936, 24, INK); a.rect(676, g, 888, 26, INK)
        for i, y in enumerate((330, 410, 490)): air(a, 60 + i * 14, y, 190, sw=10, head=19)
        a.rect(292, g - 16, 330, 16, INK); pump(a, 310, g - 16, 1.95)
        # compressor inset
        a.line([(602, 470), (756, 470)], AMB, 13); a.line([(602, 520), (736, 520), (736, 556), (1230, 556)], "#8FA3C4", 13)
        a.grad("tank2", [(0, AMB), (.6, "#FFD873"), (1, "#EAF0F8")]); a.path("M800 300q0 -52 74 -52t74 52v210q0 30 -74 30t-74 -30Z", "url(#tank2)", INK, 4); a.path("M800 322q74 24 148 0", None, INK, 2.4, opacity=".4"); a.circle(874, 420, 13, "#fff", INK, 4)
        a.line([(756, 470), (800, 470)], AMB, 13); a.line([(874, 540), (874, 556)], "#8FA3C4", 13); a.line([(948, 340), (1010, 340), (1010, 520), (1060, 520)], AMB, 13)
        radiator(a, 1060, 380, 190, 140); a.line([(1230, 520), (1230, 556)], "#8FA3C4", 13)
        a.rect(1312, 380, 150, 11, INK); a.path("M1330 391h116l-16 58h-84Z", "#fff", INK, 4); a.path("M1388 380v-46q0 -16 -18 -16h-20v20", None, INK, 9); a.path("M1350 346v22", None, AMB, 7, stroke_dasharray="6 8"); a.path("M948 296H1500V520H1440", None, AMB, 10)
        a.rect(1332, 449, 114, 112, INK2); a.line([(1389, 452), (1389, 558)], INK, 3)
        # electricity
        a.line([(466, 372), (466, 236), (560, 236)], AMB, 8, stroke_dasharray="2 15"); a.path("M590 196l-34 48h24l-10 38 40 -52h-26l12 -34Z", AMB, INK, 3)
        T = [(60, 660, "1. Air goes in", "It draws warmth from the outside", "air, even on a cold day."), (440, 660, "2. Electricity lifts the heat", "A compressor raises it to a", "useful temperature."), (800, 660, "3. A cylinder stores hot water", "It heats a tank, not the tap", "on demand."), (1190, 660, "4. Radiators warm the rooms", "They run cooler than with a boiler,", "so some may need to be larger.")]
        for x, y, b, l1, l2 in T: a.text(x, y, b, 25, B, INK); a.text(x, y + 32, l1, 20, M, INK2); a.text(x, y + 59, l2, 20, M, INK2)
    else:
        g = 520; a.rect(0, g, W, 6, INK); a.rect(0, g + 6, W, 60, W1)
        a.rect(420, 82, 480, g - 82, TINT); a.rect(400, 76, 20, g - 60, INK); a.rect(384, 64, 516, 20, INK)
        for i, y in enumerate((330, 390, 450)): air(a, 16 + i * 6, y, 96, sw=9, head=16)
        a.rect(118, g - 12, 236, 12, INK); pump(a, 128, g - 12, 1.42)
        a.line([(341, 420), (470, 420)], AMB, 12); a.line([(341, 462), (440, 462), (440, 496), (780, 496)], "#8FA3C4", 12)
        a.grad("tank2", [(0, AMB), (.6, "#FFD873"), (1, "#EAF0F8")]); a.path("M470 230q0 -44 60 -44t60 44v196q0 26 -60 26t-60 -26Z", "url(#tank2)", INK, 4); a.circle(530, 330, 11, "#fff", INK, 4); a.line([(530, 452), (530, 496)], "#8FA3C4", 12)
        a.line([(590, 262), (636, 262), (636, 446), (668, 446)], AMB, 12); radiator(a, 668, 320, 176, 126); a.line([(780, 446), (780, 496)], "#8FA3C4", 12)
        a.path("M262 214l-30 42h21l-9 34 36 -46h-23l11 -30Z", AMB, INK, 3); a.line([(236, 300), (236, 336)], AMB, 8, stroke_dasharray="2 14")
        for (x, y), i in zip(((62, 272), (300, 330), (530, 262), (756, 262)), range(1, 5)): badge(a, x, y, i, 27)
        T = [("Air goes in", "It draws warmth from the outside air, even on a cold day."), ("Electricity lifts the heat", "A compressor raises it to a useful temperature."), ("A cylinder stores hot water", "It heats a tank, not the tap on demand."), ("Radiators warm the rooms", "They run cooler than with a boiler, so some may be larger.")]
        for i, (b, l) in enumerate(T):
            y = 662 + i * 150; badge(a, 56, y + 14, i + 1, 27); a.text(108, y + 12, b, 40, B, INK); wrap(a, 108, y + 56, l, 32, M, INK2, 760, 40)
    return a


def wrap(a, x, y, txt, size, font, fill, w, lh):
    L, cur = [], ""
    for t in txt.split():
        if width((cur + " " + t).strip(), size, font) > w: L.append(cur); cur = t
        else: cur = (cur + " " + t).strip()
    for i, l in enumerate(L + [cur]): a.text(x, y + i * lh, l, size, font, fill)
    return y + len(L) * lh


def home(a, x, g, w=230, h=150, roof=92, lit=True, panels=False, door=True, wall="#fff", rf=INK2, line=INK):
    """A plain house seen from the front. x, g is its bottom left corner."""
    a.poly([(x - 18, g - h), (x + 26, g - h - roof), (x + w - 26, g - h - roof), (x + w + 18, g - h)], rf); a.rect(x + w - 74, g - h - roof - 34, 30, 40, rf); a.rect(x + w - 79, g - h - roof - 40, 40, 9, line)
    a.rect(x, g - h, w, h, wall, line, 4); c = WARM if lit else "#CFDAEA"
    for wx in ((x + 22, x + w - 74) if door else (x + 22, x + w / 2 - 26, x + w - 74)):
        a.rect(wx, g - h + 26, 52, 46, c, line, 3.4); a.line([(wx + 26, g - h + 26), (wx + 26, g - h + 72)], line, 2.6)
    if door: a.rect(x + w / 2 - 20, g - 74, 40, 74, AMB2 if line == INK else INK2, line, 3.4); a.circle(x + w / 2 + 11, g - 36, 3, "#fff")
    if panels:
        for i in range(4):
            px = x + 38 + i * (w - 76) / 4; pw = (w - 76) / 4 - 5; a.rect(px, g - h - roof + 20, pw, 50, "#1B2C50", AMB, 3); a.line([(px + pw / 2, g - h - roof + 22), (px + pw / 2, g - h - roof + 68)], "#6F86B4", 1.6); a.line([(px + 2, g - h - roof + 45), (px + pw - 2, g - h - roof + 45)], "#6F86B4", 1.6)


TYPES = [("Air source", "Most houses", "About £12,000, less a £7,500 grant"), ("Ground source", "Homes with land to dig", "About £27,000 with trenches, less a £7,500 grant"), ("Air-to-air", "Flats and homes without radiators", "£3,700 for a three-bed semi, less a £2,500 grant")]


def types(phone=False):
    """The three kinds of heat pump, side by side."""
    PW, PH = 510, 440; W, H = (1600, 600) if not phone else (900, 1920); a = Art(W, H)
    for i, (t, who, cost) in enumerate(TYPES):
        x, y = (25 + i * 520, 20) if not phone else (30, 20 + i * 630); k = 1 if not phone else 840 / PW
        a.open(transform=f"translate({x} {y}) scale({k:.4f})"); g = 300; a.clip(f"c{i}", f"M0 0H{PW}V{PH}H0Z"); a.open(clip_path=f"url(#c{i})"); a.rect(0, 0, PW, PH, W1); a.rect(0, g, PW, PH - g, "#DDE3EC"); a.rect(0, g, PW, 5, INK)
        if i == 0:
            home(a, 210, g, 236, 150); a.rect(56, g - 8, 128, 8, INK); pump(a, 66, g - 8, .72); a.line([(174, g - 34), (210, g - 34)], AMB, 8)
            for j, yy in enumerate((g - 82, g - 54, g - 26)): air(a, 4 + j * 3, yy, 52, sw=5, head=9)
        if i == 1:
            home(a, 240, g, 230, 150); a.path(f"M262 {g}V{g + 46}H60V{g + 72}H420V{g + 98}H60V{g + 122}H446V{g}", None, AMB, 8)
            for q in range(5): a.path(f"M{36 + q * 36} {g}q-6 -16 -10 -22M{36 + q * 36} {g}q2 -20 4 -28M{36 + q * 36} {g}q8 -14 12 -20", None, INK3, 3)
            for q in ((120, 26), (330, 36), (480, 60), (22, 96)): a.ellipse(q[0], g + q[1], 9, 5, L1)
        if i == 2:
            a.rect(120, 40, 300, g - 40, "#fff", INK, 4); a.rect(108, 28, 324, 14, INK)
            for r in range(3):
                for c in range(3):
                    wx, wy = 146 + c * 92, 62 + r * 80; lit = (r, c) == (1, 1); a.rect(wx, wy, 64, 50, WARM if lit or (r + c) % 3 == 0 else "#CFDAEA", INK, 3.4)
                    if lit: a.rect(wx + 9, wy + 7, 46, 12, "#fff", INK, 2.6, r=3); [a.path(f"M{wx + 16 + q * 14} {wy + 24}q-6 8 0 16", None, AMB, 3.6) for q in range(3)]
                    else: a.line([(wx + 32, wy), (wx + 32, wy + 50)], INK, 2.6)
            pump(a, 34, 226, .5); a.rect(28, 224, 92, 6, INK); a.line([(106, 206), (270, 206), (270, 194)], AMB, 6)
        a.close(); a.close(); ty = y + PH * k + 44 * k
        if not phone: a.text(x, ty, t, 34, B, INK); a.text(x, ty + 36, who, 24, M, INK); a.text(x, ty + 70, cost if width(cost, 21, M) < PW else cost, 20.5, M, INK2)
        else: ty = y + 440 * .98; pass
    if phone:
        a = Art(900, 1090); q = types(False)
        for i, (t, who, cost) in enumerate(TYPES):
            y = 20 + i * 356; a.raw(f'<svg x="20" y="{y}" width="386" height="326" viewBox="{25 + i * 520} 20 510 430"><defs>{"".join(q.defs)}</defs>{"".join(q.o)}</svg>')
            a.text(434, y + 58, t, 48, B, INK); z = wrap(a, 434, y + 108, who, 34, M, INK, 440, 42); wrap(a, 434, z + 56, cost, 31, M, INK2, 440, 39)
    return a


def solar(phone=False):
    """Which way a roof should face, on the site's own dial."""
    W, H = (1600, 760) if not phone else (900, 1160); a = Art(W, H); cx, cy, R = (500, 372, 300) if not phone else (450, 400, 300)
    def seg(a0, a1, r0, r1, col):
        p = lambda r, d: (cx + r * math.sin(math.radians(d)), cy - r * math.cos(math.radians(d))); (x1, y1), (x2, y2), (x3, y3), (x4, y4) = p(r1, a0), p(r1, a1), p(r0, a1), p(r0, a0)
        a.path(f"M{x1:.1f} {y1:.1f}A{r1} {r1} 0 0 1 {x2:.1f} {y2:.1f}L{x3:.1f} {y3:.1f}A{r0} {r0} 0 0 0 {x4:.1f} {y4:.1f}Z", col)
    a.circle(cx, cy, R + 26, W1)
    for d0, col in ((-45, L1), (45, "#FFD873"), (135, AMB), (225, "#FFD873")): seg(d0 + 1.4, d0 + 88.6, R - 74, R, col)
    for d in range(0, 360, 15):
        r0 = R + 8; r1 = R + (22 if d % 45 == 0 else 15); q = math.radians(d); a.line([(cx + r0 * math.sin(q), cy - r0 * math.cos(q)), (cx + r1 * math.sin(q), cy - r1 * math.cos(q))], INK, 3 if d % 45 == 0 else 1.8)
    for d, t in ((0, "N"), (90, "E"), (180, "S"), (270, "W")): q = math.radians(d); a.text(cx + (R - 37) * math.sin(q), cy - (R - 37) * math.cos(q) + 16, t, 44, X, INK, "middle")
    # house from above, panels on the south side
    a.rect(cx - 118, cy - 86, 236, 172, INK2, INK, 5); a.rect(cx - 118, cy - 86, 236, 84, INK3); a.line([(cx - 122, cy), (cx + 122, cy)], INK, 7); a.rect(cx + 62, cy - 50, 30, 30, INK)
    for i in range(5):
        for j in range(1): px = cx - 104 + i * 42; a.rect(px, cy + 14, 38, 60, "#1B2C50", AMB, 3.4); a.line([(px + 19, cy + 16), (px + 19, cy + 72)], "#6F86B4", 1.6); a.line([(px + 2, cy + 34), (px + 36, cy + 34)], "#6F86B4", 1.6); a.line([(px + 2, cy + 54), (px + 36, cy + 54)], "#6F86B4", 1.6)
    K = [(AMB, "South", "Ideal, if there's no shade."), ("#FFD873", "East or west", "Works, with about 15 to 20% less energy."), (L1, "North", "Not recommended.")]
    if not phone:
        for i, (c, t, l) in enumerate(K): y = 210 + i * 128; a.rect(960, y - 42, 56, 56, c); a.text(1044, y - 8, t, 38, B, INK); a.text(1044, y + 28, l, 26, M, INK2)
        a.text(960, 622, "A flat roof works too, on tilted frames.", 26, M, INK2)
    else:
        for i, (c, t, l) in enumerate(K): y = 826 + i * 112; a.rect(40, y - 42, 60, 60, c); a.text(128, y - 6, t, 42, B, INK); a.text(128, y + 36, l, 32, M, INK2)
    return a


def battery(phone=False):
    """What a battery does over a day."""
    N = [("Midday", "Panels run the house and fill the battery."), ("Evening", "The battery runs the house after dark."), ("Night", "On a night tariff, it refills at the cheap rate.")]; SK = ["#EAF1FA", "#FFE3A1", INK]
    W, H = (1600, 580) if not phone else (900, 1090); a = Art(W, H)
    def panel(i):
        b = Art(510, 430); g = 372; sky = SK[i]; nt = i == 2; b.rect(0, 0, 510, 430, sky); b.rect(0, g, 510, 58, "#DDE3EC" if not nt else "#0A1224"); b.rect(0, g, 510, 5, INK if not nt else "#6A7387")
        if i == 0: b.circle(84, 78, 36, AMB); [b.line([(84 + 50 * math.cos(math.radians(q)), 78 + 50 * math.sin(math.radians(q))), (84 + 62 * math.cos(math.radians(q)), 78 + 62 * math.sin(math.radians(q)))], AMB, 5) for q in range(0, 360, 30)]; b.line([(130, 100), (196, 142)], AMB, 4, stroke_dasharray="4 11")
        if i == 1: b.circle(70, g, 54, AMB); b.rect(0, g, 510, 58, "#DDE3EC"); b.rect(0, g, 510, 5, INK)
        if i == 2: b.path("M96 48a40 40 0 1 0 34 62a34 34 0 0 1 -34 -62Z", WARM); [b.circle(x, y, 2.6, "#fff") for x, y in ((190, 40), (260, 74), (330, 34), (420, 66), (470, 120), (30, 150), (160, 110))]
        home(b, 150, g, 230, 150, panels=True, lit=i != 0, line=INK if not nt else "#0A1224", wall="#fff" if not nt else "#C3CBD6", rf=INK2 if not nt else "#2A3756")
        b.rect(412, g - 112, 58, 104, INK if not nt else "#fff", "#fff" if nt else None, 3, r=7); b.rect(422, g - 100, 38, 80, "#0A1224" if not nt else INK, r=3); lv = (3, 2, 2)[i]
        for q in range(4): b.rect(426, g - 40 - q * 19, 30, 14, AMB if q < (4 if i == 0 else lv) else "#3A4866", r=2)
        b.line([(382, g - 40), (412, g - 40)], AMB, 8)
        if i == 0: arrow(b, 398, g - 40, 0, 13, AMB2); b.line([(330, g - 170), (441, g - 170), (441, g - 116)], AMB, 6); arrow(b, 441, g - 128, 90, 12, AMB)
        if i == 1: arrow(b, 398, g - 40, 180, 13, AMB2)
        if i == 2: b.line([(510, g - 150), (441, g - 150), (441, g - 116)], AMB, 6); arrow(b, 441, g - 128, 90, 12, AMB)
        return b
    for i, (t, l) in enumerate(N):
        p = panel(i); body = "".join(p.o)
        if not phone:
            x = 25 + i * 520; a.raw(f'<svg x="{x}" y="20" width="510" height="430" viewBox="0 0 510 430">{body}</svg>'); a.text(x, 498, t, 34, B, INK); wrap(a, x, 534, l, 23, M, INK2, 500, 30)
        else:
            y = 20 + i * 356; a.raw(f'<svg x="20" y="{y}" width="386" height="326" viewBox="0 0 510 430">{body}</svg>'); a.text(434, y + 104, t, 48, B, INK); wrap(a, 434, y + 154, l, 34, M, INK2, 440, 43)
    return a


GRANTS = [(9000, "Air or ground source, replacing oil or LPG", "No mains gas at the home. Until 31 March 2027"), (7500, "Air or ground source heat pump", "Replacing a gas boiler or electric heating"), (5000, "Biomass boiler", "Rural homes off the gas grid"), (2500, "Air-to-air heat pump", "Flats and small homes without radiators")]


def grants(phone=False):
    W, H = (1600, 640) if not phone else (900, 1130); a = Art(W, H); y = 34
    for i, (v, t, l) in enumerate(GRANTS):
        c = AMB if i == 0 else INK
        if not phone:
            w = v / 9000 * 640; a.rect(30, y, 640, 112, W2); a.rect(30, y, w, 112, c); a.text(56, y + 74, f"£{v:,}", 54 if v > 3000 else 38, X, INK if i == 0 else "#fff"); a.text(712, y + 50, t, 34, B, INK); a.text(712, y + 88, l, 25, M, INK2); y += 146
        else:
            w = v / 9000 * 840; a.rect(30, y, 840, 104, W2); a.rect(30, y, w, 104, c); a.text(54, y + 71, f"£{v:,}", 56 if v > 3000 else 50, X, INK if i == 0 else "#fff"); a.text(30, y + 158, t, 38, B, INK); a.text(30, y + 202, l, 32, M, INK2); y += 272
    return a


def epc(phone=False):
    """The seven bands, with the one every rental needs."""
    W, H = (1600, 690) if not phone else (900, 960); a = Art(W, H); q = "ABCDEFG"; rh, y0 = (84, 30) if not phone else (106, 20)
    for i, b in enumerate(q):
        y = y0 + i * (rh + 6); w = (300 + i * 74) if not phone else (260 + i * 66); ok = i <= 2; c = AMB if i == 2 else "#FFD873" if ok else L1
        a.path(f"M30 {y}h{w}l{rh / 2:.0f} {rh / 2:.0f}l-{rh / 2:.0f} {rh / 2:.0f}h-{w}Z", c); a.text(58, y + rh * .7, b, rh * .62, X, INK)
        if i == 2: a.line([(30 + w + rh / 2 + 14, y + rh / 2), ((960 if not phone else 560), y + rh / 2)], INK, 3, stroke_dasharray="3 9") if not phone else None
    if not phone: a.text(986, y0 + 2 * (rh + 6) + 40, "Every rental needs C or better", 40, B, INK); a.text(986, y0 + 2 * (rh + 6) + 80, "for every tenancy, by 1 October 2030", 28, M, INK2)
    else: a.text(30, 874, "Every rental needs C or better", 46, B, INK); a.text(30, 922, "for every tenancy, by 1 October 2030", 34, M, INK2)
    return a


PLUG = [("800W at most", "Only one kit for each home."), ("Straight into a socket", "No extension lead, no adaptor."), ("Your home uses it first", "The grid makes up any difference."), ("Spare goes to the grid", "You're not normally paid for it.")]


def plugin(phone=False):
    """A plug-in solar kit in the garden, the socket it goes into and what it runs."""
    W, H = (1600, 600) if not phone else (900, 1010); a = Art(W, H); k = 1 if not phone else 900 / 1080; g = 500
    a.open(transform=f"scale({k:.4f})"); a.clip("pl", "M0 0H1080V600H0Z"); a.open(clip_path="url(#pl)"); a.rect(0, 0, 1080, 600, W1); a.rect(0, g, 1080, 100, "#DDE3EC"); a.rect(0, g, 1080, 5, INK)
    a.circle(92, 96, 44, AMB); [a.line([(92 + 60 * math.cos(math.radians(q)), 96 + 60 * math.sin(math.radians(q))), (92 + 76 * math.cos(math.radians(q)), 96 + 76 * math.sin(math.radians(q)))], AMB, 6) for q in range(0, 360, 30)]
    for i in range(2):                                      # two panels leaning back on a frame
        x, y0, y1, d = 168 + i * 150, g - 22, g - 262, 34; a.line([(x + 118, y1 + 30), (x + 176, g)], INK3, 7); a.line([(x + 8, y0), (x + 8, g)], INK, 8); a.line([(x + 128, y0), (x + 128, g)], INK, 8)
        q = lambda u, v: (x + 136 * u + d * v, y0 + (y1 - y0) * v)
        a.poly([q(0, 0), q(1, 0), q(1, 1), q(0, 1)], "#1B2C50"); [a.line([q(u / 3, 0), q(u / 3, 1)], "#6F86B4", 1.8) for u in (1, 2)]; [a.line([q(0, v / 6), q(1, v / 6)], "#6F86B4", 1.8) for v in range(1, 6)]; a.line([q(0, 0), q(1, 0), q(1, 1), q(0, 1)], AMB, 5, close=True)
    a.rect(160, g - 8, 330, 10, INK, r=3); a.rect(196, g - 24, 54, 18, INK2, r=4); a.rect(388, g - 24, 54, 18, INK2, r=4)
    a.path(f"M470 {g - 30}C520 {g - 30} 520 {g + 34} 566 {g + 34}H610Q640 {g + 34} 640 {g + 4}V{g - 66}", None, AMB, 9)
    a.line([(1026, g), (1026, 176)], INK2, 11); a.line([(990, 200), (1062, 200)], INK2, 9); a.path("M930 176Q970 214 996 200", None, INK2, 4); a.path("M1056 200Q1080 212 1100 196", None, INK2, 4)
    a.poly([(650, 236), (716, 118), (900, 118), (966, 236)], INK2); a.rect(842, 74, 34, 60, INK2); a.rect(836, 66, 46, 11, INK); a.rect(674, 236, 268, g - 236, "#fff", INK, 5)
    a.rect(622, g - 108, 40, 44, "#fff", INK, 4, r=6); a.rect(638, g - 96, 8, 12, INK); a.rect(631, g - 80, 7, 8, INK); a.rect(646, g - 80, 7, 8, INK)
    a.rect(698, g - 144, 66, 144, W2, INK, 4, r=4); a.line([(698, g - 92), (764, g - 92)], INK, 3.4); a.line([(752, g - 130), (752, g - 106)], INK, 5); a.line([(752, g - 80), (752, g - 48)], INK, 5)
    a.rect(794, g - 150, 124, 74, INK, r=5); a.rect(801, g - 143, 110, 60, WARM); a.line([(856, g - 76), (856, g - 52)], INK, 7); a.rect(786, g - 52, 140, 52, W2, INK, 4); a.line([(856, g - 52), (856, g)], INK, 3)
    a.line([(806, 238), (806, 262)], INK, 4); a.poly([(780, 288), (832, 288), (818, 262), (794, 262)], AMB); a.rect(872, g - 74, 40, 22, INK, r=3); a.line([(880, g - 74), (874, g - 60)], INK, 1)
    for (bx, by), t in zip(((196, g - 292), (640, g - 142), (882, 312), (984, 150)), "1234"): badge(a, bx, by, t, 26)
    a.close(); a.close()
    for i, (t, l) in enumerate(PLUG):
        if not phone: y = 92 + i * 134; badge(a, 1146, y + 6, i + 1, 24); a.text(1192, y, t, 33, B, INK); a.text(1192, y + 36, l, 21.5, M, INK2)
        else: y = 580 + i * 112; badge(a, 58, y + 6, i + 1, 30); a.text(112, y, t, 42, B, INK); a.text(112, y + 44, l, 32, M, INK2)
    return a


def deadline(phone=False):
    """What has to be done by 31 March 2027 for the £9,000 grant, and what can come later."""
    if phone:
        a = Art(900, 1120); S5 = [("January", "Surveys and three quotes", "Installers certified by MCS", 0), ("Mid February", "Choose one", "The grant is already off the price", 0), ("First week of March", "The application goes in", "Reply to Ofgem within 14 days", 1), ("31 March", "Last day for the £9,000", "And for fitting it free of VAT", 2), ("Then", "The work, if it isn't done", "3 months for air source, 6 for ground", 0)]
        a.line([(74, 70), (74, 1010)], L1, 8)
        for i, (d, t, l, c) in enumerate(S5):
            y = 70 + i * 218; a.circle(74, y, 32 if c else 24, AMB if c else INK, "#fff", 6); a.text(140, y - 8, d, 32, M, INK2); a.text(140, y + 42, t, 44, B, INK); a.text(140, y + 88, l, 33, M, INK2)
        return a
    a = Art(1600, 600); X0, DW = 50, 1500 / 273; at = lambda m, d: X0 + DW * ((0, 31, 59, 90, 120, 151, 181, 212, 243)[m - 1] + d - 1)
    for i, m in enumerate(("Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep")):
        x = at(i + 1, 1); w = (at(i + 2, 1) if i < 8 else 1550) - x; a.rect(x, 132, w, 418, W1 if i % 2 == 0 else "#fff"); a.text(x + 10, 120, m, 27, B, INK if i < 3 else INK2)
    x = at(3, 31) + DW
    def bar(x0, x1, y, t, tx=None): a.rect(x0, y, x1 - x0, 58, INK, r=4); a.text(tx or x0 + 16, y + 38, t, 25, B, "#fff")
    bar(at(1, 4), at(2, 15), 156, "Surveys, quotes"); a.rect(at(3, 1), 156, at(3, 8) - at(3, 1), 58, AMB, r=4); a.text(at(3, 8) + 12, 194, "Apply", 26, B, INK)
    a.rect(at(3, 8), 236, at(3, 22) - at(3, 8), 58, "#FFD873", r=4); a.text(at(3, 8) - 14, 274, "Reply to Ofgem in 14 days", 26, B, INK, "end")
    bar(at(3, 24), at(6, 24), 340, "Air source: 3 months to fit it", x + 20); bar(at(3, 24), at(9, 24), 426, "Ground source: 6 months to fit it", x + 20)
    a.line([(x, 30), (x, 550)], AMB2, 6); a.text(x + 20, 58, "31 March: last day to apply for the £9,000", 34, X, INK)
    a.text(x + 20, 194, "Fit it by 31 March as well and there's no VAT.", 26, B, INK); a.text(x + 20, 232, "From April it's 5%.", 25, M, INK2)
    a.text(X0, 586, "The months run from the day the voucher is issued. This example has it issued on 24 March.", 23, M, INK2)
    return a


def oilprice(phone=False):
    """The official heating oil price each month, against the prices at which a heat pump costs the same to run."""
    import running_costs as R
    K = [k for k in sorted(R.OIL) if not phone or k >= "2024"]; V = [R.OIL[k] for k in K]
    a = Art(1600, 660) if not phone else Art(900, 800); x0, x1, y0, y1 = (92, 1176, 570, 74) if not phone else (74, 872, 706, 96); f = 1 if not phone else 1.3
    X_ = lambda i: x0 + (x1 - x0) * (i + .5) / len(K); Y = lambda p: y0 - (y0 - y1) * p / 120
    a.text(x0 - 68 if not phone else 10, 36 if not phone else 40, "Heating oil, pence a litre", 28 * f, B, INK)
    for g in (0, 40, 80, 120): a.line([(x0, Y(g)), (x1, Y(g))], L2, 2); a.text(x0 - 14, Y(g) + 9, str(g), 25 * f, M, INK3, "end")
    for y in sorted({k[:4] for k in K}):
        i = K.index(y + "-01"); xa = x0 + (x1 - x0) * i / len(K); xb = x0 + (x1 - x0) * (i + 12) / len(K); a.line([(xa, y0), (xa, y0 + 12)], L1, 2); a.text((xa + xb) / 2, y0 + 42 * (1 if not phone else 1.2), y, 26 * f, M, INK2, "middle")
    for e in R.EFF:                                             # the level prices: an amber line each, named at the end
        p = R.level(e); a.line([(x0, Y(p)), (x1, Y(p))], AMB, 5)
        if not phone: a.text(x1 + 18, Y(p) + 9, f"{p:.0f}p", 27, X, INK); a.text(x1 + 18 + width(f"{p:.0f}p", 27, X) + 12, Y(p) + 9, f"if it makes {e:g}" + (" units of heat" if e == 4 else ""), 25, M, INK2)
        else: a.text(x0 + 8, Y(p) - 11, f"{p:.0f}p", 34, X, INK, halo="#fff", hw=6); a.text(x0 + 8 + width(f"{p:.0f}p", 34, X) + 12, Y(p) - 11, f"if it makes {e:g}" + (" units of heat" if e == 4 else ""), 31, M, INK2, halo="#fff", hw=6)
    if not phone:
        for i, t in enumerate(("A heat pump and a", "modern oil boiler", "cost the same at")): a.text(x1 + 18, 34 + i * 30, t, 25, B if i < 3 else M, INK)
    pts = [(X_(i), Y(v)) for i, v in enumerate(V)]; a.line(pts, "#fff", 11); a.line(pts, INK, 5.5 if not phone else 7)
    hi, lo = max(range(len(V)), key=V.__getitem__), K.index("2026-02")
    for i, t, dy, an in ((hi, "October", -20, "end"), (lo, "February", 44 * f, "middle"), (len(V) - 1, "December", 74 * f, "end")):
        cx, cy = pts[i]; v = f"{V[i]:.0f}p"
        if i == len(V) - 1: a.line([(cx, cy), (cx, cy + dy - 26 * f)], INK3, 2)
        a.circle(cx, cy, 9 * f, INK, "#fff", 3)
        if i == hi: a.text(cx + 8, cy + dy, f"{v}, {t}", 26 * f, B, INK, an, halo="#fff", hw=7)
        else: a.text(cx + (4 if an == "end" else 0), cy + dy, v, 26 * f, B, INK, an, halo="#fff", hw=7); a.text(cx + (4 if an == "end" else 0), cy + dy + 28 * f, t, 24 * f, M, INK2, an, halo="#fff", hw=7)
    return a


def tariffday(phone=False):
    """What a unit costs hour by hour on each heat pump tariff, average of the 14 regions."""
    import tariffs as R
    a = Art(1600, 670) if not phone else Art(900, 930); x0, x1, y0, y1 = (96, 1330, 590, 96) if not phone else (78, 880, 690, 120); f = 1 if not phone else 1.3
    X_ = lambda h: x0 + (x1 - x0) * h / 24; Y = lambda p: y0 - (y0 - y1) * p / 60; BL = "#4C76B8"
    a.rect(X_(16), y1 - 8, X_(19) - X_(16), y0 - y1 + 8, TINT)
    a.text(x0 - 72 if not phone else 10, 40 if not phone else 42, "Pence a unit, hour by hour", 28 * f, B, INK)
    for g in (0, 20, 40, 60): a.line([(x0, Y(g)), (x1, Y(g))], L2, 2); a.text(x0 - 14, Y(g) + 9, str(g), 25 * f, M, INK3, "end")
    for h, n in ((0, "midnight"), (4, "4am"), (7, "7am"), (10, "10am"), (13, "1pm"), (16, "4pm"), (19, "7pm"), (22, "10pm")):
        if phone and h in (7, 10, 19): continue
        a.line([(X_(h), y0), (X_(h), y0 + 12)], L1, 2); a.text(X_(h) if h else x0 - (0 if not phone else 20), y0 + 42 * (1 if not phone else 1.15), n if h or not phone else "12am", 25 * f, M, INK2, "middle" if h else "start")
    price = lambda k, h: R.rate(k, 0) if h in R.T[k]["hours"] else R.rate(k, 2) if 16 <= h < 19 else R.rate(k, 1)
    def step(k, col, w, off=0):
        pts = []
        for h in range(24):
            y = Y(price(k, h)) + off; pts += [(X_(h), y), (X_(h + 1), y)]
        a.line(pts, "#fff", w + 5); a.line(pts, col, w)
    step("edf", BL, 5 * f, 9 * f); step("cosy", AMB, 6 * f); step("eon", INK, 7 * f)
    names = (("cosy", AMB, "Cosy Octopus, fixed"), ("eon", INK, "E.ON Next Pumped"), ("edf", BL, "EDF Heat Pump Tracker"))
    if not phone:
        for i, (k, col, n) in enumerate(names):
            yy = 200 + i * 120; a.line([(1366, yy - 9), (1406, yy - 9)], col, 9); w = n.split(" "); one = " ".join(w[:2]); two = " ".join(w[2:])
            a.text(1366, yy + 28, one, 25, B, INK); a.text(1366, yy + 58, two, 25, B if k != "cosy" else M, INK)
    else:
        for i, (k, col, n) in enumerate(names):
            yy = 815 + i * 47; a.line([(78, yy - 11), (124, yy - 11)], col, 10); a.text(142, yy, n, 32, B, INK)
    for k, h, dy, an in (("cosy", 17.5, -16, "middle"), ("eon", 17.5, 40 * f, "middle"), ("cosy", 5.5, 38 * f, "middle"), ("eon", 1.2, -16, "start"), ("eon", 10, 38 * f, "middle"), ("cosy", 10, -16, "middle")):
        a.text(X_(h), Y(price(k, int(h))) + dy, f"{price(k, int(h)):.0f}p", 27 * f, X, INK, an, halo="#fff" if not 16 <= h < 19 else TINT, hw=6)
    return a


def card(title, sub, crop, src=None):
    """A share picture: a few words beside a close-up of one of the drawings. crop is the x, y and width of the part to show."""
    a = Art(1200, 675); b = src() if src else house("bare")[0]; x, y, w = crop
    a.raw(f'<svg x="560" y="0" width="640" height="675" viewBox="{x} {y} {w} {w * 675 / 640:.1f}" preserveAspectRatio="xMidYMid slice"><rect x="-900" y="-900" width="4000" height="4000" fill="#fff"/><defs>{"".join(b.defs)}</defs>{"".join(b.o)}</svg>')
    a.rect(0, 0, 560, 675, INK); a.rect(554, 0, 8, 675, AMB); L = title.split("|"); size = min([60] + [60 * 470 / max(width(l, 60, X), 1) for l in L]); y = 130
    for l in L: a.text(48, y, l, size, X, "#fff"); y += size * 1.13
    y += 8
    for l in sub.split("|"): a.text(48, y, l, 29, M, L1); y += 40
    a.text(48, 622, "wattwell.co.uk", 28, B, AMB)
    return a


FULL = (380, 108, 900)
PAGES = {   # page: (file name, drawing, share words, share close-up, description, caption, where it goes)
    "/": ("home-energy-house", None, ("Heat pumps,|solar and home|batteries", "Grants and costs, with|the official figures", FULL, None), "Cutaway drawing of a house showing where a heat pump, solar panels, home battery, hot water cylinder, radiators and loft insulation go", "", "hero"),
    "/guides/home-energy-jargon": ("home-energy-system-diagram", house, ("The words on|your quote,|explained", "What goes where in a|home with a heat pump,|solar and a battery", (720, 440, 540), None), "Labelled cutaway of a house: solar panels, loft insulation, hot water cylinder, radiators, heat pump and home battery, with typical costs", "What goes where. Amber shows anything that makes, stores or carries energy. Costs are the Energy Saving Trust's typical figures.", "top"),
    "/guides/heat-pumps": ("how-a-heat-pump-works", heatpump, ("How a heat|pump works", "In four steps", (272, 116, 480), heatpump), "Diagram of how an air source heat pump works: outside air goes in, electricity raises the heat, a cylinder stores hot water and radiators warm the rooms", "How an air source heat pump heats a home. Amber is heat going in, blue is cooler water coming back.", "top"),
    "/guides/which-heat-pump": ("types-of-heat-pump", types, ("Air source,|ground source|or air-to-air?", "Which heat pump is|right for your home", (616, 20, 408), types), "Drawing comparing three types of heat pump: air source beside a house, ground source with pipes buried in the garden, and air-to-air in a flat", "The three types. Typical costs from the Energy Saving Trust, and the grant in England and Wales.", "top"),
    "/guides/solar-panels": ("best-roof-direction-for-solar-panels", solar, ("Are solar panels|worth it for|your home?", "What they cost, save|and need from a roof", (160, 20, 680), solar), "Compass showing which way a roof should face for solar panels: south is ideal, east or west gives about 15 to 20% less, north is not recommended", "Which way your roof faces matters most. Figures from the Energy Saving Trust.", "top"),
    "/guides/home-batteries": ("how-a-home-battery-works", battery, ("Is a home|battery|worth it?", "What it does, and when|it pays for itself", (640, 20, 408), battery), "Three drawings of a house over a day: at midday solar panels fill the battery, in the evening the battery runs the house, at night it refills at a cheap rate", "What a battery does over a day. It only pays if it has cheap power to fill up with.", "top"),
    "/guides/boiler-upgrade-scheme": ("boiler-upgrade-scheme-grant-amounts", grants, ("The Boiler|Upgrade|Scheme", "Which grant can|you get?", (30, 24, 560), grants), "Chart of Boiler Upgrade Scheme grants: £9,000 replacing oil or LPG until 31 March 2027, £7,500 for air or ground source, £5,000 for biomass, £2,500 for air-to-air", "The four grants in England and Wales. Each home can have one.", "top"),
    "/guides/plug-in-solar": ("plug-in-solar-panels", plugin, ("Plug-in solar:|the rules and|the cost", "From about £450.|No installer needed", (120, 170, 560), plugin), "Drawing of a plug-in solar kit: two panels on a frame in the garden, a cable to an outdoor socket, and a house running its fridge, TV and lights", "How a plug-in kit works. Amber is the power on its way in.", "top"),
    "/guides/9000-heat-pump-grant-oil-lpg": ("9000-heat-pump-grant-deadline", deadline, ("£9,000 off a|heat pump for|oil homes", "Apply by|31 March 2027", (120, 740, 460), None), "Timeline for the £9,000 heat pump grant: quotes in January, application in the first week of March, reply to Ofgem within 14 days, last day 31 March 2027, then three or six months to fit it", "The deadline is for the application. The work can follow.", "top"),
    "/guides/heat-pump-vs-oil-boiler-running-costs": ("heating-oil-price-2021-to-2026", oilprice, ("Heat pump|or oil|boiler?", "Which costs less to run|at January 2027 prices", (-14, -76, 928), lambda: oilprice(True)), "Chart of the UK heating oil price each month from 2021 to 2026, from 35p a litre in January 2021 to 111p in October 2026 and 79p in December, with lines at 76p, 87p and 108p where a heat pump costs the same to run", "Above an amber line, that heat pump costs less to run than a modern oil boiler at January 2027's electricity price. Oil prices from GOV.UK.", "top"),
    "/guides/heat-pump-tariffs": ("heat-pump-tariffs-hour-by-hour", tariffday, ("Which heat|pump tariff is|cheapest?", "January 2027 prices,|region by region", (-6, 40, 900), lambda: tariffday(True)), "Chart of what a unit of electricity costs hour by hour in January 2027: E.ON Next Pumped is 19p overnight, 26p by day and 46p from 4pm to 7pm, Cosy Octopus is 16p in its cheap hours, 33p otherwise and 50p from 4pm to 7pm, EDF is 23p or 33p with no peak", "The shaded hours are 4pm to 7pm. Averages of the 14 regions, from the suppliers’ own price lists.", "here"),
    "/guides/": ("home-energy-guides", None, ("Home energy|guides", "Grants, heat pumps, solar,|batteries and bills", FULL, None)),
    "/landlords": ("epc-c-rental-homes-2030", epc, ("Getting a|rental ready|for 2030", "EPC C for every tenancy|by 1 October 2030", (20, 10, 640), epc), "The seven EPC bands from A to G, with C marked as the lowest a rental home can have from 1 October 2030", "", "epc"),
    "/quotes": ("installer-quotes", None, ("Quotes from|installers|we've checked", "Heat pumps, solar|and home batteries", (900, 440, 400), None)), "/about": ("about-wattwell", None, ("An honest|guide to|home energy", "How we check what|we tell you", FULL, None)),
    "/for-installers": ("for-installers", None, ("For heat pump,|solar and battery|installers", "List your business", (150, 760, 420), None)), "/privacy": ("privacy", None, ("Privacy|notice", "", FULL, None)),
    "/right-now": ("grants-right-now", None, ("Grants, deals|and deadlines|right now", "For homes in England|and Wales", (780, 90, 560), None)), "/guides/energy-price-cap-january-2027": ("january-2027-price-cap", None, ("The January|2027 price cap", "And what it means for|your heating", (400, 740, 350), None)),
    "/guides/household-energy-payment": ("household-energy-payment", None, ("The £100|Household|Energy Payment", "Who gets it, and how|it's paid", (400, 460, 350), None)), "/guides/vat-on-solar-and-heat-pumps-2027": ("vat-on-solar-and-heat-pumps", None, ("0% VAT ends|31 March 2027", "Solar panels, batteries|and heat pumps", (810, 150, 480), None)),
    "/home-energy-events": ("home-energy-events", None, ("Eco open homes|and home|energy events", "See a real one before|you decide", FULL, None)), "/heat-pump-grant-checker": ("heat-pump-grant-checker", None, ("Which heat|pump grant|can you get?", "Check in a minute", (120, 740, 460), None)),
    "/boiler-upgrade-scheme-statistics": ("boiler-upgrade-scheme-statistics", None, ("Boiler Upgrade|Scheme|statistics", "Official figures for|England and Wales", (30, 24, 560), grants)),
}


if __name__ == "__main__":
    p = os.path.join(ROOT, "data/pictures.json"); man = json.load(open(p, encoding="utf-8")) if os.path.exists(p) else {}
    for u, v in PAGES.items():
        if sys.argv[1:] and u not in sys.argv[1:]: continue      # python3 tools/drawings.py /guides/plug-in-solar draws just that page
        key, fn, sh = v[:3]; e = {"kind": "drawing", "share": f"assets/share/{key}.jpg"}
        save(card(*sh).image(1200), os.path.join(SITE, e["share"]), 86)
        if len(v) > 3:
            e.update(alt=v[3], cap=v[4], at=v[5]); d, f = f"assets/drawings/{key}.webp", f"assets/drawings/{key}-phone.webp"
            if u == "/": save(house("phone")[0].image(1300, (140, 96, 1330, 1090)), os.path.join(SITE, d), 86); e["desk"] = d; e["key"] = [[a_, b_, h_] for (a_, b_, _), h_ in zip(house("phone")[1], ("/guides/solar-panels", "", "/guides/which-heat-pump", "/guides/heat-pumps", "/guides/boiler-upgrade-scheme", "/guides/home-batteries"))]
            else:
                r = fn(); r = r[0] if isinstance(r, tuple) else r; save(r.image(1600), os.path.join(SITE, d), 86)
                q = fn(True) if fn is not house else None
                if q: save(q.image(900), os.path.join(SITE, f), 86); e["phone"] = f
                else: save(house("phone")[0].image(1000, (140, 96, 1330, 1090)), os.path.join(SITE, f), 86); e["phone"] = f; e["key"] = [[a_, b_, ""] for a_, b_, _ in house("phone")[1]]
                e["desk"] = d
        man[u] = e
    json.dump(man, open(p, "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"), sort_keys=True); print(len(man), "pages in data/pictures.json")
