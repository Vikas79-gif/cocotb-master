# cocotb development environment for C:\cocotb-master
# Usage:  . .\activate_env.ps1
# Activates the venv and puts the simulator + toolchain on PATH for this session.

$envRoot = "C:\cocotb-master"

# Python virtual environment
& "$envRoot\.venv\Scripts\Activate.ps1"

# Icarus Verilog (simulator)
$env:PATH = "C:\iverilog\bin;" + $env:PATH

# LLVM-MinGW toolchain used to build cocotb (gcc/g++/dlltool/mingw32-make)
$mingw = "$env:LOCALAPPDATA\Microsoft\WinGet\Packages\MartinStorsjo.LLVM-MinGW.UCRT_Microsoft.Winget.Source_8wekyb3d8bbwe\llvm-mingw-20261202-ucrt-x86_64\bin"
if (Test-Path $mingw) { $env:PATH = "$mingw;" + $env:PATH }

# CMake
if (Test-Path "C:\Program Files\CMake\bin") { $env:PATH = "C:\Program Files\CMake\bin;" + $env:PATH }

# Make the venv's site-packages importable by the simulator-embedded interpreter
# (only needed for the Makefile-based flow; the Python runner sets this itself).
$env:PYTHONPATH = "$envRoot\.venv\Lib\site-packages"

Write-Host "cocotb environment active: $(cocotb-config --version) / Python $(& python --version)"
