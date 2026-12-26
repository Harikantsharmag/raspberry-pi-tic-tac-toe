"""Drawing helpers for the fairground page. Every picture is plain SVG."""

import math

INK = "#14302e"
RED = "#d4351f"
DARK = "#a52615"
MINT = "#bfe6d8"
MINT2 = "#a6d8c6"
DEEP = "#0f6b5c"
YEL = "#ffc52e"
WHITE = "#ffffff"
BLUE = "#1f55d6"
G, B, R, Y = "#23d15a", "#3f7bff", "#ff4a36", "#ffdf3d"


def lights(b, cur=None):
    out = [None] * 64
    for i in range(8):
        for l in (2, 5):
            out[l * 8 + i] = G
            out[i * 8 + l] = G
    for s, v in enumerate(b):
        t, l = s // 3 * 3, s % 3 * 3
        for r in (0, 1):
            for c in (0, 1):
                k = (t + r) * 8 + l + c
                if v == 1 and r == c:
                    out[k] = B
                elif v == 2 and r != c:
                    out[k] = R
                elif s == cur:
                    out[k] = Y
    return out


def bulb_symbols():
    p, r = 48, 19.2
    o = ""
    for n, c in (("bg", G), ("bb", B), ("br", R), ("by", Y)):
        o += f'<g id="{n}"><circle r="{p * 0.62:.1f}" fill="{c}" opacity=".28"/><circle r="{r}" fill="{c}"/><circle cx="-5.4" cy="-5.8" r="5.8" fill="#fff" opacity=".85"/></g>'
    return (
        o
        + f'<g id="b0"><circle r="{r}" fill="#24433f"/><path d="M-10.6 -3.8a11.5 11.5 0 0 1 9.6 -8" stroke="#4d706a" stroke-width="2.4" fill="none" stroke-linecap="round"/></g>'
    )


NAME = {None: "b0", G: "bg", B: "bb", R: "br", Y: "by"}


def bulbs(b, cur=None):
    """64 lights on a 48-unit pitch, starting at 0,0"""
    return "".join(
        f'<use href="#{NAME[c]}" x="{i % 8 * 48 + 24}" y="{i // 8 * 48 + 24}"/>'
        for i, c in enumerate(lights(b, cur))
    )


def board(b, cls=""):
    return f'<svg class="{cls}" viewBox="0 0 430 430" aria-hidden="true"><rect width="430" height="430" rx="12" fill="{WHITE}"/><rect x="11" y="11" width="408" height="408" rx="6" fill="{INK}"/><rect class="row" x="20" y="308" width="390" height="102" rx="19" fill="#5b5413" stroke="{Y}" stroke-width="5"/><g class="lights" transform="translate(23 23)">{bulbs(b)}</g></svg>'


def arcbulbs(cx, cy, rx, ry, n, r):
    o = ""
    for i in range(n):
        a = math.pi * (1 - i / (n - 1))
        x, y = cx + rx * math.cos(a), cy - ry * math.sin(a)
        o += f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r * 1.7}" fill="{Y}" opacity=".3"/><circle cx="{x:.1f}" cy="{y:.1f}" r="{r}" fill="#fff3b8"/>'
    return o


def machine_body():
    """everything but the lights and the message"""
    btn = ""
    cx, cy, k = 300, 752, 46
    for dx, dy, rot in ((0, -1, 0), (1, 0, 90), (0, 1, 180), (-1, 0, 270)):
        x, y = cx + dx * 54, cy + dy * 54
        btn += f'<g transform="translate({x} {y})"><rect x="-{k / 2}" y="-{k / 2 - 4}" width="{k}" height="{k}" rx="9" fill="#9fb4ae"/><rect x="-{k / 2}" y="-{k / 2}" width="{k}" height="{k}" rx="9" fill="#fff"/><path transform="rotate({rot})" d="M0 -10L10 8H-10z" fill="{INK}"/></g>'
    btn += f'<circle cx="{cx}" cy="{cy + 4}" r="25" fill="#b98a10"/><circle cx="{cx}" cy="{cy}" r="25" fill="{YEL}"/>'
    vents = "".join(
        f'<rect x="{x}" y="{y}" width="74" height="9" rx="4.5" fill="{DARK}"/>'
        for x in (92, 434)
        for y in (712, 732, 752, 772, 792)
    )
    rivets = "".join(
        f'<circle cx="{x}" cy="{y}" r="5" fill="{DARK}"/>'
        for x in (78, 522)
        for y in (172, 600, 672, 846)
    )
    return f'''<rect x="64" y="868" width="560" height="30" fill="{INK}"/><path d="M540 152L596 122V868H540z" fill="{DARK}"/><path d="M60 152L116 122H596L540 152z" fill="#f2705c"/>
{"".join(f'<path d="M{60 + k * 4} {152 - k * 2.15}A240 144 0 0 1 {540 + k * 4} {152 - k * 2.15}z" fill="{DARK}"/>' for k in range(9, 0, -1))}<path d="M60 152A240 144 0 0 1 540 152z" fill="{WHITE}"/><path d="M72 152A228 133 0 0 1 528 152z" fill="{INK}"/>{arcbulbs(300, 148, 212, 119, 19, 5.5)}
<text x="300" y="86" text-anchor="middle" font-family="Bungee" font-size="30" fill="{Y}">BEAT THE</text><text x="300" y="138" text-anchor="middle" font-family="Bungee" font-size="55" fill="#fff">MACHINE</text>
<rect x="60" y="152" width="480" height="718" fill="{RED}"/><rect x="60" y="152" width="480" height="8" fill="{WHITE}"/>
<rect x="60" y="152" width="480" height="718" fill="url(#dotsR)"/>{rivets}
<rect x="90" y="180" width="420" height="420" rx="12" fill="{WHITE}"/><rect x="100" y="190" width="400" height="400" rx="6" fill="{INK}"/>
<rect x="90" y="616" width="420" height="44" rx="6" fill="{INK}"/>
{vents}<rect x="60" y="676" width="480" height="6" fill="{WHITE}"/><rect x="60" y="850" width="480" height="20" fill="{WHITE}"/>{btn}'''


def machine(b, cur=None, msg="YOUR TURN", live=False):
    a, c = (' id="lights"', ' id="msg"') if live else ("", "")
    return f'<use href="#body"/><g{a} transform="translate(108 198)">{bulbs(b, cur)}</g><text{c} x="300" y="648" text-anchor="middle" font-family="Bungee" font-size="27" fill="{Y}">{msg}</text>'


DEFS = f'''<svg width="0" height="0" class="defs" aria-hidden="true"><defs>
<pattern id="dotsR" width="9" height="9" patternUnits="userSpaceOnUse" patternTransform="rotate(45)"><circle cx="4.5" cy="4.5" r="1.5" fill="{DARK}" opacity=".5"/></pattern>
<pattern id="dotsI" width="9" height="9" patternUnits="userSpaceOnUse" patternTransform="rotate(45)"><circle cx="4.5" cy="4.5" r="2.7" fill="{INK}" opacity=".32"/></pattern>
<pattern id="dotsW" width="10" height="10" patternUnits="userSpaceOnUse" patternTransform="rotate(45)"><circle cx="5" cy="5" r="2.2" fill="#fff" opacity=".55"/></pattern>{bulb_symbols()}<g id="body">{machine_body()}</g></defs></svg>'''


def person(x, y, h, coat, hair, skin, legs=INK, hat=None, skirt=False, arm="down", bag=None):
    """someone seen from behind, feet at (x,y), 100 units tall before scaling"""
    k = h / 100
    o = f'<g transform="translate({x} {y}) scale({k:.3f})"><ellipse cx="0" cy="0" rx="20" ry="2.6" fill="{INK}" opacity=".28"/>'
    if skirt:
        o += f'<path d="M-6 -22L-6.5 -2M6 -22L6.5 -2" stroke="{skin}" stroke-width="4.4"/><path d="M-10 -2.5h7v2.5h-7zM3 -2.5h7v2.5h-7z" fill="{legs}"/>'
    else:
        o += f'<path d="M-10 -44H10L9 -2H2L0 -38L-2 -2H-9z" fill="{legs}"/><path d="M-11 -3h9v3h-9zM2 -3h9v3h-9z" fill="#0b1d1c"/>'
    if arm == "up":
        o += f'<path d="M11 -73Q20 -84 17 -99" stroke="{coat}" stroke-width="6.5" fill="none" stroke-linecap="round"/><circle cx="17" cy="-101" r="3.3" fill="{skin}"/>'
    else:
        o += f'<path d="M12 -72Q18 -58 15 -45" stroke="{coat}" stroke-width="6.5" fill="none" stroke-linecap="round"/><circle cx="14.6" cy="-42" r="3.2" fill="{skin}"/>'
    o += f'<path d="M-12 -72Q-18 -58 -15 -45" stroke="{coat}" stroke-width="6.5" fill="none" stroke-linecap="round"/><circle cx="-14.6" cy="-42" r="3.2" fill="{skin}"/>'
    o += (
        f'<path d="M-13 -74Q0 -80 13 -74L11 -52L20 -20Q0 -15 -20 -20L-11 -52z" fill="{coat}"/><path d="M-11 -53H11" stroke="{INK}" stroke-width="2" opacity=".5"/>'
        if skirt
        else f'<path d="M-14 -73Q0 -80 14 -73L12.5 -38Q0 -35 -12.5 -38z" fill="{coat}"/><path d="M0 -50V-37" stroke="{INK}" stroke-width="1" opacity=".4"/>'
    )
    o += f'<rect x="-3.6" y="-81" width="7.2" height="7" fill="{skin}"/><ellipse cx="0" cy="-88" rx="8" ry="9" fill="{hair}"/><circle cx="-8" cy="-86.5" r="1.9" fill="{skin}"/><circle cx="8" cy="-86.5" r="1.9" fill="{skin}"/>'
    if skirt:
        o += f'<path d="M-8.4 -90Q-10 -78 -7 -76Q0 -73 7 -76Q10 -78 8.4 -90z" fill="{hair}"/>'
    if hat:
        o += f'<ellipse cx="0" cy="-91.5" rx="14" ry="3" fill="{hat}"/><path d="M-8 -92Q-9 -103 0 -102Q9 -103 8 -92z" fill="{hat}"/><path d="M-8.2 -94.5H8.2V-92H-8.2z" fill="{INK}"/>'
    if bag:
        o += f'<path d="M-15 -42V-36" stroke="{INK}" stroke-width="1"/><rect x="-21" y="-36" width="12" height="10" rx="1.5" fill="{bag}"/>'
    return o + "</g>"


def balloon(x, y, x2, y2, c, r=26):
    return f'<path d="M{x} {y + r * 1.2}Q{x + 18} {(y + y2) / 2} {x2} {y2}" stroke="{INK}" stroke-width="1.6" fill="none"/><path d="M{x} {y + r * 1.12}l-5 8h10z" fill="{c}"/><ellipse cx="{x}" cy="{y}" rx="{r}" ry="{r * 1.18}" fill="{c}"/><path d="M{x - r * 0.5} {y - r * 0.3}Q{x - r * 0.45} {y - r * 0.75} {x - r * 0.05} {y - r * 0.82}" stroke="#fff" stroke-width="4" fill="none" stroke-linecap="round" opacity=".7"/>'


def tent(x, y, w, h, c=RED, n=8):
    o = ""
    ey = y - h * 0.52
    for i in range(n):
        a, b2 = x + w * i / n, x + w * (i + 1) / n
        ins = w * 0.05
        f = c if i % 2 == 0 else WHITE
        a2, b3 = x + ins + (w - 2 * ins) * i / n, x + ins + (w - 2 * ins) * (i + 1) / n
        o += f'<path d="M{a2:.1f} {ey}H{b3:.1f}V{y}H{a2:.1f}z" fill="{f}"/><path d="M{x + w / 2} {y - h}Q{(x + w / 2 + a) / 2 + (a - x - w / 2) * 0.02:.1f} {ey - h * 0.16:.1f} {a:.1f} {ey}A{w / n / 2:.1f} {w / n / 2.2:.1f} 0 0 0 {b2:.1f} {ey}Q{(x + w / 2 + b2) / 2:.1f} {ey - h * 0.16:.1f} {x + w / 2} {y - h}z" fill="{f}"/>'
    o += f'<path d="M{x + w * 0.05} {ey + w / n / 2.4}H{x + w * 0.95}V{ey + w / n / 2.4 + 12}H{x + w * 0.05}z" fill="{INK}" opacity=".14"/>'
    return (
        o
        + f'<path d="M{x + w / 2} {y - h}v-{h * 0.17}" stroke="{INK}" stroke-width="4"/><path d="M{x + w / 2} {y - h * 1.17}l{h * 0.16} {h * 0.045}l-{h * 0.16} {h * 0.045}z" fill="{BLUE}"/>'
    )


def wheel(cx, cy, r, ground, c=MINT2, n=12):
    o = f'<g stroke="{c}" fill="none" stroke-width="7"><circle cx="{cx}" cy="{cy}" r="{r}"/><circle cx="{cx}" cy="{cy}" r="{r * 0.86}" stroke-width="4"/>'
    for i in range(n):
        a = 2 * math.pi * i / n
        o += f'<path d="M{cx} {cy}L{cx + r * math.cos(a):.1f} {cy + r * math.sin(a):.1f}" stroke-width="4"/>'
    o += f'<path d="M{cx} {cy}L{cx - r * 0.55} {ground}M{cx} {cy}L{cx + r * 0.55} {ground}" stroke-width="11"/></g><circle cx="{cx}" cy="{cy}" r="{r * 0.09}" fill="{c}"/>'
    for i in range(n):
        a = 2 * math.pi * i / n
        x, y = cx + r * math.cos(a), cy + r * math.sin(a)
        w = r * 0.13
        o += f'<path d="M{x - w:.1f} {y + 4:.1f}H{x + w:.1f}Q{x + w:.1f} {y + w * 1.5:.1f} {x:.1f} {y + w * 1.6:.1f}Q{x - w:.1f} {y + w * 1.5:.1f} {x - w:.1f} {y + 4:.1f}z" fill="{c}"/>'
    return o


def coaster(x0, x1, y, h, c=MINT2):
    pts = []
    n = 60
    for i in range(n + 1):
        t = i / n
        pts.append(
            (
                x0 + (x1 - x0) * t,
                y - h * (0.38 + 0.32 * math.cos(t * 9.2) * (1 - 0.35 * t) + 0.22 * (1 - t)),
            )
        )
    d = "M" + "L".join(f"{a:.1f} {b:.1f}" for a, b in pts)
    o = f'<path d="{d}" fill="none" stroke="{c}" stroke-width="9"/>'
    for i in range(0, n + 1, 3):
        o += f'<path d="M{pts[i][0]:.1f} {pts[i][1]:.1f}V{y}" stroke="{c}" stroke-width="4"/>'
    for i in range(0, n - 2, 3):
        o += f'<path d="M{pts[i][0]:.1f} {pts[i][1] + 30:.1f}L{pts[i + 3][0]:.1f} {y}M{pts[i + 3][0]:.1f} {pts[i + 3][1] + 30:.1f}L{pts[i][0]:.1f} {y}" stroke="{c}" stroke-width="2"/>'
    return o


def flags(x0, y0, x1, y1, sag, n, cols=(RED, WHITE, BLUE, YEL)):
    q = lambda t: (
        (1 - t) ** 2 * x0 + 2 * t * (1 - t) * (x0 + x1) / 2 + t * t * x1,
        (1 - t) ** 2 * y0 + 2 * t * (1 - t) * ((y0 + y1) / 2 + sag) + t * t * y1,
    )
    o = f'<path d="M{x0} {y0}Q{(x0 + x1) / 2} {(y0 + y1) / 2 + sag} {x1} {y1}" fill="none" stroke="{INK}" stroke-width="2"/>'
    for i in range(n):
        a, b = q((i + 0.14) / n), q((i + 0.86) / n)
        m = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2 + 26)
        o += f'<path d="M{a[0]:.1f} {a[1]:.1f}L{b[0]:.1f} {b[1]:.1f}L{m[0]:.1f} {m[1]:.1f}z" fill="{cols[i % len(cols)]}"/>'
    return o


def cloud(x, y, s, c=WHITE):
    return f'<path transform="translate({x} {y}) scale({s})" d="M20 60a26 26 0 0 1 4-51a34 34 0 0 1 62-8a28 28 0 0 1 46 16a22 22 0 0 1 2 43z" fill="{c}"/>'


def duck(x, y, c, s=1):
    return f'''<g transform="translate({x} {y}) scale({s})"><path d="M-46 -6Q-62 -16 -60 -34Q-44 -26 -28 -28Q-10 -32 2 -26Q8 -30 6 -42A20 20 0 1 1 42 -44Q42 -34 38 -28Q50 -14 44 4Q40 22 0 22Q-38 22 -46 -6z" fill="{YEL}"/><path d="M40 -52q18 2 20 9q-10 6 -21 2z" fill="#f08a1d"/><circle cx="28" cy="-52" r="3.4" fill="{INK}"/><path d="M-26 -10Q-8 -24 14 -12Q8 8 -10 6Q-22 4 -26 -10z" fill="#f0a818"/><path d="M4 -62Q22 -84 42 -62z" fill="{c}"/><path d="M0 -62H50" stroke="{c}" stroke-width="6" stroke-linecap="round"/></g>'''
