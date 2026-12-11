# cocotb 2.2.0 — Windows Setup (completed 2026-12-11)

This folder contains the cocotb source tree, fully built and verified working.

## What was installed

| Tool | Location | Purpose |
|---|---|---|
| Python 3.14 venv | `.venv\` | Runs cocotb and testbenches |
| cocotb 2.2.0 (built from this source) | `.venv\Lib\site-packages\cocotb` | The verification framework |
| Icarus Verilog 12.0 | `C:\iverilog\bin` | Digital simulator (also on user PATH) |
| LLVM-MinGW (clang/gcc 23.1.7) | `%LOCALAPPDATA%\Microsoft\WinGet\Packages\MartinStorsjo.LLVM-MinGW.UCRT_*\llvm-mingw-*\bin` | C++ toolchain used to build cocotb (on user PATH) |
| CMake 4.4.4 | `C:\Program Files\CMake\bin` | Build system (also pip package in venv) |

## Source patches applied (required for MinGW builds)

1. `CMakeLists.txt` — MSVC-only compiler flags (`/W3`, `/MD`...) are now set only
   when `MSVC` is detected, so MinGW GCC/Clang can build. `project()` moved above
   the flag block so `MSVC` is defined when checked.
2. `src/cocotb/share/lib/gpi/GpiCommon.cpp` — added missing `#include <cstdlib>`
   (`exit`/`getenv` were relied on transitively before).
3. `.venv\Lib\site-packages\cocotb\libs\` — copied `libc++.dll` and `libunwind.dll`
   from the MinGW toolchain (MinGW-built DLLs need them at load time).

## How to use

```powershell
# Activate the environment (venv + simulator + toolchain on PATH)
cd C:\cocotb-master
. .\activate_env.ps1

# Quick end-to-end check
. .\verify_setup.ps1

# Run an example with the Python runner (no make needed)
cd examples\simple_dff
python test_dff.py

# Or the Makefile-based flow
cd examples\first_steps
mingw32-make   # needs $env:PYTHONPATH set to .venv\Lib\site-packages (activate_env.ps1 does it)
```

## Verification results (2026-12-11)

| Example | Flow | Result |
|---|---|---|
| `examples\simple_dff` | Python runner | **1/1 PASS** |
| `examples\first_steps` | Makefile + Icarus | **8/8 PASS** |
| `examples\adder` | Python runner | **2/2 PASS** |
| `examples\matrix_multiplier` | Python runner | **1/1 PASS** (3000 randomized vectors) |

Notes:
- VHDL examples (`simple_dff` vhdl, `mixed_language`, `adder` vhdl) need a VHDL-capable
  simulator (GHDL/NVC/ModelSim) — Icarus Verilog is Verilog-only.
- cocotb's own test suite (`run_tests.py`) needs GNU Make ≥ 4 and pytest;
  the venv has pytest. `mingw32-make` from the MinGW toolchain works for the Makefile flow.
