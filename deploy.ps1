# deploy.ps1 -- deploy the patched cocotb build to a fresh Windows machine (or this one).
#
# What it does, in order:
#   1. Installs the simulator + toolchain via winget (Icarus Verilog, CMake, LLVM-MinGW UCRT),
#      skipping any that are already present.
#   2. Creates a Python virtual environment at .\.venv if it doesn't exist.
#   3. Installs the Python build dependencies (cmake, ninja, scikit-build-core).
#   4. Verifies the two MinGW source patches are present (they are already committed in
#      this repository, so a fresh clone needs no manual patching -- this step only guards
#      against someone pointing the script at unpatched upstream source).
#   5. Builds and installs cocotb with the MinGW toolchain.
#   6. Copies the MinGW runtime DLLs next to the installed package so `import cocotb` works.
#   7. Runs verify_setup.ps1 as an end-to-end health check.
#
# Usage (from the repository root, e.g. C:\cocotb-master):
#   .\deploy.ps1
#
# Notes:
#   - Requires winget (built into recent Windows 10/11; see the "App Installer" in the Store
#     on older systems).
#   - Run from a *fresh* shell after first install; winget PATH changes only apply to new
#     processes, so `iverilog` may not be found in a shell that was already open.

$ErrorActionPreference = "Stop"
$envRoot = Split-Path -Parent $MyInvocation.MyCommand.Path   # directory containing this script

Write-Host "=== cocotb deployment from: $envRoot ===" -ForegroundColor Cyan

# ---------------------------------------------------------------- 1. Install tools
function Test-Tool {
    param([string]$id, [string]$desc)
    # Best-effort existence probes; winget ids -> known install locations.
    switch ($id) {
        'Icarus.Verilog'                 { $ok = Test-Path "C:\iverilog\bin\iverilog.exe" }
        'Kitware.CMake'                  { $ok = Test-Path "C:\Program Files\CMake\bin\cmake.exe" }
        'MartinStorsjo.LLVM-MinGW.UCRT'  { $ok = $null -ne (Get-MinGWBin) }
        default                          { $ok = $false }
    }
    if ($ok) {
        Write-Host "  [ok] $desc already present -- skipping."
    } else {
        Write-Host "  [..] Installing $desc ..."
        winget install --source winget --id $id --accept-package-agreements --silent
        if ($LASTEXITCODE -ne 0) { throw "winget install $id failed." }
    }
}

function Get-MinGWBin {
    # Locate the LLVM-MinGW UCRT bin directory (versioned folder name changes over time).
    $hit = Get-ChildItem "$env:LOCALAPPDATA\Microsoft\WinGet\Packages" -Recurse -Filter g++.exe `
        -ErrorAction SilentlyContinue |
        Where-Object { $_.FullName -like '*llvm-mingw*\bin\g++.exe' } |
        Select-Object -First 1
    if ($hit) { return $hit.DirectoryName }
    return $null
}

Write-Host "`n[1/7] Installing simulators & toolchain (idempotent) ..."
Test-Tool 'Icarus.Verilog'                 'Icarus Verilog (simulator)'
Test-Tool 'Kitware.CMake'                  'CMake'
$mingw = Get-MinGWBin
if (-not $mingw) {
    Test-Tool 'MartinStorsjo.LLVM-MinGW.UCRT' 'LLVM-MinGW UCRT (gcc/g++/make)'
    $mingw = Get-MinGWBin
    if (-not $mingw) { throw "Could not locate the LLVM-MinGW toolchain after install." }
}
Write-Host "  MinGW toolchain: $mingw"

# Refresh PATH for this process from here on.
$env:PATH = "C:\iverilog\bin;C:\Program Files\CMake\bin;$mingw;" + $env:PATH

# ---------------------------------------------------------------- 2. Virtual environment
Write-Host "`n[2/7] Ensuring Python virtual environment at .\.venv ..."
$py = "$envRoot\.venv\Scripts\python.exe"
if (-not (Test-Path $py)) {
    & python -m venv "$envRoot\.venv"
    if ($LASTEXITCODE -ne 0) { throw "Failed to create the virtual environment." }
}
Write-Host "  $($envRoot + '\.venv')"

# ---------------------------------------------------------------- 3. Build dependencies
Write-Host "`n[3/7] Installing Python build dependencies ..."
& $py -m pip install --quiet --upgrade pip
& $py -m pip install --quiet cmake ninja scikit-build-core

# ---------------------------------------------------------------- 4. Verify source patches
Write-Host "`n[4/7] Verifying MinGW source patches are present ..."
$cmakeList = "$envRoot\CMakeLists.txt"
$gpi       = "$envRoot\src\cocotb\share\lib\gpi\GpiCommon.cpp"
$cmakeText = Get-Content $cmakeList -Raw
$gpiText   = Get-Content $gpi -Raw
if ($cmakeText -notmatch 'WIN32 AND MSVC') {
    throw "CMakeLists.txt is missing the 'if(WIN32 AND MSVC)' guard. This script expects the patched tree from this repository."
}
if ($gpiText -notmatch '<cstdlib>') {
    throw "GpiCommon.cpp is missing '#include <cstdlib>'. This script expects the patched tree from this repository."
}
Write-Host "  Both patches present (already committed in this repository)."

# ---------------------------------------------------------------- 5. Build & install
Write-Host "`n[5/7] Building & installing cocotb with MinGW ..."
$env:CC               = "$mingw\gcc.exe"
$env:CXX              = "$mingw\g++.exe"
$env:CMAKE_GENERATOR  = "MinGW Makefiles"
& $py -m pip install --quiet .
if ($LASTEXITCODE -ne 0) { throw "pip install . failed." }
Write-Host "  cocotb installed into the venv."

# ---------------------------------------------------------------- 6. Copy runtime DLLs
Write-Host "`n[6/7] Copying MinGW runtime DLLs next to the installed package ..."
$libs = "$envRoot\.venv\Lib\site-packages\cocotb\libs"
if (-not (Test-Path $libs)) { New-Item -ItemType Directory -Path $libs -Force | Out-Null }
Copy-Item "$mingw\libc++.dll" "$mingw\libunwind.dll" $libs
Write-Host "  Copied libc++.dll + libunwind.dll -> $libs"

# ---------------------------------------------------------------- 7. Verify
Write-Host "`n[7/7] Running end-to-end verification (verify_setup.ps1) ..."
& "$envRoot\verify_setup.ps1"
if ($LASTEXITCODE -ne 0) { throw "Verification FAILED." }

Write-Host "`n=== Deployment complete. To start a session:  . .\activate_env.ps1 ===" -ForegroundColor Green
