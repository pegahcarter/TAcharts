"""Render benchmark results as SVG bar charts for the README.

Each row compares one ta_indicators call with its pandas equivalent: two bars
scaled to the slower of the pair, the time at the end of each bar, and a
badge with the speed ratio. Text widths are estimated, not measured, since
an SVG shown through <img> cannot measure text; labels and badges use a
monospace font so the estimates hold.
"""
from xml.sax.saxutils import escape

THEMES = {
    "light": {
        "background": "#ffffff",
        "border": "#d1d9e0",
        "primary": "#1f2328",
        "secondary": "#59636e",
        "tertiary": "#818b98",
        "pandas_bar": "rgba(31,35,40,0.16)",
        "faster_bg": "rgba(246,146,32,0.14)",
        "faster_fg": "#b35c00",
        "slower_bg": "rgba(31,35,40,0.07)",
        "slower_fg": "#59636e",
    },
    "dark": {
        "background": "#0d1117",
        "border": "#3d444d",
        "primary": "#f0f6fc",
        "secondary": "#9198a1",
        "tertiary": "#7d8590",
        "pandas_bar": "rgba(240,246,252,0.18)",
        "faster_bg": "rgba(246,146,32,0.16)",
        "faster_fg": "#f9ad00",
        "slower_bg": "rgba(240,246,252,0.08)",
        "slower_fg": "#9198a1",
    },
}

SANS = ("-apple-system, BlinkMacSystemFont, 'Segoe UI', 'Noto Sans', "
        "Helvetica, Arial, sans-serif")
MONO = "ui-monospace, SFMono-Regular, Menlo, Consolas, 'Liberation Mono', monospace"
MONO_EM = 0.62  # widest common monospace advance, in em

WIDTH = 760
PAD = 32
ROW_GAP = 22
BAR_H = 12
BAR_GAP = 4
VALUE_ROOM = 72  # space kept after the longer bar for its label


def badge_text(ta_t, pd_t):
    ratio = pd_t / ta_t
    if 0.95 <= ratio <= 1.05:
        return "about even", False
    faster = ratio > 1
    value = ratio if faster else 1 / ratio
    shown = f"{value:.0f}" if value >= 10 else f"{value:.1f}"
    return f"{shown}× {'faster' if faster else 'slower'}", faster


def render(title, rows, footer, fmt, theme):
    """Return one chart as SVG text.

    rows: (name, description, ta_indicators seconds, pandas seconds).
    """
    c = THEMES[theme]
    inner = WIDTH - 2 * PAD
    track = inner - VALUE_ROOM
    out = []
    y = PAD

    # Header: dataset pill on the left, legend on the right.
    out.append(
        f'<circle cx="{PAD + 4}" cy="{y + 9}" r="8" fill="#2fb67c" '
        'fill-opacity="0.2"/>'
        f'<circle cx="{PAD + 4}" cy="{y + 9}" r="4" fill="#2fb67c"/>'
        f'<text x="{PAD + 18}" y="{y + 13.5}" font-family="{MONO}" '
        f'font-size="13" fill="{c["secondary"]}">{escape(title)}</text>'
    )
    legend_x = WIDTH - PAD
    for label, fill in (("pandas", c["pandas_bar"]), ("ta_indicators", "url(#ta)")):
        legend_x -= len(label) * 13 * MONO_EM
        out.append(
            f'<text x="{legend_x:.1f}" y="{y + 13.5}" font-family="{MONO}" '
            f'font-size="13" fill="{c["secondary"]}">{label}</text>'
        )
        legend_x -= 18
        out.append(
            f'<rect x="{legend_x:.1f}" y="{y + 4}" width="10" height="10" '
            f'rx="3" fill="{fill}"/>'
        )
        legend_x -= 14
    y += 18 + 26

    for name, description, ta_t, pd_t in rows:
        # Row head: label and description, ratio badge on the right.
        label_w = len(name) * 15 * MONO_EM
        out.append(
            f'<text x="{PAD}" y="{y + 15}" font-family="{MONO}" font-size="15" '
            f'font-weight="600" fill="{c["primary"]}">{escape(name)}</text>'
            f'<text x="{PAD + label_w + 10:.1f}" y="{y + 15}" font-family="{SANS}" '
            f'font-size="13" fill="{c["tertiary"]}">{escape(description)}</text>'
        )
        text, faster = badge_text(ta_t, pd_t)
        badge_w = len(text) * 13 * MONO_EM + 16
        bx = WIDTH - PAD - badge_w
        bg, fg = (
            (c["faster_bg"], c["faster_fg"]) if faster
            else (c["slower_bg"], c["slower_fg"])
        )
        out.append(
            f'<rect x="{bx:.1f}" y="{y}" width="{badge_w:.1f}" height="20" '
            f'rx="10" fill="{bg}"/>'
            f'<text x="{bx + badge_w / 2:.1f}" y="{y + 14.5}" text-anchor="middle" '
            f'font-family="{MONO}" font-size="13" font-weight="700" '
            f'fill="{fg}">{text}</text>'
        )
        y += 20 + 8

        slower = max(ta_t, pd_t)
        bars = ((ta_t, "url(#ta)", c["primary"]), (pd_t, c["pandas_bar"], c["tertiary"]))
        for seconds, fill, value_fill in bars:
            w = max(track * seconds / slower, BAR_H)
            out.append(
                f'<rect x="{PAD}" y="{y}" width="{w:.1f}" height="{BAR_H}" '
                f'rx="{BAR_H / 2}" fill="{fill}"/>'
                f'<text x="{PAD + w + 10:.1f}" y="{y + 10}" font-family="{SANS}" '
                f'font-size="12" font-weight="600" fill="{value_fill}">'
                f"{escape(fmt(seconds))}</text>"
            )
            y += BAR_H + BAR_GAP
        y += ROW_GAP - BAR_GAP

    y += 4
    out.append(
        f'<text x="{PAD}" y="{y + 12}" font-family="{SANS}" font-size="12" '
        f'fill="{c["tertiary"]}">{escape(footer)}</text>'
    )
    height = y + 12 + PAD

    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{WIDTH}" '
        f'height="{height:.0f}" viewBox="0 0 {WIDTH} {height:.0f}" role="img" '
        f'aria-label="{escape(title)}: ta_indicators vs pandas, median time per call">'
        '<defs><linearGradient id="ta" x1="0" x2="1" y1="0" y2="0">'
        '<stop offset="0" stop-color="#f69220"/>'
        '<stop offset="1" stop-color="#f9ad00"/></linearGradient></defs>'
        f'<rect x="0.5" y="0.5" width="{WIDTH - 1}" height="{height - 1:.0f}" '
        f'rx="20" fill="{c["background"]}" stroke="{c["border"]}"/>'
        + "".join(out)
        + "</svg>\n"
    )
