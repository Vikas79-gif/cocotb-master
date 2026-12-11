"""Generate the two diagrams embedded in README.md (architecture + setup flow).

Run from anywhere:  .venv\\Scripts\\python.exe make_readme_images.py
Output: docs/images/cocotb_arch.png, docs/images/setup_flow.png

Renders at 2x and downsamples with a Lanczos filter so text and edges stay
crisp when the images are shrunk in the browser.
"""
import math
import os

from PIL import Image, ImageDraw, ImageFont

OUT_DIR = "docs/images"
K = 2  # supersampling factor


# ---------------------------------------------------------------- font
_FONT_CACHE = {}
_FONT_CANDIDATES = [
    ("C:/Windows/Fonts/segoeui.ttf", "C:/Windows/Fonts/segoeui-bold.ttf"),
]


def _font(size, bold=False):
    key = (size, bold)
    if key in _FONT_CACHE:
        return _FONT_CACHE[key]
    px = int(size * K)
    for regular, boldf in _FONT_CANDIDATES:
        path = boldf if bold else regular
        if os.path.exists(path):
            f = ImageFont.truetype(path, px)
            _FONT_CACHE[key] = f
            return f
    f = ImageFont.load_default(size=px)
    _FONT_CACHE[key] = f
    return f


# ---------------------------------------------------------------- palette
INK = "#eef1f8"
SUB = "#a6aec2"
LINE_GRAY = "#3a4358"
BG_TOP = "#1d2238"
BG_BOT = "#12141f"

INDIGO = "#4c6ef5"
INDIGO_D = "#364fb5"
GREEN = "#12b886"
GREEN_D = "#0b8564"
ORANGE = "#f76707"
ORANGE_D = "#d9480f"
AMBER = "#f5a524"
AMBER_D = "#f59f00"
PLUM = "#ae3ec9"
PLUM_D = "#862e66"

CARD_BUILD = "#242c52"
CARD_RUN = "#1d3a33"
CARD_OUT = "#3d331f"


# ---------------------------------------------------------------- canvas helpers
def _grad(d, W, H, top, bot):
    """Vertical gradient background (logical coords -> scaled)."""
    for y in range(H * K):
        t = y / (H * K - 1)
        c = tuple(int(top[i] + (bot[i] - top[i]) * t) for i in range(3))
        d.line([(0, y), (W * K, y)], fill=c)


class C:
    """Logical-coord wrapper over a scaled ImageDraw."""

    def __init__(self, d):
        self.d = d

    @staticmethod
    def _p(v):
        return int(v * K)

    def _pt(self, x, y):
        return self._p(x), self._p(y)

    def text(self, x, y, s, size, fill=INK, bold=False, anchor="la"):
        self.d.text(self._pt(x, y), s, font=_font(size, bold), fill=fill, anchor=anchor)

    def center_text(self, cx, cy, s, size, fill=INK, bold=False):
        self.text(cx, cy, s, size, fill, bold, anchor="mm")

    def line(self, x1, y1, x2, y2, color=LINE_GRAY, width=2):
        self.d.line([self._pt(x1, y1), self._pt(x2, y2)], fill=color, width=K * width)

    def rect(self, x, y, w, h, fill, outline=None, rad=16, width=2):
        self.d.rounded_rectangle(
            [self._p(x), self._p(y), self._p(x + w), self._p(y + h)],
            radius=self._p(rad),
            fill=fill,
            outline=outline,
            width=K * width if outline else 0,
        )

    def shadow(self, x, y, w, h, rad=16):
        layer = self.d
        off = [(10, 14, 35), (6, 9, 55), (3, 5, 70)]
        for ox, oy, a in off:
            layer.rounded_rectangle(
                [self._p(x + ox * 0.5), self._p(y + oy * 0.5),
                 self._p(x + w + ox * 0.5), self._p(y + h + oy * 0.5)],
                radius=self._p(rad), fill=(0, 0, 0, a)
            )

    def chip(self, x, y, w, h, fill, text, tsize, tfill="#ffffff"):
        self.rect(x, y, w, h, fill, rad=h // 2)
        self.center_text(x + w / 2, y + h / 2 + 1, text, tsize, tfill, bold=True)

    def pill_label(self, cx, cy, label, size=13, fill=SUB):
        tw = self.d.textlength(label, font=_font(size))
        pad, ph = 12 * K, 26 * K
        bx, by = int(cx * K - tw / 2 - pad), int(cy * K - ph / 2)
        self.d.rounded_rectangle(
            [bx, by, bx + tw + 2 * pad, by + ph],
            radius=ph // 2, fill="#20283e", outline=LINE_GRAY, width=K,
        )
        self.d.text((int(cx * K), int(cy * K)), label, font=_font(size), fill=fill, anchor="mm")

    def arrow(self, x1, y1, x2, y2, color=SUB, width=3, head=13):
        self.d.line([self._pt(x1, y1), self._pt(x2, y2)], fill=color, width=K * width)
        ang = math.atan2((y2 - y1) * K, (x2 - x1) * K)
        L = head * K
        ex, ey = self._p(x2), self._p(y2)
        self.d.polygon(
            [
                (ex, ey),
                (ex - L * math.cos(ang - 0.42), ey - L * math.sin(ang - 0.42)),
                (ex - L * math.cos(ang + 0.42), ey - L * math.sin(ang + 0.42)),
            ],
            fill=color,
        )


def _hex(color):
    color = color.lstrip("#")
    return tuple(int(color[i:i + 2], 16) for i in (0, 2, 4))


def new_canvas(W, H):
    os.makedirs(OUT_DIR, exist_ok=True)
    img = Image.new("RGBA", (W * K, H * K))
    d = ImageDraw.Draw(img, "RGBA")
    _grad(d, W, H, _hex(BG_TOP), _hex(BG_BOT))
    return img, d, C(d)


# ====================================================================
# 1) ARCHITECTURE
# ====================================================================
def architecture():
    W, H = 1240, 820
    img, d, c = new_canvas(W, H)

    c.center_text(W / 2, 40, "How cocotb runs a testbench on this setup", 30, INK, bold=True)
    c.center_text(W / 2, 74, "Python  ·  C++ GPI  ·  Icarus Verilog", 15, SUB)

    # --- main row ------------------------------------------------------
    y, h = 118, 150
    boxes = [
        (50, "Python testbench", "async tests,  dut.* access", INDIGO, INDIGO_D, "Py"),
        (460, "cocotb C++ libraries", "libgpi.dll + libgpi_impl_icarus_vpi.dll", GREEN, GREEN_D, "C++"),
        (870, "Icarus Verilog", "iverilog (compile)  +  vvp (run)", ORANGE, ORANGE_D, "RTL"),
    ]
    for x, title, sub, main, deep, tag in boxes:
        c.shadow(x, y, 320, h, rad=18)
        c.rect(x, y, 320, h, main, outline=deep, rad=18, width=2)
        c.chip(x + 20, y + 20, 44, 30, deep, tag, 14)
        c.text(x + 80, y + 22, title, 22, "#ffffff", bold=True)
        c.text(x + 24, y + 96, sub, 14, "#dbe4ff")

    # arrows between main boxes
    c.arrow(370, y + h // 2, 460, y + h // 2, color=SUB, width=3)
    c.pill_label(415, y + h // 2 - 20, "embeds Python")
    c.arrow(780, y + h // 2, 870, y + h // 2, color=SUB, width=3)
    c.pill_label(825, y + h // 2 - 20, "VPI calls")

    # --- HDL design (below Icarus) ------------------------------------
    hy = 310
    c.shadow(870, hy, 320, 92, rad=16)
    c.rect(870, hy, 320, 92, AMBER, outline=AMBER_D, rad=16, width=2)
    c.text(870 + 24, hy + 22, "your HDL design", 20, "#1a1a2e", bold=True)
    c.text(870 + 24, hy + 56, "counter · adder · matrix_mult (.sv / .v)", 14, "#3a2f10")
    c.line(1030, y + h, 1030, hy, color=ORANGE_D, width=3)

    # --- build chain card ---------------------------------------------
    by, bh = 452, 150
    c.shadow(50, by, 730, bh, rad=18)
    c.rect(50, by, 730, bh, CARD_BUILD, outline=INDIGO, rad=18, width=2)
    c.chip(74, by + 22, 128, 30, INDIGO, "build · one-time", 13)
    c.text(80, by + 66, "CMake + MinGW-clang (LLVM)   →   cocotb wheel + simulator.pyd", 15, INK)
    c.text(80, by + 96, "Patches:  CMakeLists.txt (MSVC guard)  +  GpiCommon.cpp ( <cstdlib> )", 14, SUB)
    # build produces the C++ libs
    c.arrow(460, by, 460, y + h, color=INDIGO_D, width=3)
    c.pill_label(460 - 8, by - 22, "produces", fill=INDIGO_D)

    # --- run card ------------------------------------------------------
    ry, rh = 640, 130
    c.shadow(50, ry, 380, rh, rad=18)
    c.rect(50, ry, 380, rh, CARD_RUN, outline=GREEN, rad=18, width=2)
    c.chip(74, ry + 22, 64, 30, GREEN, "run", 13)
    c.text(80, ry + 64, "python test_dff.py      (runner API)", 15, INK)
    c.text(80, ry + 92, "mingw32-make             (Makefile flow)", 14, SUB)
    # run kicks off the Python testbench
    c.arrow(240, ry, 240, y + h, color=GREEN_D, width=3)
    c.pill_label(150, ry - 24, "starts", fill=GREEN_D)

    # --- outputs card --------------------------------------------------
    oy, oh = 640, 130
    c.shadow(870, oy, 320, oh, rad=18)
    c.rect(870, oy, 320, oh, CARD_OUT, outline=AMBER_D, rad=18, width=2)
    c.chip(894, oy + 22, 88, 30, AMBER_D, "output", 13, tfill="#1a1a2e")
    c.text(894, oy + 64, "results.xml   (pass / fail)", 15, INK)
    c.text(894, oy + 92, "counter.fst   (waveform)", 14, SUB)
    c.line(1030, hy + 92, 1030, oy, color=AMBER_D, width=3)

    img.convert("RGB").resize((W, H), Image.LANCZOS).save(f"{OUT_DIR}/cocotb_arch.png")
    print("wrote", f"{OUT_DIR}/cocotb_arch.png")


# ====================================================================
# 2) SETUP FLOW
# ====================================================================
def setup_flow():
    W, H = 960, 780
    img, d, c = new_canvas(W, H)

    c.center_text(W / 2, 38, "Setup procedure  ·  all steps verified working", 26, INK, bold=True)
    c.center_text(W / 2, 70, "Windows 11  x86_64  ·  free MinGW toolchain (no MSVC required)", 14, SUB)

    steps = [
        ("Install simulators & tools", "winget install Icarus.Verilog · Kitware.CMake · MartinStorsjo.LLVM-MinGW.UCRT", INDIGO, INDIGO_D),
        ("Create the venv", ".venv\\Scripts\\python.exe  (Python 3.14)   +   pip install cmake ninja scikit-build-core", GREEN, GREEN_D),
        ("Apply MinGW patches", "CMakeLists.txt → MSVC guard      |      GpiCommon.cpp → #include <cstdlib>", ORANGE, ORANGE_D),
        ("Build & install cocotb", "CC=gcc  CXX=g++  CMAKE_GENERATOR=“MinGW Makefiles”   →   pip install .", AMBER_D, ORANGE_D),
        ("Copy MinGW runtime DLLs", "libc++.dll · libunwind.dll   →   .venv\\...\\cocotb\\libs\\   (else “DLL load failed”)", PLUM, PLUM_D),
        ("Run a testbench", "python examples\\simple_dff\\test_dff.py   →   TESTS=1 PASS=1", GREEN, GREEN_D),
    ]

    x, cardw = 150, 760
    y = 100
    gap = 92
    for i, (title, detail, main, deep) in enumerate(steps):
        n = str(i + 1)
        # connector
        if i < len(steps) - 1:
            c.line(x - 44, y + 34, x - 44, y + 34 + gap - 68, color=LINE_GRAY, width=3)
        # number badge
        c.shadow(x - 62, y, 44, 44, rad=22)
        c.d.ellipse([c._p(x - 62), c._p(y), c._p(x - 62 + 44), c._p(y + 44)], fill=deep)
        c.center_text(x - 62 + 22, y + 24, n, 20, "#ffffff", bold=True)
        # card
        c.shadow(x, y, cardw, 68, rad=14)
        c.rect(x, y, cardw, 68, "#1b2032", outline=main, rad=14, width=2)
        c.rect(x, y, 8, 68, main, rad=4)  # left accent bar
        c.text(x + 28, y + 12, title, 19, INK, bold=True)
        c.text(x + 28, y + 40, detail, 13, SUB)
        y += gap

    # tip banner
    c.shadow(100, y + 6, 760, 74, rad=14)
    c.rect(100, y + 6, 760, 74, "#2c2444", outline=PLUM, rad=14, width=2)
    c.chip(124, y + 24, 120, 34, PLUM, "tip", 14)
    c.text(124 + 140, y + 20, "One-command deploy:   .\\deploy.ps1", 15, INK, bold=True)
    c.text(124 + 140, y + 46, "automates steps 1–5 + the verification run above", 13, SUB)

    img.convert("RGB").resize((W, H), Image.LANCZOS).save(f"{OUT_DIR}/setup_flow.png")
    print("wrote", f"{OUT_DIR}/setup_flow.png")


if __name__ == "__main__":
    architecture()
    setup_flow()
