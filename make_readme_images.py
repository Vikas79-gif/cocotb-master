"""Generate the two diagrams embedded in README.md (architecture + setup flow).

Run from anywhere:  .venv\\Scripts\\python.exe make_readme_images.py
Output: docs/images/cocotb_arch.png, docs/images/setup_flow.png
"""
from PIL import Image, ImageDraw, ImageFont

OUT_DIR = "docs/images"
import os

os.makedirs(OUT_DIR, exist_ok=True)
FONT = {s: ImageFont.load_default(size=s) for s in (15, 18, 20, 22, 26, 28)}


def rbox(d, x, y, w, h, fill, outline, text, fs, text_color="white", r=14):
    d.rounded_rectangle([x, y, x + w, y + h], radius=r, fill=fill, outline=outline, width=2)
    tw = d.textlength(text, font=FONT[fs])
    d.text((x + (w - tw) / 2, y + (h - fs * 1.5) / 2), text, font=FONT[fs], fill=text_color)


def arrow(d, x1, y1, x2, y2, color="black", w=3, label=None):
    d.line([(x1, y1), (x2, y2)], fill=color, width=w)
    import math
    ang = math.atan2(y2 - y1, x2 - x1)
    L = 14
    d.polygon(
        [
            (x2, y2),
            (x2 - L * math.cos(ang - 0.4), y2 - L * math.sin(ang - 0.4)),
            (x2 - L * math.cos(ang + 0.4), y2 - L * math.sin(ang + 0.4)),
        ],
        fill=color,
    )
    if label:
        d.text(((x1 + x2) / 2 - 30, (y1 + y2) / 2 - 24), label, font=FONT[15], fill="#444")


# ---------------------------------------------------------------- architecture
W, H = 1200, 760
img = Image.new("RGB", (W, H), "#f8f9fb")
d = ImageDraw.Draw(img)
d.text((W // 2 - 260, 20), "How cocotb runs a testbench on this setup", font=FONT[28], fill="#1a1a2e")

# Row 1: three main boxes
y1, h1 = 90, 130
rbox(d, 40, y1, 300, h1, "#3b5bdb", "#1e3a8a", "Python testbench", 22)
d.text((40 + 150 - 80, y1 + 110 - 30), "async tests, dut.* access", font=FONT[15], fill="white")

rbox(d, 450, y1, 300, h1, "#098757", "#065f46", "cocotb C++ libraries", 22)
d.text((450 + 150 - 95, y1 + 110 - 30), "libgpi.dll + libgpi_impl_icarus_vpi.dll", font=FONT[15], fill="white")

rbox(d, 860, y1, 300, h1, "#e8590c", "#ba4a00", "Icarus Verilog", 22)
d.text((860 + 150 - 80, y1 + 110 - 30), "iverilog (compile) + vvp (run)", font=FONT[15], fill="white")

arrow(d, 340, y1 + h1 // 2, 450, y1 + h1 // 2, label="embeds Python")
arrow(d, 750, y1 + h1 // 2, 860, y1 + h1 // 2, label="VPI calls")
d.text((375, y1 + h1 // 2 - 44), "embeds", font=FONT[15], fill="#444")
d.text((785, y1 + h1 // 2 - 44), "VPI", font=FONT[15], fill="#444")

# Row 2: RTL design box under Icarus
y2, h2 = 290, 90
rbox(d, 860, y2, 300, h2, "#f58f1d", "#e8590c", "your HDL design", 20, text_color="#1a1a2e")
d.text((860 + 150 - 90, y2 + 90 - 34), "(.sv / .v counter, adder, ...)", font=FONT[15], fill="#1a1a2e")
d.line([(1010, y1 + h1), (1010, y2)], fill="#e8590c", width=3)

# Row 3: build chain
y3, h3 = 440, 110
d.rounded_rectangle([40, y3, 780, y3 + h3], radius=14, fill="#e7f0fd", outline="#3b5bdb", width=2)
d.text((60, y3 + 14), "Build chain (one-time)", font=FONT[18], fill="#1e3a8a")
d.text((60, y3 + 48), "CMake + MinGW-clang (LLVM)  ->  cocotb wheel + .pyd", font=FONT[15], fill="#333")
d.text((60, y3 + 76), "Patches: CMakeLists.txt (MSVC guard) + GpiCommon.cpp (<cstdlib>)", font=FONT[15], fill="#333")
arrow(d, 600, y3, 600, y2, label=None)

# Row 4: outputs
y4, h4 = 600, 110
d.rounded_rectangle([860, y4, 1160, y4 + h4], radius=14, fill="#fff3d6", outline="#e8590c", width=2)
d.text((880, y4 + 14), "Outputs", font=FONT[18], fill="#ba4a00")
d.text((880, y4 + 48), "results.xml (pass/fail)", font=FONT[15], fill="#333")
d.text((880, y4 + 76), "counter.fst waveform", font=FONT[15], fill="#333")
arrow(d, 1010, y2 + h2, 1010, y4)

d.rounded_rectangle([40, y4, 400, y4 + h4], radius=14, fill="#e6fcf5", outline="#098757", width=2)
d.text((60, y4 + 14), "Run", font=FONT[18], fill="#065f46")
d.text((60, y4 + 48), "python test_dff.py   (runner API)", font=FONT[15], fill="#333")
d.text((60, y4 + 76), "mingw32-make   (Makefile flow)", font=FONT[15], fill="#333")
arrow(d, 220, y4, 450, y1 + h1, label=None)

img.save(f"{OUT_DIR}/cocotb_arch.png")
print("wrote", f"{OUT_DIR}/cocotb_arch.png")

# ---------------------------------------------------------------- setup flow
W2, H2 = 900, 700
img2 = Image.new("RGB", (W2, H2), "#f8f9fb")
d2 = ImageDraw.Draw(img2)
d2.text((W2 // 2 - 200, 18), "Setup procedure (all verified working)", font=FONT[26], fill="#1a1a2e")

steps = [
    ("1", "Install simulators & tools (winget)", "winget install Icarus.Verilog / Kitware.CMake / MartinStorsjo.LLVM-MinGW.UCRT", "#3b5bdb"),
    ("2", "Create the venv", ".venv\\Scripts\\python.exe  (Python 3.14)  +  pip install cmake ninja scikit-build-core", "#098757"),
    ("3", "Apply MinGW patches", "CMakeLists.txt -> MSVC guard   |   GpiCommon.cpp -> #include <cstdlib>", "#e8590c"),
    ("4", "Build & install cocotb", "CC=gcc CXX=g++  CMAKE_GENERATOR=\"MinGW Makefiles\"  pip install .", "#f58f1d"),
    ("5", "Copy MinGW runtime DLLs", "libc++.dll, libunwind.dll  ->  .venv\\...\\cocotb\\libs\\   (otherwise 'DLL load failed')", "#862e66"),
    ("6", "Run a testbench", "python examples\\simple_dff\\test_dff.py   ->   TESTS=1 PASS=1", "#1a1a2e"),
]
y = 80
for n, title, detail, color in steps:
    d2.ellipse([50, y + 10, 90, y + 50], fill=color)
    tw = d2.textlength(n, font=FONT[22])
    d2.text((70 - tw / 2, y + 17), n, font=FONT[22], fill="white")
    d2.rounded_rectangle([110, y, 850, y + 80], radius=12, fill="white", outline=color, width=2)
    d2.text((130, y + 12), title, font=FONT[20], fill="#1a1a2e")
    d2.text((130, y + 46), detail, font=FONT[15], fill="#555")
    if n != "6":
        d2.line([(70, y + 50), (70, y + 110)], fill="#999", width=3)
    y += 100

img2.save(f"{OUT_DIR}/setup_flow.png")
print("wrote", f"{OUT_DIR}/setup_flow.png")
