#!/usr/bin/env python3
"""Build the W-MAKE forum image set: outlined wordmarks, category icons, flair."""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, "/tmp/ftvenv/lib/python3.12/site-packages")

from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.ttLib import TTFont
from PIL import Image, ImageEnhance, ImageFilter

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "out"
FONT_PATH = Path("/home/eldov/.local/share/fonts/Inter/InterDisplay-SemiBold.ttf")
BG_SRC = Path(
    "/home/eldov/.grok/sessions/%2Fhome%2Feldov/01a1e5d6-ae11-7a02-bd50-dffec55b1a7a/images/1.jpg"
)

INK = "#14161f"
PAPER = "#f4f6fb"


def load_font():
    font = TTFont(str(FONT_PATH))
    return font, font.getGlyphSet(), font.getBestCmap(), font["head"].unitsPerEm


def glyph_cmd(glyphset, cmap, char: str) -> tuple[str, float]:
    name = cmap[ord(char)]
    pen = SVGPathPen(glyphset)
    glyphset[name].draw(pen)
    return pen.getCommands() or "", glyphset[name].width


def text_group(text: str, size: float, x: float, baseline: float, fill: str, glyphset, cmap, upem, tracking: float = 0) -> tuple[str, float]:
    scale = size / upem
    chunks = []
    cursor = x
    for char in text:
        cmds, width = glyph_cmd(glyphset, cmap, char)
        if cmds:
            chunks.append(
                f'<g transform="translate({cursor:.3f} {baseline:.3f}) scale({scale:.6f} {-scale:.6f})">'
                f'<path d="{cmds}" fill="{fill}"/></g>'
            )
        cursor += width * scale + tracking
    return "".join(chunks), cursor


def svg_doc(body: str, w: float, h: float) -> str:
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w:.0f}" height="{h:.0f}" '
        f'viewBox="0 0 {w:.2f} {h:.2f}" role="img" aria-label="W-MAKE">{body}</svg>'
    )


def mark(x: float, y: float, size: float) -> str:
    """Pointy hex with a W. size is the hex height."""
    cx, cy = x + size * 0.5, y + size * 0.5
    r = size * 0.48
    s60, c60 = 0.8660254, 0.5
    pts = [
        (cx, cy - r),
        (cx + r * s60, cy - r * c60),
        (cx + r * s60, cy + r * c60),
        (cx, cy + r),
        (cx - r * s60, cy + r * c60),
        (cx - r * s60, cy - r * c60),
    ]
    poly = " ".join(f"{px:.2f},{py:.2f}" for px, py in pts)
    stroke = max(size * 0.075, 2)
    node = stroke * 0.55
    # W peaks sit in the upper half, valleys in the lower half.
    left = (cx - size * 0.23, cy - size * 0.16)
    left_valley = (cx - size * 0.115, cy + size * 0.20)
    mid = (cx, cy - size * 0.02)
    right_valley = (cx + size * 0.115, cy + size * 0.20)
    right = (cx + size * 0.23, cy - size * 0.16)
    w = " ".join(f"L{px:.2f} {py:.2f}" for px, py in (left_valley, mid, right_valley, right))
    nodes = "".join(
        f'<circle cx="{px:.2f}" cy="{py:.2f}" r="{node:.2f}" fill="#e8fbff"/>'
        for px, py in (left, mid, right)
    )
    return f'''
    <defs>
      <linearGradient id="hex" gradientUnits="userSpaceOnUse" x1="{cx - r:.1f}" y1="{cy - r:.1f}" x2="{cx + r:.1f}" y2="{cy + r:.1f}">
        <stop offset="0" stop-color="#22e0ff"/>
        <stop offset="0.48" stop-color="#3aa0ff"/>
        <stop offset="1" stop-color="#7a5cff"/>
      </linearGradient>
    </defs>
    <polygon points="{poly}" fill="url(#hex)"/>
    <polygon points="{poly}" fill="none" stroke="#ffffff" stroke-opacity="0.88" stroke-width="{max(size * 0.012, 1):.2f}"/>
    <path d="M{left[0]:.2f} {left[1]:.2f} {w}" fill="none" stroke="#ffffff" stroke-width="{stroke:.2f}" stroke-linecap="round" stroke-linejoin="round"/>
    {nodes}
    '''


def wordmark(fill: str, glyphset, cmap, upem) -> str:
    h = 180
    m = mark(8, 10, 160)
    text, end = text_group("W-MAKE", 92, 196, 122, fill, glyphset, cmap, upem, tracking=-1.2)
    hyphen = '''
      <defs>
        <linearGradient id="hy" gradientUnits="userSpaceOnUse" x1="196" y1="0" x2="640" y2="0">
          <stop offset="0" stop-color="#22e0ff"/>
          <stop offset="1" stop-color="#7a5cff"/>
        </linearGradient>
      </defs>
    '''
    rule = f'<rect x="196" y="146" width="{end - 196:.1f}" height="4" rx="2" fill="url(#hy)"/>'
    return svg_doc(hyphen + m + text + rule, end + 8, h)


def plate(glyph: str, accent: str) -> str:
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="256" height="256" viewBox="0 0 256 256">
  <defs>
    <linearGradient id="plate" gradientUnits="userSpaceOnUse" x1="28" y1="16" x2="228" y2="244">
      <stop offset="0" stop-color="#1b2433"/>
      <stop offset="1" stop-color="#0c1018"/>
    </linearGradient>
    <linearGradient id="stroke" gradientUnits="userSpaceOnUse" x1="62" y1="52" x2="198" y2="210">
      <stop offset="0" stop-color="#8af4ff"/>
      <stop offset="1" stop-color="{accent}"/>
    </linearGradient>
  </defs>
  <rect x="16" y="16" width="224" height="224" rx="56" fill="url(#plate)"/>
  <rect x="17.5" y="17.5" width="221" height="221" rx="55" fill="none" stroke="url(#stroke)" stroke-opacity="0.75" stroke-width="2"/>
  <g fill="none" stroke="url(#stroke)" stroke-width="9" stroke-linecap="round" stroke-linejoin="round">
    {glyph}
  </g>
</svg>'''


# Glyphs are drawn in a 256 box. Stroke is inherited.
ICONS = {
    "allgemein": (
        "#ff79c6",
        '''<path d="M72 102h100a18 18 0 0 1 18 18v28a18 18 0 0 1-18 18h-58l-22 20v-20H72a18 18 0 0 1-18-18v-28a18 18 0 0 1 18-18z"/>
           <circle cx="104" cy="140" r="4.5" fill="#f4f7ff" stroke="none"/>
           <circle cx="128" cy="140" r="4.5" fill="#f4f7ff" stroke="none"/>
           <circle cx="152" cy="140" r="4.5" fill="#f4f7ff" stroke="none"/>''',
    ),
    "hardware": (
        "#ffb86c",
        '''<rect x="98" y="98" width="60" height="60" rx="8"/>
           <rect x="116" y="116" width="24" height="24" rx="3" fill="url(#stroke)" stroke="none"/>
           <path d="M114 98v-18M142 98v-18M114 158v18M142 158v18M98 114h-18M98 142h-18M158 114h18M158 142h18"/>''',
    ),
    "politik": (
        "#ff8aa8",
        '''<path d="M64 176h128M78 176V118M108 176V118M148 176V118M178 176V118"/>
           <path d="M58 118h140L128 70z"/>''',
    ),
    "freizeit": (
        "#ff9b6a",
        '''<circle cx="128" cy="128" r="28"/>
           <path d="M128 74v16M128 166v16M74 128h16M166 128h16M90 90l12 12M154 154l12 12M166 90l-12 12M102 154l-12 12"/>''',
    ),
    "crypto": (
        "#e7f08a",
        '''<polygon points="128,68 180,98 180,158 128,188 76,158 76,98"/>
           <path d="M128 98v60M108 128h40"/>''',
    ),
    "gaming": (
        "#50fa7b",
        '''<rect x="58" y="100" width="140" height="64" rx="32"/>
           <path d="M86 132h28M100 118v28"/>
           <circle cx="162" cy="122" r="5" fill="#f4f7ff" stroke="none"/>
           <circle cx="178" cy="140" r="5" fill="#f4f7ff" stroke="none"/>''',
    ),
    "software": (
        "#8be9fd",
        '''<rect x="64" y="78" width="128" height="100" rx="14"/>
           <path d="M64 104h128"/>
           <circle cx="84" cy="91" r="3.5" fill="#f4f7ff" stroke="none"/>
           <circle cx="98" cy="91" r="3.5" fill="#f4f7ff" stroke="none"/>''',
    ),
    "medien": (
        "#d0a6ff",
        '''<rect x="68" y="74" width="120" height="108" rx="16"/>
           <path d="M112 104l36 24-36 24z" fill="url(#stroke)" stroke="none"/>''',
    ),
    "coding": (
        "#a78bfa",
        '''<path d="M104 92l-32 36 32 36M152 92l32 36-32 36"/>''',
    ),
    "bildung": (
        "#c4b5fd",
        '''<path d="M128 78l78 32-78 32-78-32z"/>
           <path d="M86 126v36c14 14 28 20 42 20s28-6 42-20v-36"/>''',
    ),
    "angebote": (
        "#5eead4",
        '''<path d="M78 118l40-40h62v62l-62 62z"/>
           <circle cx="160" cy="98" r="6" fill="#f4f7ff" stroke="none"/>''',
    ),
    "mitglieder": (
        "#8b9cff",
        '''<circle cx="100" cy="108" r="16"/>
           <circle cx="156" cy="108" r="16"/>
           <path d="M68 176c6-28 22-40 40-40s28 10 34 28"/>
           <path d="M114 164c8-24 22-36 42-36s34 12 42 40"/>''',
    ),
    "team": (
        "#ff6b6b",
        '''<path d="M128 70l48 18v42c0 32-20 52-48 62-28-10-48-30-48-62V88z"/>
           <path d="M108 128l14 14 28-32"/>''',
    ),
}

FLAIR = {
    "admin": (
        "#7af0ff",
        '''<path d="M128 64l52 20v46c0 34-22 56-52 68-30-12-52-34-52-68V84z"/>
           <path d="M128 96l8 16 18 3-13 12 3 18-16-8-16 8 3-18-13-12 18-3z" fill="url(#stroke)" stroke="none"/>''',
    ),
    "mod": (
        "#c4b5fd",
        '''<circle cx="128" cy="128" r="52"/>
           <circle cx="128" cy="128" r="18"/>
           <path d="M128 76v14M128 166v14M76 128h14M166 128h14"/>''',
    ),
    "team": (
        "#7af0ff",
        '''<circle cx="128" cy="86" r="16"/>
           <circle cx="86" cy="160" r="16"/>
           <circle cx="170" cy="160" r="16"/>
           <path d="M116 98l-22 48M140 98l22 48M102 160h52"/>''',
    ),
}


def dots(n: int) -> str:
    if n == 0:
        return '<circle cx="128" cy="128" r="46"/>'
    gap = 28
    start = 128 - (n - 1) * gap / 2
    circles = " ".join(
        f'<circle cx="{start + i * gap:.1f}" cy="128" r="9" fill="#f4f7ff" stroke="none"/>'
        for i in range(n)
    )
    return f'<circle cx="128" cy="128" r="52"/>{circles}'


def render_png(svg: str, dest: Path, width: int):
    import re
    import gi

    gi.require_version("GdkPixbuf", "2.0")
    from gi.repository import GdkPixbuf

    sw = float(re.search(r'width="([\d.]+)"', svg).group(1))
    sh = float(re.search(r'height="([\d.]+)"', svg).group(1))
    height = max(1, round(width * sh / sw))
    tmp = dest.with_suffix(".tmp.svg")
    tmp.write_text(svg)
    pix = GdkPixbuf.Pixbuf.new_from_file_at_scale(str(tmp), width, height, False)
    pix.savev(str(dest), "png", [], [])
    tmp.unlink()


def darken_background():
    im = Image.open(BG_SRC).convert("RGB")
    im = im.resize((1920, 1080), Image.Resampling.LANCZOS)
    # Pull the center down so topic text keeps contrast. Edges stay a little lighter.
    shade = Image.new("RGB", im.size, (4, 6, 12))
    mask = Image.new("L", im.size, 0)
    px = mask.load()
    w, h = im.size
    for y in range(h):
        for x in range(0, w, 2):
            nx = (x - w / 2) / (w / 2)
            ny = (y - h / 2) / (h / 2)
            d = min(1.0, (nx * nx + ny * ny) ** 0.5)
            # 0 at center (strong shade) to 170 at edges (weaker shade)
            val = int(40 + 150 * min(d, 1))
            px[x, y] = val
            if x + 1 < w:
                px[x + 1, y] = val
    mask = mask.filter(ImageFilter.GaussianBlur(48))
    out = Image.composite(im, shade, mask)
    out = ImageEnhance.Color(out).enhance(1.15)
    out.save(OUT / "wmake-bg.jpg", quality=86, optimize=True)


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    font, glyphset, cmap, upem = load_font()

    light = wordmark(INK, glyphset, cmap, upem)
    dark = wordmark(PAPER, glyphset, cmap, upem)
    (OUT / "wm-logo-light.svg").write_text(light)
    (OUT / "wm-logo-dark.svg").write_text(dark)
    render_png(light, OUT / "wm-logo-light.png", 1600)
    render_png(dark, OUT / "wm-logo-dark.png", 1600)

    # Compact mobile lockup is the same wordmark.
    (OUT / "wm-mobile-light.svg").write_text(light)
    (OUT / "wm-mobile-dark.svg").write_text(dark)

    mark_svg = svg_doc(mark(8, 8, 240), 256, 256)
    (OUT / "wm-mark.svg").write_text(mark_svg)
    render_png(mark_svg, OUT / "wm-mark-256.png", 256)
    render_png(mark_svg, OUT / "wm-favicon.png", 64)
    render_png(mark_svg, OUT / "wm-appicon-180.png", 180)

    app = f'''<svg xmlns="http://www.w3.org/2000/svg" width="512" height="512" viewBox="0 0 512 512">
      <defs>
        <radialGradient id="bg" cx="30%" cy="20%" r="80%">
          <stop offset="0" stop-color="#152033"/>
          <stop offset="1" stop-color="#070910"/>
        </radialGradient>
      </defs>
      <rect width="512" height="512" fill="url(#bg)"/>
      <g transform="translate(96 96)">{mark(0, 0, 320)}</g>
    </svg>'''
    render_png(app, OUT / "wm-appicon-512.png", 512)

    for name, (accent, glyph) in ICONS.items():
        svg = plate(glyph, accent)
        (OUT / f"cat-{name}.svg").write_text(svg)
        render_png(svg, OUT / f"cat-{name}.png", 256)

    for name, (accent, glyph) in FLAIR.items():
        svg = plate(glyph, accent)
        (OUT / f"flair-{name}.svg").write_text(svg)
        render_png(svg, OUT / f"flair-{name}.png", 256)

    for n, accent in enumerate(("#64748b", "#38bdf8", "#22d3ee", "#a78bfa", "#fbbf24")):
        svg = plate(dots(n), accent)
        (OUT / f"flair-tl{n}.svg").write_text(svg)
        render_png(svg, OUT / f"flair-tl{n}.png", 256)

    # Share cards. Text is outlined, so the letters cannot drift.
    font, glyphset, cmap, upem = load_font()
    og_text, _ = text_group("W-MAKE", 92, 430, 286, "#f4f6fb", glyphset, cmap, upem, tracking=-1.4)
    sub, _ = text_group("MAKE. BUILD. SHARE.", 26, 432, 390, "#9fb0c8", glyphset, cmap, upem, tracking=1.6)
    host, _ = text_group("w-make.org", 32, 432, 444, "#67e8f9", glyphset, cmap, upem, tracking=0.4)
    og = f'''<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="630" viewBox="0 0 1200 630">
      <defs>
        <linearGradient id="ogbg" x1="0" y1="0" x2="1" y2="1">
          <stop offset="0" stop-color="#101828"/>
          <stop offset="1" stop-color="#070910"/>
        </linearGradient>
        <linearGradient id="hy" gradientUnits="userSpaceOnUse" x1="430" y1="0" x2="900" y2="0">
          <stop offset="0" stop-color="#22e0ff"/><stop offset="1" stop-color="#7a5cff"/>
        </linearGradient>
        <radialGradient id="glow" cx="18%" cy="30%" r="55%">
          <stop offset="0" stop-color="#22e0ff" stop-opacity="0.18"/>
          <stop offset="1" stop-color="#22e0ff" stop-opacity="0"/>
        </radialGradient>
      </defs>
      <rect width="1200" height="630" fill="url(#ogbg)"/>
      <rect width="1200" height="630" fill="url(#glow)"/>
      <g transform="translate(150 175)">{mark(0, 0, 280)}</g>
      <rect x="430" y="312" width="520" height="4" rx="2" fill="url(#hy)"/>
      {og_text}{sub}{host}
    </svg>'''
    (OUT / "wm-og.svg").write_text(og)
    render_png(og, OUT / "wm-og.png", 1200)

    dig_text, end = text_group("W-MAKE", 78, 250, 118, "#f4f6fb", glyphset, cmap, upem, tracking=-1.1)
    digest = f'''<svg xmlns="http://www.w3.org/2000/svg" width="1100" height="220" viewBox="0 0 1100 220">
      <rect width="1100" height="220" rx="36" fill="#10141c"/>
      <g transform="translate(36 30)">{mark(0, 0, 160)}</g>
      {dig_text}
    </svg>'''
    (OUT / "wm-digest.svg").write_text(digest)
    render_png(digest, OUT / "wm-digest.png", 1100)

    darken_background()

    # Contact sheet for review.
    files = [
        "wm-mark-256.png",
        "wm-logo-dark.png",
        "cat-allgemein.png",
        "cat-hardware.png",
        "cat-politik.png",
        "cat-freizeit.png",
        "cat-crypto.png",
        "cat-gaming.png",
        "cat-software.png",
        "cat-medien.png",
        "cat-coding.png",
        "cat-bildung.png",
        "cat-angebote.png",
        "cat-mitglieder.png",
        "cat-team.png",
        "flair-admin.png",
        "flair-mod.png",
        "flair-team.png",
        "flair-tl0.png",
        "flair-tl1.png",
        "flair-tl2.png",
        "flair-tl3.png",
        "flair-tl4.png",
    ]
    thumbs = []
    for name in files:
        im = Image.open(OUT / name).convert("RGBA")
        im.thumbnail((180, 180))
        thumbs.append((name, im))
    cols = 6
    rows = (len(thumbs) + cols - 1) // cols
    sheet = Image.new("RGB", (cols * 200, rows * 210), (8, 10, 16))
    for i, (name, im) in enumerate(thumbs):
        r, c = divmod(i, cols)
        sheet.paste(im, (c * 200 + 10, r * 210 + 8), im)
    sheet.save(OUT / "contact-sheet.png")
    print("wrote", OUT)


if __name__ == "__main__":
    main()
