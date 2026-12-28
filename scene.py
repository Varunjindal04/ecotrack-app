"""Draws the EcoTrack background: a road through mustard fields, as SVG.

The same landscape is used on every page. The time of day, the vehicle on the
road and the haze in the air change with the page and the user's answers.
"""

import base64
import random

SKIES = {
    # name: (sky top, sky at the horizon, far hills, near hills, field, sun)
    "dawn": ("#8FC3D4", "#F6E3C5", "#8DB3B0", "#5E968A", "#E2B53A", "#FFF3D0"),
    "noon": ("#6FB4D6", "#DDF0F2", "#86B5AE", "#4F8F7F", "#EDC141", "#FFFBE6"),
    "dusk": ("#1D3150", "#E58F6B", "#4A5A78", "#2C4257", "#8C7440", "#FFD9A0"),
}


def _tree(x, y, size, colour):
    return (
        f'<rect x="{x - 4 * size}" y="{y - 60 * size}" width="{8 * size}" '
        f'height="{60 * size}" fill="#5A4636"/>'
        f'<ellipse cx="{x}" cy="{y - 88 * size}" rx="{44 * size}" ry="{40 * size}" fill="{colour}"/>'
        f'<ellipse cx="{x + 26 * size}" cy="{y - 70 * size}" rx="{30 * size}" ry="{25 * size}" fill="{colour}"/>'
    )


def _pylon(x, base, height):
    top = base - height
    arms = "".join(
        f"M{x - w} {top + d}H{x + w}" for w, d in ((26, 30), (36, 62), (26, 94))
    )
    return (
        f'<path d="M{x - 24} {base}L{x - 5} {top + 20}L{x} {top}L{x + 5} {top + 20}'
        f"L{x + 24} {base}M{x - 19} {base - 50}L{x + 13} {base - 100}"
        f'M{x + 19} {base - 50}L{x - 13} {base - 100}{arms}"/>'
    )


def _wires(points):
    path = ""
    for (x1, base1, h1), (x2, base2, h2) in zip(points, points[1:]):
        for offset, drop in ((26, 30), (36, 62), (26, 94)):
            y1, y2 = base1 - h1 + drop, base2 - h2 + drop
            path += (
                f"M{x1 + offset} {y1}Q{(x1 + x2) / 2} "
                f"{max(y1, y2) + 34} {x2 - offset} {y2}"
            )
    return f'<path d="{path}" stroke-width="1.5"/>'


def _wheel(x, y, r):
    return (
        f'<circle cx="{x}" cy="{y}" r="{r}" fill="#1E2A2E"/>'
        f'<circle cx="{x}" cy="{y}" r="{r * 0.45}" fill="#C9D3D2"/>'
    )


def _vehicle(kind):
    """Side view with the wheels resting on y = 0."""
    if kind == "Car":
        return (
            '<path d="M-92 -22Q-94 -48 -70 -52L-44 -56L-22 -84Q-18 -88 -10 -88H32'
            'Q40 -88 46 -82L66 -56Q92 -52 94 -36V-20H-92Z" fill="#C6452F"/>'
            '<path d="M-32 -57L-14 -79H4V-57ZM12 -79H31L49 -57H12Z" fill="#D9ECEF"/>'
            + _wheel(-54, -17, 17) + _wheel(54, -17, 17)
        )
    if kind == "Public Transport":
        windows = "".join(
            f'<rect x="{x}" y="-122" width="36" height="36" rx="3" fill="#D9ECEF"/>'
            for x in (-128, -84, -40, 4, 48)
        )
        return (
            '<rect x="-142" y="-140" width="290" height="122" rx="12" fill="#2C7A4B"/>'
            '<rect x="-142" y="-74" width="290" height="12" fill="#F4F1E4"/>'
            '<rect x="98" y="-122" width="40" height="92" rx="3" fill="#D9ECEF"/>'
            + windows + _wheel(-84, -20, 20) + _wheel(70, -20, 20)
        )
    if kind == "Bike":
        return (
            '<path d="M-42 -18L-20 -48H18L42 -18M18 -48L28 -74H14" fill="none" '
            'stroke="#1E2A2E" stroke-width="6" stroke-linejoin="round"/>'
            '<path d="M-46 -54H0L22 -62L20 -38H-18Z" fill="#C6452F"/>'
            '<path d="M-20 -56L-14 -98Q0 -106 8 -94L30 -76" fill="none" '
            'stroke="#24507A" stroke-width="15" stroke-linecap="round" stroke-linejoin="round"/>'
            '<path d="M-18 -56L8 -50L4 -22" fill="none" stroke="#33424A" stroke-width="11" '
            'stroke-linecap="round" stroke-linejoin="round"/>'
            '<circle cx="2" cy="-114" r="16" fill="#C6452F"/><path d="M6 -120H18V-111H6Z" fill="#1E2A2E"/>'
            + _wheel(-42, -18, 18) + _wheel(42, -18, 18)
        )
    if kind == "Walking":
        return (
            '<path d="M0 -52L-15 -26L-24 -2M0 -52L15 -28L20 -2" fill="none" stroke="#33424A" '
            'stroke-width="11" stroke-linecap="round" stroke-linejoin="round"/>'
            '<path d="M0 -58V-92" stroke="#24507A" stroke-width="22" stroke-linecap="round"/>'
            '<path d="M0 -92L-17 -66M0 -92L19 -70" fill="none" stroke="#24507A" '
            'stroke-width="8" stroke-linecap="round"/>'
            '<circle cx="2" cy="-120" r="13" fill="#7A5138"/>'
        )
    return ""


def landscape(time="dawn", vehicle=None, haze=0.0):
    """Return the landscape as an SVG string.

    haze runs from 0 (clear air) to 1 (thick smog).
    """
    top, horizon, far, near, field, sun = SKIES[time]
    dusk = time == "dusk"
    leaf = "#1F3A3A" if dusk else "#2F6B4F"
    rng = random.Random(7)  # fixed seed, so the flowers never move

    flowers = "".join(
        f'<circle cx="{rng.randint(0, 1600)}" cy="{y:.0f}" r="{1.5 + (y - 590) / 45:.1f}"/>'
        for y in (rng.uniform(596, 716) for _ in range(420))
    )
    rows = "".join(
        f"M{800 + i * 34} 585L{800 + i * 150} 722" for i in range(-24, 25)
    )
    pylons = [(820, 590, 190), (1120, 592, 230), (1470, 596, 280), (1900, 600, 330)]
    window = "#FFD873" if dusk else "#5B7F8C"
    wall = "#7C6A6A" if dusk else "#F2E6D2"
    grass = "".join(
        f"M{x} 900l{rng.randint(-8, 8)} -{rng.randint(22, 58)}"
        for x in range(0, 1600, 9)
    )
    birds = "" if dusk else (
        '<path d="M1010 210q10 -10 18 0q8 -10 18 0M1068 178q8 -8 15 0q7 -8 15 0'
        'M1092 226q7 -7 13 0q6 -7 13 0" fill="none" stroke="#34525A" stroke-width="3"/>'
    )
    stars = "" if not dusk else '<g fill="#FFF">' + "".join(
        f'<circle cx="{rng.randint(0, 1600)}" cy="{rng.randint(10, 230)}" r="1.6"/>'
        for _ in range(60)
    ) + "</g>"
    sun_y = 470 if dusk else 330 if time == "dawn" else 130

    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1600 900" width="1600" height="900">
<defs>
<linearGradient id="sky" x2="0" y2="1"><stop stop-color="{top}"/><stop offset="1" stop-color="{horizon}"/></linearGradient>
<linearGradient id="haze" x2="0" y2="1"><stop stop-color="#A89C88" stop-opacity=".55"/><stop offset=".75" stop-color="#B8A88D"/><stop offset="1" stop-color="#B8A88D" stop-opacity=".35"/></linearGradient>
</defs>
<rect width="1600" height="620" fill="url(#sky)"/>{stars}
<circle cx="1290" cy="{sun_y}" r="58" fill="{sun}"/>{birds}
<path d="M0 500Q200 400 420 470T860 440T1260 460T1600 410V620H0Z" fill="{far}"/>
<path d="M0 560Q260 480 520 545T1040 530T1600 520V620H0Z" fill="{near}"/>
<g fill="none" stroke="{'#141F33' if dusk else '#4C6168'}" stroke-width="3.5">{''.join(_pylon(*p) for p in pylons)}{_wires(pylons)}</g>
<rect y="585" width="1600" height="140" fill="{field}"/>
<path d="{rows}" stroke="{leaf}" stroke-width="5" opacity=".38"/>
<g fill="{'#B99B50' if dusk else '#FFE27A'}">{flowers}</g>
<g><rect x="1290" y="548" width="150" height="82" fill="{wall}"/><rect x="1280" y="538" width="170" height="12" fill="#A4553B"/>
<path d="M1390 538V508H1430V538" fill="{wall}"/>
<rect x="1308" y="570" width="28" height="26" fill="{window}"/><rect x="1396" y="570" width="28" height="26" fill="{window}"/>
<rect x="1352" y="576" width="28" height="54" fill="#5A4636"/></g>
{_tree(1240, 636, 1.1, leaf)}{_tree(1500, 640, 1.4, leaf)}{_tree(700, 620, .7, leaf)}{_tree(130, 640, 1.3, leaf)}{_tree(320, 622, .8, leaf)}
<rect width="1600" height="730" fill="url(#haze)" opacity="{haze:.2f}"/>
<rect y="722" width="1600" height="100" fill="{'#2B3440' if dusk else '#4A575C'}"/>
<path d="M0 726H1600M0 817H1600" stroke="#E8E6DA" stroke-width="3" opacity=".8"/>
<path d="M0 772H1600" stroke="#E8E6DA" stroke-width="5" stroke-dasharray="54 40"/>
<g transform="translate(1290 806)">{_vehicle(vehicle)}</g>
<rect y="822" width="1600" height="78" fill="{'#26403A' if dusk else '#5C8F4E'}"/>
<path d="{grass}" stroke="{leaf}" stroke-width="3" stroke-linecap="round"/>
</svg>"""


def as_data_uri(svg):
    return "data:image/svg+xml;base64," + base64.b64encode(svg.encode()).decode()
