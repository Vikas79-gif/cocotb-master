**cocotb** is a framework empowering users to write VHDL and Verilog testbenches in Python.

[![Documentation Status](https://readthedocs.org/projects/cocotb/badge/?version=development)](https://docs.cocotb.org/en/stable/)
[![PyPI](https://img.shields.io/pypi/dm/cocotb.svg?label=PyPI%20downloads)](https://pypi.org/project/cocotb/)

* Check out the [tutorial](https://docs.cocotb.org/en/stable/first_steps.html)
* Read the [docs](https://docs.cocotb.org/en/stable/)
* Find more info in the [wiki](https://github.com/cocotb/cocotb/wiki)
* [Ask a question](https://github.com/cocotb/cocotb/discussions)
* [Raise a bug / request an enhancement](https://github.com/cocotb/cocotb/issues/new)

---

## How it works

cocotb bridges the gap between your **HDL design** and **Python test code**. During
simulation, `vvp` (Icarus Verilog) loads the cocotb C++ libraries, which embed a
Python interpreter and expose your signals over the **VPI** interface:

```
   ┌─────────────────┐        ┌──────────────────────┐        ┌──────────────────┐
   │ Python testbench │───────▶│ cocotb C++ libraries │───────▶│ Icarus Verilog   │
   │  async tests,    │        │  libgpi.dll +         │  VPI   │  iverilog + vvp │
   │  dut.* access    │        │  gpi_impl_icarus_vpi  │        │                  │
   └─────────────────┘        └──────────────────────┘        └────────┬─────────┘
                                                                        │ simulates
                                                                        ▼
                                                              ┌──────────────────┐
                                                              │  your HDL design  │
                                                              │  (.sv / .v)      │
                                                              └──────────────────┘
```

A full testbench run produces `results.xml` (pass/fail report) and an
`*.fst` waveform file you can open in [GTKWave](https://github.com/gtkwave/gtkwave).

![cocotb architecture](docs/images/cocotb_arch.png)

## What this repository is

This is a **fully set-up, buildable copy of cocotb 2.2.0 for Windows**.
The stock cocotb build assumes MSVC; this copy ships two small patches plus helper
scripts so it builds with a free MinGW-Clang toolchain, and it is verified working
with Icarus Verilog (see the *Verification results* table at the end).

![Setup flow](docs/images/setup_flow.png)

| Component | Version / location |
|---|---|
| cocotb | **2.2.0** (this source tree, built into `.venv`) |
| Python | 3.14.4 in `.venv\` (3.11 also works) |
| Icarus Verilog | 12.0 — `C:\iverilog\bin` (`iverilog`, `vvp`, `gtkwave`) |
| Compiler | LLVM-MinGW 23.1.7 (clang/gcc, UCRT) — installed via `winget` |
| CMake | 4.4.4 — `C:\Program Files\CMake\bin` |
| Waveform viewer | [GTKWave](https://github.com/gtkwave/gtkwave) ships with Icarus at `C:\iverilog\gtkwave\bin` |

### What is patched vs. upstream cocotb

Two source patches make the MinGW build work (they are no-ops for MSVC users):

1. **`CMakeLists.txt`** — the MSVC-only compiler flags (`/W3`, `/MD`, …) are now
   guarded behind `if(WIN32 AND MSVC)`, so MinGW-clang compiles with its own flags.
2. **`src/cocotb/share/lib/gpi/GpiCommon.cpp`** — added the missing
   `#include <cstdlib>` (`getenv`/`exit` were only visible transitively under MSVC).

Plus two runtime pieces that are *not* source changes:

3. **`libc++.dll` / `libunwind.dll`** — copied from the MinGW bin dir into
   `.venv\Lib\site-packages\cocotb\libs\` so the built DLLs can load.
4. **`activate_env.ps1`, `verify_setup.ps1`, `SETUP.md`** — convenience helpers
   (activation, one-command health check, and full write-up).

## Setup procedure (from scratch)

Everything below was executed and verified on **Windows 11 x86_64**.
If you only want to *use* the existing `.venv`, skip to [Daily use](#daily-use).

### 1. Install simulators and tools

From PowerShell (or the Windows Store app *App Installer* for `winget`):

```powershell
winget install --source winget --id Icarus.Verilog --accept-package-agreements --silent
winget install --source winget --id Kitware.CMake  --accept-package-agreements --silent
winget install --source winget --id MartinStorsjo.LLVM-MinGW.UCRT --accept-package-agreements --silent
```

That gives you:

- `C:\iverilog\bin\iverilog.exe` / `vvp.exe` — the simulator
- `C:\Program Files\CMake\bin\cmake.exe`
- `…\MartinStorsjo.LLVM-MinGW.UCRT_*\llvm-mingw-*\bin\` — `gcc.exe`, `g++.exe`,
  `dlltool.exe`, `mingw32-make.exe`

### 2. Create the Python environment

```powershell
cd C:\cocotb-master
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install cmake ninja scikit-build-core
```

### 3. Apply the MinGW patches

Already present in this repository — reapply only if you re-clone upstream cocotb:

```diff
# CMakeLists.txt
-if(WIN32)
+project(cocotb LANGUAGES CXX)
+
+if(WIN32 AND MSVC)
     set(ENV{CFLAGS} "")
     ...
-    set(CMAKE_CXX_FLAGS_MINSIZEREL ... FORCE)
-endif()
-
-project(cocotb LANGUAGES CXX)
+endif()
```

```diff
# src/cocotb/share/lib/gpi/GpiCommon.cpp
 #include <algorithm>
+#include <cstdlib>
 #include <map>
```

### 4. Build and install cocotb

Build with the MinGW compiler and the MinGW Makefiles generator:

```powershell
# one-shot (PowerShell): append the toolchain to PATH, then build
$mingw = (Get-ChildItem "$env:LOCALAPPDATA\Microsoft\WinGet\Packages" -Recurse -Filter g++.exe |
          Where-Object { $_.FullName -like '*llvm-mingw*\bin*g++.exe' } |
          Select-Object -First 1).DirectoryName
$env:PATH = "C:\iverilog\bin;C:\Program Files\CMake\bin;$mingw;" + $env:PATH
$env:CC = "$mingw\gcc.exe"; $env:CXX = "$mingw\g++.exe"
$env:CMAKE_GENERATOR = "MinGW Makefiles"
.\.venv\Scripts\python.exe -m pip install .
```

> Bash equivalent (Git Bash):
> ```bash
> export CC="$MINGW/gcc.exe" CXX="$MINGW/g++.exe" CMAKE_GENERATOR="MinGW Makefiles"
> ./.venv/Scripts/pip.exe install .
> ```

### 5. Copy the MinGW runtime DLLs

```powershell
Copy-Item "$mingw\libc++.dll" "$mingw\libunwind.dll" ".\.venv\Lib\site-packages\cocotb\libs\"
```

Without this, `import cocotb` fails with
`ImportError: DLL load failed while importing simulator`.

### 6. Verify

```powershell
.\.venv\Scripts\python.exe -c "import cocotb; print(cocotb.__version__)"
.\verify_setup.ps1          # runs the simple_dff testbench end-to-end
```

You should see:

```
cocotb 2.2.0
TESTS=1 PASS=1 FAIL=0 SKIP=0
Setup verified: cocotb + Icarus Verilog running testbenches successfully.
```

## Daily use

```powershell
cd C:\cocotb-master
. .\activate_env.ps1        # venv + iverilog + toolchain on PATH for this shell
```

**Option A — Python runner (no make needed), recommended:**

```powershell
cd examples\simple_dff
python test_dff.py          # runs 1 test, prints a results table
```

Same pattern works for `examples\adder\tests` and `examples\matrix_multiplier\tests`
(each has an `if __name__ == "__main__":` runner entry point).

**Option B — Makefile flow:**

```powershell
cd examples\first_steps
$env:PYTHONPATH = ".venv\Lib\site-packages"   # or just use activate_env.ps1
mingw32-make                              # 8 tests, all pass
```

Then open the waveform:

```powershell
C:\iverilog\gtkwave\bin\gtkwave.exe sim_build\counter.fst
```

### Writing your own testbench

1. Create a Verilog design and a Python module with `@cocotb.test()` coroutines
   (see `examples\first_steps\counter.sv` + `counter_tests.py` for a complete example).
2. Run it with:

```python
from pathlib import Path
from cocotb_tools.runner import get_runner

runner = get_runner("icarus")
runner.build(sources=[Path("my_design.sv")], hdl_toplevel="my_top", timescale=("1", "ns"))
runner.test(hdl_toplevel="my_top", test_module="my_tests", waves=True)
```

## Verification results (2026-12-11)

All four runnable examples executed on this setup against Icarus Verilog 12.0:

| Example | Flow | Result |
|---|---|---|
| `examples\simple_dff` | Python runner | **1/1 PASS** |
| `examples\first_steps` | Makefile + Icarus | **8/8 PASS** |
| `examples\adder` | Python runner | **2/2 PASS** |
| `examples\matrix_multiplier` | Python runner | **1/1 PASS** (3000 randomized vectors) |

Example output from a passing run:

```
   0.00ns INFO     cocotb.initialize                  Initialized cocotb v2.2.0
   0.00ns INFO     cocotb.initialize                  Running on Icarus Verilog version 12.0 (devel)
   528.01ns INFO   cocotb.regression                  *********************************************************************************************
                                                        ** TESTS=8 PASS=8 FAIL=0 SKIP=0   528.01   0.29   1827.74 **
                                                        *********************************************************************************************
```

Notes:

- **VHDL** examples (`simple_dff` vhdl, `mixed_language`, `adder` vhdl) need a
  VHDL-capable simulator (GHDL, NVC, or ModelSim) — Icarus Verilog is Verilog-only.
- cocotb's own test suite (`run_tests.py`) needs GNU Make ≥ 4 and pytest; the venv
  already has pytest, and `mingw32-make` from the toolchain drives the Makefiles.

## Deployment

Two supported ways to get this working build onto a (new) machine or into a
team's environment.

### Option A — Scripted deploy from source (`deploy.ps1`)

`deploy.ps1` performs the whole "Setup procedure (from scratch)" above in one
command. The two MinGW source patches are **already committed in this
repository**, so a fresh clone needs no manual patching — the script just
verifies the patches are present as a guard against unpatched upstream source.

```powershell
git clone https://github.com/Vikas79-gif/cocotb-master.git
cd cocotb-master
.\deploy.ps1
```

The script is idempotent: tools that are already installed are detected and
skipped, and an existing `.venv` is reused. It ends by running
`verify_setup.ps1`, so a successful run ends with

```
Setup verified: cocotb + Icarus Verilog running testbenches successfully.
```

What it does, in order:

1. `winget install` for Icarus Verilog, CMake and LLVM-MinGW UCRT (skipped when
   already present).
2. Create `.\.venv` if missing.
3. `pip install cmake ninja scikit-build-core`.
4. Verify the `CMakeLists.txt` MSVC-guard and `GpiCommon.cpp` `<cstdlib>`
   patches are present.
5. Build & install cocotb (`CC`/`CXX` → MinGW gcc/g++,
   `CMAKE_GENERATOR=MinGW Makefiles`).
6. Copy `libc++.dll` + `libunwind.dll` into
   `.venv\Lib\site-packages\cocotb\libs\`.
7. Run `verify_setup.ps1`.

Prerequisites: Windows 10/11 with `winget` and a `python` on PATH
(3.11–3.14). Run it from a *fresh* shell — `iverilog` may be missing from a
shell that was open before the installs.

### Option B — Distribute a prebuilt wheel

Building the C++ extension is the slow, toolchain-dependent part; everyone
else doesn't need MinGW. Build a wheel once on a machine that can, then ship
only the wheel:

```powershell
# on the build machine (needs the MinGW toolchain + venv from the setup section)
.\.venv\Scripts\python.exe -m pip wheel . -w dist/ --no-deps
# -> dist\cocotb-2.2.0.dev1+<gitsha>-cp314-cp314-win_amd64.whl
```

On the target machine — only a simulator and Python are required:

```powershell
winget install --source winget --id Icarus.Verilog --accept-package-agreements --silent
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install dist\cocotb-*.whl
```

The two MinGW runtime DLLs (`libc++.dll`, `libunwind.dll`) are *not* inside
the wheel — copy them next to the installed package:

```powershell
Copy-Item "path\to\libc++.dll" "path\to\libunwind.dll" ".\.venv\Lib\site-packages\cocotb\libs\"
```

then verify with `.\verify_setup.ps1` (or a quick
`.\.venv\Scripts\python.exe -c "import cocotb; print(cocotb.__version__)"`).

Wheel caveats:

- **Version-tagged** — `cp314-win_amd64` wheels only install on
  CPython 3.14 x86_64. For other Python versions, rebuild the wheel on a
  matching interpreter (`pip wheel` tags the wheel with the building
  interpreter).
- **Not redistributable** — this is a local build of upstream cocotb, not an
  artifact intended for PyPI; share it inside your team only.

## Troubleshooting

| Symptom | Fix |
|---|---|
| `ImportError: DLL load failed while importing simulator` | Step 5 not done — copy `libc++.dll` + `libunwind.dll` into `.venv\Lib\site-packages\cocotb\libs\` |
| `clang-23: error: no such file or directory: '/W3'` | `CMakeLists.txt` patch missing, or `CC`/`CXX` still pointing at MSVC |
| `error: use of undeclared identifier 'getenv'` | `GpiCommon.cpp` `<cstdlib>` patch missing |
| `nmake` / `NMake Makefiles` errors | Set `CMAKE_GENERATOR="MinGW Makefiles"` before building |
| `ModuleNotFoundError: No module named 'pygpi'` (Makefile flow) | Set `PYTHONPATH` to the venv's `Lib\site-packages` (or use `activate_env.ps1`) |
| `iverilog` not found | `C:\iverilog\bin` is not on PATH (a *new* shell is needed after winget's PATH change) |
| `adder` Makefile: "No rule to make target .../adder.sv" | Use the Python runner (`python test_adder.py`) instead — git-bash's `$PWD` breaks `$(PWD)` in that Makefile |

## Repository layout (setup-specific)

```
C:\cocotb-master\
├── SETUP.md               # detailed write-up of this setup
├── deploy.ps1             # one-shot fresh-machine deployment (winget + venv + build + verify)
├── activate_env.ps1       # one-line environment activation (venv + toolchain + iverilog)
├── verify_setup.ps1       # end-to-end health check
├── make_readme_images.py  # regenerates docs/images/*.png
├── dist/                  # prebuilt wheels (git-ignored; produced by the wheel step in "Deployment")
├── CMakeLists.txt         # patched (MSVC guard)
├── src/cocotb/share/lib/gpi/GpiCommon.cpp   # patched (<cstdlib>)
└── docs/images/           # diagram sources for this README
```
