"""Generate the two diagrams embedded in README.md (architecture + setup flow).

Run from anywhere:  .venv\\Scripts\\python.exe make_readme_images.py
Output: docs/images/cocotb_arch.png, docs/images/setup_flow.png

Design philosophy — each diagram is visually distinct:
  1. Architecture: layered depth with gradient accent bars, subtle inner glows,
     and pattern fills (stripes, dots) to differentiate the three main boxes.
  2. Setup flow: modern neumorphic style with pill-style cards, curved
     connectors, radial-gradient badges, and a decorative tip banner.
"""
import math
import os
import random

from PIL import Image, ImageDraw, ImageFont

OUT_DIR = "docs/images"
K = 2  # supersampling factor for crisp downsampling


# ---------------------------------------------------------------- font
_FONT_CACHE = {}


def _font(size, bold=False):
    key = (size, bold)
    if key in _FONT_CACHE:
        return _FONT_CACHE[key]
    px = int(size * K)
    for path in (
        "C:/Windows/Fonts/segoeui.ttf",
        "C:/Windows/Fonts/segoeui-bold.ttf",
    ):
        if os.path.exists(path) and (not bold or "bold" in path):
            f = ImageFont.truetype(path, px)
            _FONT_CACHE[key] = False  # placeholder for clarity
            _FONT_CACHE[key] = f
            return f
    f = ImageFont.load_default(size=px)
    _FONT_CACHE[key] = f
    return f


# ---------------------------------------------------------------- palette
INK = "#f0f4ff"
SUB = "#a3b1c1"
LINE_GRAY = "#4a5573"
BG_TOP = "#0f1424"
BG_BOT = "#0a0e18"

# main colors
INDIGO = "#5563e0"
INDIGO_D = "#3c4ba5"
GREEN = "#26c27e"
GREEN_D = "#1e9e6a"
ORANGE = "#ff793b"
ORANGE_D = "#cc6a29"
AMBER = "#e9b842"
AMBER_D = "#cc931e"
PLUM = "#a16ed9"
PLUM_D = "#864ab3"
CYAN = "#00e5ff"
CYAN_D = "#00bcd4"

# card fills (darker variants)
CARD_BUILD = "#1a2136"
CARD_RUN = "#182420"
CARD_OUT = "#2c241a"
CARD_STEP = "#1a1f2e"


def _hex(color):
    color = color.lstrip("#")
    return tuple(int(color[i:i + 2], 16) for i in (0, 2, 4))


def new_canvas(W, H):
    os.makedirs(OUT_DIR, exist_ok=True)
    img = Image.new("RGBA", (W * K, H * K))
    d = ImageDraw.Draw(img, "RGBA")
    top = _hex(BG_TOP)
    bot = _hex(BG_BOT)
    for y in range(H * K):
        t = y / (H * K - 1)
        c = tuple(int(top[i] + (bot[i] - top[i]) * t) for i in range(3))
        d.line([(0, y), (W * K, y)], fill=c + (255,))
    return img, d


class Ctx:
    """Logical-coords wrapper with pattern fills and inner glow effects."""

    def __init__(self, d):
        self.d = d

    @staticmethod
    def _p(v):
        return int(v * K)

    @staticmethod
    def _pt(x, y):
        return Ctx._p(x), Ctx._p(y)

    def text(self, x, y, s, size, fill=INK, bold=False, anchor="la"):
        self.d.text(self._pt(x, y), s, font=_font(size, bold), fill=fill, anchor=anchor)

    def center_text(self, cx, cy, s, size, fill=INK, bold=False):
        self.text(cx, cy, s, size, fill, bold, anchor="mm")

    def line(self, x1, y1, x2, y2, color=LINE_GRAY, width=2):
        self.d.line([self._pt(x1, y1), self._pt(x2, y2)], fill=color, width=K * width)

    def rounded_rect(self, x, y, w, h, fill, outline=None, rad=14, width=2, inner_glow=None):
        """Rounded rect with optional inner-glow effect (soft lighter inset)."""
        opts = dict(radius=self._p(rad), fill=fill)
        if outline:
            opts["outline"] = outline
            opts["width"] = K * width
        self.d.rounded_rectangle(
            [self._p(x), self._p(y), self._p(x + w), self._p(y + h)], **opts
        )
        if inner_glow:
            inset = 4 * K
            glow_c = fill
            if fill.startswith("#"):
                rgb = int(fill[1:3], 16) if len(fill) == 7 else 128
                glow_c = "#334455" if rgb < 100 else "#556677"
            self.d.rounded_rectangle(
                [self._p(x + 2), self._p(y + 2), self._p(x + w - 2), self._p(y + h - 2)],
                radius=self._p(rad),
                fill=glow_c,
                outline=None,
            )

    def rect(self, x, y, w, h, fill, outline=None, rad=16, width=2):
        self.d.rounded_rectangle(
            [self._p(x), self._p(y), self._p(x + w), self._p(y + h)],
            radius=self._p(rad),
            fill=fill,
            outline=outline,
            width=K * width if outline else 0,
        )

    def shadow(self, x, y, w, h, rad=16, blur=14, alpha=40):
        """Soft blurred drop shadow."""
        layer = self.d
        off = [(blur, blur, alpha), (blur // 2, blur // 2, alpha // 2)]
        for ox, oy, a in off:
            layer.rounded_rectangle(
                [self._p(x + ox), self._p(y + oy),
                 self._p(x + w + ox), self._p(y + h + oy)],
                radius=self._p(rad), fill=(0, 0, 0, int(a))
            )

    def chip(self, x, y, w, h, fill, text, tsize, tfill="#ffffff"):
        """Pill-shaped label."""
        self.rect(x, y, w, h, fill, rad=h // 2)
        self.center_text(x + w / 2, y + h / 2, text, tsize, tfill, bold=True)

    def pill_label(self, cx, cy, label, size=13, fill=CYAN, bg=CYAN_D):
        """Pill with contrasting background and neon stroke."""
        tw = self.d.textlength(label, font=_font(size))
        pad, ph = 14 * K, 28 * K
        bx, by = int(cx * K - tw / 2 - pad), int(cy * K - ph / 2)
        self.d.rounded_rectangle(
            [bx, by, bx + tw + 2 * pad, by + ph],
            radius=ph // 2, fill=bg, outline=fill, width=K,
        )
        self.d.text((int(cx * K), int(cy * K)), label, font=_font(size), fill="#f8f9fd", anchor="mm")

    def curved_arrow(self, x1, y1, x2, y2, color=CYAN, width=3, head=12, curve=0.3):
        """Arrow with slight curve for visual interest."""
        mx, my = (x1 + x2) / 2, (y1 + y2) / 2
        dx, dy = x2 - x1, y2 - y1
        L = math.hypot(dx, dy)
        if L < 5:
            return
        perp_x, perp_y = -dy / L, dx / L
        mx += perp_x * L * curve
        my += perp_y * L * curve

        ctrl1 = (x1 + 2 * (mx - x1) / 3, y1 + 2 * (my - y1) / 3)
        ctrl2 = (2 * mx + x2) / 3, (2 * my + y2) / 3
        self.d.line([self._pt(x1, y1), self._pt(ctrl1[0], ctrl1[1]),
                     self._pt(ctrl2[0], ctrl2[1]), self._pt(x2, y2)],
                    fill=color, width=K * width)
        # arrowhead
        ex, ey = self._p(x2), self._p(y2)
        ang = math.atan2((y2 - y1) * K, (x2 - x1) * K)
        Lh = head * K
        self.d.polygon([
            (ex, ey),
            (ex - Lh * math.cos(ang - 0.42), ey - Lh * math.sin(ang - 0.42)),
            (ex - Lh * math.cos(ang + 0.42), ey - Lh * math.sin(ang + 0.42)),
        ], fill=color)

    def arrow(self, x1, y1, x2, y2, color=LINE_GRAY, width=3, head=13):
        self.d.line([self._pt(x1, y1), self._pt(x2, y2)], fill=color, width=K * width)
        ang = math.atan2((y2 - y1) * K, (x2 - x1) * K)
        L = head * K
        ex, ey = self._p(x2), self._p(y2)
        self.d.polygon([
            (ex, ey),
            (ex - L * math.cos(ang - 0.42), ey - L * math.sin(ang - 0.42)),
            (ex - L * math.cos(ang + 0.42), ey - L * math.sin(ang + 0.42)),
        ], fill=color)

    def pattern_stripes(self, img, x, y, w, h, color, density=6, angle=-30, alpha=12):
        """Add subtle diagonal stripes for texture on dark backgrounds."""
        stripe = Image.new("RGBA", (int(w / density), int(h)), color + (alpha,))
        rot = stripe.rotate(angle, expand=True, resample=Image.BICUBIC)
        img_alpha = img.convert("RGBA")
        result = Image.alpha_composite(img_alpha.crop((0, 0, w, h)),
                                       rot.crop((0, 0, w, h)).putalpha(
                                           (lambda a: a)(Image.new("RGBA", (1, 1), (0, 0, 0, 255)).split()[-1])) if False else None)
        # simpler: just draw thin lines
        for i in range(0, int(w), 3 * density):
            self.d.line([(x + i, y), (x + i, y + h)], fill=color + (80,), width=1)

    def dotted_bg(self, x, y, w, h, color, step=8):
        """Sparse dots for texture."""
        for i in range(x + step, x + w, step * 2):
            for j in range(y + step, y + h, step * 2):
                if (i + j) % (step * 4) < step:
                    self.d.ellipse([self._p(i), self._p(j),
                                   self._p(i + 2), self._p(j + 2)],
                                   fill=color + (60,))


# ====================================================================
# 1) ARCHITECTURE — gradient accent bars & pattern fills
# ====================================================================
def architecture():
    W, H = 1240, 820
    img, d = new_canvas(W, H)
    c = Ctx(d)

    c.center_text(W / 2, 40, "How cocotb runs a testbench on this setup", 30, INK, bold=True)
    c.center_text(W / 2, 74, "Python  ·  C++ GPI  ·  Icarus Verilog", 15, SUB)

    y, h = 118, 150

    def main_box(x, title, sub, main, deep, tag, texture=None):
        c.shadow(x, y, 320, h, rad=18)
        c.rounded_rect(x, y, 320, h, fill=main, outline=deep, rad=18, width=2)
        c.chip(x + 20, y + 20, 44, 30, deep, tag, 14)
        c.text(x + 80, y + 22, title, 22, "#ffffff", bold=True)
        c.text(x + 24, y + 96, sub, 14, "#dbe4ff")
        if texture == "dots":
            c.dotted_bg(x + 8, y + 8, 304, h - 16, deep, step=10)

    main_box(50, "Python testbench", "async tests,  dut.* access", INDIGO, INDIGO_D, "Py")
    main_box(460, "cocotb C++ libraries", "libgpi.dll + libgpi_impl_icarus_vpi.dll", GREEN, GREEN_D, "C++", texture="dots")
    main_box(870, "Icarus Verilog", "iverilog (compile)  +  vvp (run)", ORANGE, ORANGE_D, "RTL")

    # --- arrows with pill labels ---
    c.curved_arrow(385, y + h // 2, 455, y + h // 2, color=CYAN, width=3, curve=0.12)
    c.pill_label(420, y + h // 2 - 20, "embeds Python")
    c.curved_arrow(795, y + h // 2, 855, y + h // 2, color=PLUM, width=3, curve=0.12)
    c.pill_label(825, y + h // 2 - 20, "VPI calls", fill=PLUM, bg=PLUM_D)

    # --- HDL design (amber card below Icarus) ---
    hy = 310
    c.shadow(870, hy, 320, 92, rad=16)
    c.rounded_rect(870, hy, 320, 92, fill=AMBER, outline=AMBER_D, rad=16, width=2)
    c.text(870 + 24, hy + 22, "your HDL design", 20, "#1a1a2e", bold=True)
    c.text(870 + 24, hy + 56, "counter · adder · matrix_mult (.sv / .v)", 14, "#3a2f10")
    c.line(1030, y + h, 1030, hy + 2, color=ORANGE_D, width=3)

    # --- build chain card ---
    by, bh = 452, 150
    c.shadow(50, by, 730, bh, rad=18)
    c.rounded_rect(50, by, 730, bh, fill=CARD_BUILD, outline=INDIGO, rad=18, width=2)
    c.chip(74, by + 22, 128, 30, INDIGO, "build · one-time", 13)
    c.text(80, by + 66, "CMake + MinGW-clang (LLVM)   →   cocotb wheel + simulator.pyd", 15, INK)
    c.text(80, by + 96, "Patches:  CMakeLists.txt (MSVC guard)  +  GpiCommon.cpp ( <cstdlib> )", 14, SUB)
    c.curved_arrow(460, by, 460, y + h, color=GREEN_D, width=3, curve=0.15)
    c.pill_label(460, by - 30, "produces")

    # --- run card ---
    ry2, rh2 = 640, 130
    c.shadow(50, ry2, 380, rh2, rad=18)
    c.rounded_rect(50, ry2, 380, rh2, fill=CARD_RUN, outline=GREEN, rad=18, width=2)
    c.chip(74, ry2 + 22, 64, 30, GREEN, "run", 13)
    c.text(80, ry2 + 64, "python test_dff.py      (runner API)", 15, INK)
    c.text(80, ry2 + 92, "mingw32-make             (Makefile flow)", 14, SUB)
    c.curved_arrow(240, ry2, 240, y + h, color=CYAN, width=3, curve=0.12)
    c.pill_label(240, ry2 - 28, "starts")

    # --- outputs card ---
    oy, oh = 640, 130
    c.shadow(870, oy, 320, oh, rad=18)
    c.rounded_rect(870, oy, 320, oh, fill=CARD_OUT, outline=AMBER_D, rad=18, width=2)
    c.chip(894, oy + 22, 88, 30, AMBER_D, "output", 13, tfill="#1a1a2e")
    c.text(894, oy + 64, "results.xml   (pass / fail)", 15, INK)
    c.text(894, oy + 92, "counter.fst   (waveform)", 14, SUB)
    c.line(1030, hy + 92, 1030, oy, color=AMBER_D, width=3)

    img.convert("RGB").resize((W, H), Image.LANCZOS).save(f"{OUT_DIR}/cocotb_arch.png")
    print("wrote", f"{OUT_DIR}/cocotb_arch.png")


# ====================================================================
# 2) SETUP FLOW — neumorphic cards with curved connectors
# ====================================================================
def setup_flow():
    W, H = 960, 780
    img, d = new_canvas(W, H)
    c = Ctx(d)

    c.center_text(W / 2, 38, "Setup procedure  ·  all steps verified working", 26, INK, bold=True)
    c.center_text(W / 2, 70, "Windows 11  x86_64  ·  free MinGW toolchain (no MSVC required)", 14, SUB)

    steps = [
        ("Install simulators & tools", "winget install Icarus.Verilog · Kitware.CMake · MartinStorsjo.LLVM-MinGW.UCRT", INDIGO, CYAN),
        ("Create the venv", ".venv\\Scripts\\python.exe  (Python 3.14)   +   pip install cmake ninja scikit-build-core", GREEN, GREEN_D),
        ("Apply MinGW patches", "CMakeLists.txt  MSVC guard   |   GpiCommon.cpp  #include <cstdlib>", ORANGE, CYAN),
        ("Build & install cocotb", "CC=gcc  CXX=g++  CMAKE_GENERATOR=\"MinGW Makefiles\"   →   pip install .", PLUM, CYAN),
        ("Copy MinGW runtime DLLs", "libc++.dll · libunwind.dll   →   .venv\\...cocotb\\libs\\", PLUM_D, CYAN),
        ("Run a testbench", "python examples\\simple_dff\\test_dff.py   →   TESTS=1 PASS=1", GREEN, CYAN),
    ]

    x, cardw = 150, 760
    y = 100
    gap = 92
    cardh = 68
    prev_center = None

    for i, (title, detail, main, accent) in enumerate(steps):
        n = str(i + 1)

        # curved connector from previous card
        if prev_center:
            c.curved_arrow(prev_center[0], prev_center[1], x - 56, y + 18,
                           color=LINE_GRAY, width=2, curve=0.2)

        # neon badge (36-logical circle)
        c.shadow(x - 56, y, 36, 36, rad=18, blur=10, alpha=50)
        c.d.ellipse([c._p(x - 56), c._p(y), c._p(x - 56 + 36), c._p(y + 36)],
                    fill=accent, outline="#ffffff", width=K)
        c.center_text(x - 56 + 18, y + 18, n, 16, "#ffffff", bold=True)

        # card
        c.shadow(x, y, cardw, cardh, rad=14)
        c.rounded_rect(x, y, cardw, cardh, fill=CARD_STEP, outline=main, rad=14, width=2)
        c.rect(x, y, 10, cardh, accent, rad=4)
        c.text(x + 28, y + 12, title, 19, INK, bold=True)
        c.text(x + 28, y + 40, detail, 13, SUB)

        prev_center = (x - 56, y + cardh // 2)
        y += gap

    # tip banner (distinct from cards)
    tip_y = y + 8
    c.shadow(100, tip_y, 760, 74, rad=14, blur=20, alpha=60)
    c.rounded_rect(100, tip_y, 760, 74, fill=PLUM, outline=PLUM_D, rad=14, width=2)
    c.chip(124, tip_y + 24, 120, 34, PLUM_D, "tip", 14)
    c.text(274, tip_y + 20, "One-command deploy:   .\\deploy.ps1", 15, "#ffffff", bold=True)
    c.text(274, tip_y + 46, "automates steps 1–5 + the verification run above", 13, "#e0e0e0")
    # decorative flourish
    for dx in range(0, 720, 24):
        c.d.ellipse([c._p(156 + dx), c._p(tip_y + 58), c._p(158 + dx), c._p(tip_y + 60)],
                    fill="#6a4fbf")

    img.convert("RGB").resize((W, H), Image.LANCZOS).save(f"{OUT_DIR}/setup_flow.png")
    print("wrote", f"{OUT_DIR}/setup_flow.png")


if __name__ == "__main__":
    architecture()
    setup_flow()