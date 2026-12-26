"""The drawn scenes. Shared parts are in art.py."""

from art import *

HERO = [2, 0, 2, 0, 1, 0, 0, 0, 1]
ALMOST = [2, 1, 2, 0, 2, 0, 1, 0, 1]  # one move before the win that the 2024 code missed
SKIN = ("#8d5a3a", "#e6b48f", "#6b412a", "#e9bd9c", "#b97a50")


def svg(cls, box, body, more=""):
    return f'<svg class="{cls}" viewBox="{box}" aria-hidden="true"{more}>{body}</svg>'


def crowd_left():
    return (
        person(388, 930, 340, BLUE, "#2b1a12", SKIN[0], INK, hat="#efe3cf")
        + person(290, 936, 318, YEL, "#4a2413", SKIN[1], RED, skirt=True)
        + balloon(196, 664, 258, 836, RED, 30)
        + person(236, 940, 206, DEEP, "#1b1310", SKIN[2], "#6b3b2a", arm="up")
    )


def hero_wide():
    """2240 units wide, so big screens see more fair instead of a cut-off picture."""
    ground = 838
    o = f'<rect x="-400" width="2240" height="960" fill="{MINT}"/>'
    o += (
        coaster(-30, 470, ground, 430)
        + wheel(1240, 500, 285, ground)
        + wheel(-250, 640, 150, ground)
    )
    o += coaster(1540, 1840, ground, 300)
    o += (
        cloud(330, 40, 0.9)
        + cloud(1000, 86, 0.72)
        + cloud(40, 60, 0.5)
        + cloud(-300, 130, 0.8)
        + cloud(1600, 150, 0.9)
    )
    o += f'<rect x="-400" y="{ground}" width="2240" height="130" fill="{WHITE}"/><path d="M456 912H1010L1220 960H330z" fill="url(#dotsI)"/>'
    o += tent(-90, ground + 4, 300, 250) + tent(1262, ground + 4, 270, 225, BLUE)
    o += tent(-370, ground + 4, 230, 190, DEEP) + tent(1590, ground + 4, 240, 200)
    o += flags(-10, 20, 476, 96, 60, 9) + flags(972, 90, 1450, 16, 60, 9)
    o += flags(-420, 60, -10, 20, 60, 8) + flags(1450, 16, 1860, 60, 60, 8)
    o += crowd_left()
    o += person(1080, 934, 330, "#8a4b2c", "#4a3527", SKIN[3], INK, hat=INK)
    o += person(1176, 938, 306, RED, "#141010", SKIN[4], BLUE, skirt=True, bag=YEL)
    return svg("scene wide", "-400 0 2240 960", o)


def hero_slim():
    back = wheel(330, 250, 170, 520) + coaster(-60, 190, 520, 240) + flags(-10, 6, 72, 44, 14, 2)
    back += (
        flags(330, 40, 400, 4, 14, 2)
        + f'<rect y="520" width="390" height="90" fill="{WHITE}"/><path d="M40 566H372L400 600H0z" fill="url(#dotsI)"/>'
    )
    front = person(26, 584, 186, BLUE, "#2b1a12", SKIN[0], INK, hat="#efe3cf")
    front += person(370, 588, 176, RED, "#141010", SKIN[4], BLUE, skirt=True)
    return svg("scene slim", "0 0 390 600", back), svg("scene slim front", "0 0 390 600", front)


def shrink():
    dots = f'stroke="{INK}" stroke-width="3" stroke-dasharray="3 12" stroke-linecap="round"'
    line = f'stroke="{INK}" stroke-width="5" fill="none" stroke-linecap="round" stroke-linejoin="round"'
    o = f'<path class="sight" d="M182 24L782 461" {dots}/><ellipse cx="210" cy="604" rx="220" ry="15" fill="url(#dotsI)"/>'
    o += f'<g class="m3">{machine([2, 1, 2, 0, 1, 0, 0, 2, 1], 3)}</g><g class="m2">{machine([2, 1, 2, 0, 1, 0, 0, 0, 0], 7)}</g>'
    o += f'<g class="m1">{machine([2, 0, 0, 0, 1, 0, 0, 0, 0], 2)}</g>'
    o += person(440, 606, 248, DEEP, "#2b1a12", SKIN[0], INK, hat=WHITE)
    o += f'<path class="arrow" d="M812 448Q838 400 878 392M862 380L880 392L866 408" {line}/>'
    return svg("shrink", "0 0 890 640", o)


WON = "BRRRRRBR"  # the eight results on the 2024 scoreboard: blue is a win for us


def _wave(width, y, height, amp, colour, half):
    d = f"M0 {y + height}V{y}"
    for i in range(0, width + 1, half * 2):
        d += f"Q{i + half / 2:g} {y - amp} {i + half} {y}T{i + half * 2} {y}"
    return f'<path d="{d}V{y + height}z" fill="{colour}"/>'


def ducks():
    hat = {"B": BLUE, "R": RED}
    one = lambda x, y, c, s, i: f'<g class="duck" style="--i:{i}">{duck(x, y, hat[c], s)}</g>'
    o = _wave(1440, 150, 60, 14, "#4a7bea", 30)
    o += "".join(one(150 + i * 163, 158 if i % 2 else 146, c, 1.22, i) for i, c in enumerate(WON))
    o += (
        _wave(1440, 172, 130, 14, "#3768e0", 30)
        + _wave(1440, 222, 80, 14, BLUE, 30)
        + _wave(1440, 262, 40, 14, "#1a49ba", 30)
    )
    wide = svg("ducks wide", "0 0 1440 300", o, ' preserveAspectRatio="xMidYMax slice"')
    o = '<rect y="100" width="390" height="230" fill="#3768e0"/>' + _wave(
        390, 92, 60, 9, "#4a7bea", 20
    )
    o += "".join(one(52 + i * 94, 92, WON[i], 0.74, i) for i in range(4)) + _wave(
        390, 108, 60, 9, "#3768e0", 20
    )
    o += "".join(one(52 + i * 94, 222, WON[4 + i], 0.74, 4 + i) for i in range(4))
    o += _wave(390, 238, 80, 9, BLUE, 20) + _wave(390, 284, 46, 9, "#1a49ba", 20)
    return wide + svg("ducks slim", "0 0 390 330", o)


def wall(cls, columns, lost=368, total=521):
    """One bulb for each possible game against the hard level."""
    p, rows = 26, -(-total // columns)
    dots = lambda a, b, dx=0: "".join(
        f"M{i % columns * p + 13 - dx} {i // columns * p + 13 - dx}h0" for i in range(a, b)
    )
    path = lambda d, w, c, k="": (
        f'<path{k} d="{d}" stroke="{c}" stroke-width="{w}" stroke-linecap="round"/>'
    )
    o = path(dots(0, total), 17.6, "#24433f")
    o += f'<g class="on">{path(dots(0, lost), 17.6, R)}{path(dots(lost, total), 17.6, "#fff3b8")}{path(dots(0, total, 2.5), 4.6, "#fff")}</g>'
    return svg(cls, f"0 0 {columns * p} {rows * p}", o)


def _tray(x, y, scale):
    ticket = lambda n, dx, dy, r, t, c: (
        f'<g class="tk t{n}"><g transform="translate({dx} {dy}) rotate({r})"><path d="M0 0H150V18a9 9 0 0 0 0 18V54H0V36a9 9 0 0 0 0 -18z" fill="#fff" stroke="{INK}" stroke-width="3"/>'
        f'<text x="75" y="36" text-anchor="middle" font-family="Bungee" font-size="21" fill="{c}">{t}</text></g></g>'
    )
    o = f'<g transform="translate({x} {y}) scale({scale})">' + ticket(1, 44, -38, 4, "Won", BLUE)
    o += ticket(2, 24, -84, -5, "Lost", RED) + ticket(3, 42, -140, 6, "Draw", DEEP)
    return (
        o
        + f'<path d="M8 12H212L196 104H24z" fill="{YEL}"/><path d="M0 0H220V20H0z" fill="{INK}"/><text class="count" x="110" y="68" text-anchor="middle" font-family="Bungee" font-size="22" fill="{INK}">3 waiting</text></g>'
    )


def _plug_head(transform):
    return f'<g transform="{transform}"><rect x="-17" y="-34" width="34" height="50" rx="7" fill="{RED}"/><rect x="-11" y="-52" width="22" height="20" fill="#cfdcd8" stroke="{INK}" stroke-width="3"/><path d="M-5 -51v9M0 -51v9M5 -51v9" stroke="{INK}" stroke-width="2"/></g>'


def _cloud_sign(transform, tx, y1, y2, size):
    shape = "M20 60a26 26 0 0 1 4-51a34 34 0 0 1 62-8a28 28 0 0 1 46 16a22 22 0 0 1 2 43z"
    text = f'text-anchor="middle" font-family="Bungee" font-size="{size}" fill="#fff"'
    return f'<g transform="{transform}"><path d="{shape}" transform="translate(4 5)" fill="{INK}"/><path d="{shape}" fill="{BLUE}"/></g><text x="{tx}" y="{y1}" {text}>ONLINE</text><text x="{tx}" y="{y2}" {text}>SCOREBOARD</text>'


def plug():
    cable = lambda d, w: (
        f'<path d="{d}" fill="none" stroke="{INK}" stroke-width="{w}" stroke-linecap="round"/>'
    )
    sparks = lambda d, w: (
        f'<path class="sparks" d="{d}" stroke="{RED}" stroke-width="{w}" stroke-linecap="round"/>'
    )
    board = [1, 2, 0, 0, 1, 0, 2, 0, 1]
    o = '<ellipse cx="190" cy="492" rx="200" ry="14" fill="url(#dotsI)"/><ellipse cx="990" cy="494" rx="90" ry="9" fill="url(#dotsI)"/>'
    o += '<path d="M990 190V494" stroke="#8a4b2c" stroke-width="24"/><path d="M997 190V494" stroke="#6b3820" stroke-width="9"/>'
    o += f'<rect x="944" y="286" width="92" height="76" rx="9" fill="#fff" stroke="{INK}" stroke-width="5"/><path d="M968 306h44v24h-12v12h-20v-12h-12z" fill="{INK}"/><circle class="lamp" cx="990" cy="266" r="8" stroke="{INK}" stroke-width="4"/>'
    o += f'<g transform="translate(20 22) scale(.525)">{machine(board, None, "YOU WIN")}</g>'
    o += _tray(344, 384, 1) + _cloud_sign("translate(790 52) scale(2.62)", 990, 136, 174, 35)
    o += f'<g class="out">{cable("M330 470C420 522 600 512 690 494S790 460 806 414", 11)}{_plug_head("translate(812 390) rotate(24)")}{sparks("M858 312l17 -13M868 338l22 -2M840 296l6 -20", 6)}</g>'
    o += f'<g class="in-">{cable("M330 470C430 530 700 510 780 480S820 324 876 324", 11)}{_plug_head("translate(892 324) rotate(90)")}</g>'
    wide = svg("plug wide", "0 0 1240 520", o)

    o = '<ellipse cx="90" cy="484" rx="95" ry="8" fill="url(#dotsI)"/><ellipse cx="262" cy="484" rx="60" ry="7" fill="url(#dotsI)"/>'
    o += '<path d="M256 90V482" stroke="#8a4b2c" stroke-width="16"/><path d="M261 90V482" stroke="#6b3820" stroke-width="6"/>'
    o += f'<rect x="225" y="158" width="62" height="52" rx="7" fill="#fff" stroke="{INK}" stroke-width="4"/><path d="M241 171h30v17h-8v8h-14v-8h-8z" fill="{INK}"/><circle class="lamp" cx="256" cy="142" r="6" stroke="{INK}" stroke-width="3"/>'
    o += f'<g transform="translate(-22 168) scale(.35)">{machine(board, None, "YOU WIN")}</g>'
    o += f'<g class="out">{cable("M186 474C205 498 330 496 322 420S262 350 268 300", 8)}{_plug_head("translate(270 278) rotate(8) scale(.8)")}{sparks("M250 224l-7 -10M292 224l7 -10", 5)}</g>'
    o += f'<g class="in-">{cable("M186 474C205 498 330 496 330 420S256 330 256 266", 8)}{_plug_head("translate(256 250) scale(.8)")}</g>'
    o += _tray(198, 384, 0.56) + _cloud_sign("translate(132 42) scale(1.3)", 230, 84, 105, 19)
    return wide + svg("plug slim", "0 0 350 500", o)


def signpost():
    signs = [
        (RED, "Connecting hardware", 1, -3),
        (BLUE, "Finding hidden bugs", -1, 2),
        (DEEP, "Handling lost Wi-Fi", 1, 1.5),
        (YEL, "Testing in Python", -1, -2),
    ]
    o = f'<ellipse cx="280" cy="622" rx="150" ry="13" fill="url(#dotsI)"/><rect x="266" y="30" width="28" height="592" fill="#8a4b2c"/><rect x="284" y="30" width="10" height="592" fill="#6b3820"/><circle cx="280" cy="24" r="22" fill="{YEL}"/>'
    for i, (colour, text, way, turn) in enumerate(signs):
        shape = (
            "M-240 -42H200L250 0L200 42H-240z" if way > 0 else "M240 -42H-200L-250 0L-200 42H240z"
        )
        o += f'<g transform="translate(280 {112 + i * 118}) rotate({turn})"><path d="{shape}" fill="{INK}" transform="translate(5 7)"/><path d="{shape}" fill="{colour}"/><circle cx="-8" cy="-28" r="4" fill="{INK}" opacity=".6"/><circle cx="8" cy="28" r="4" fill="{INK}" opacity=".6"/><text x="{-16 * way}" y="10" text-anchor="middle" font-family="Bungee" font-size="28" fill="{INK if colour == YEL else "#fff"}">{text}</text></g>'
    return svg("post", "0 0 560 640", o)


def goodbye():
    return svg(
        "bye",
        "0 0 560 330",
        tent(190, 318, 330, 250, BLUE)
        + balloon(70, 92, 104, 196, YEL, 24)
        + person(84, 322, 170, DEEP, "#1b1310", SKIN[2], INK, arm="up")
        + person(160, 324, 262, YEL, "#4a2413", SKIN[1], INK, skirt=True),
    )
