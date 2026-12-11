# Quick end-to-end check of the cocotb setup in C:\cocotb-master.
# Runs the simple_dff example through cocotb's Python runner + Icarus Verilog.
$ErrorActionPreference = "Stop"
$envRoot = "C:\cocotb-master"

$env:PATH = "C:\iverilog\bin;$env:PATH"
$env:SIM = "icarus"
$env:TOPLEVEL_LANG = "verilog"

Write-Host "== Tool versions =="
& "$envRoot\.venv\Scripts\python.exe" --version
Push-Location "$envRoot\examples\simple_dff"
try {
    & "$envRoot\.venv\Scripts\python.exe" test_dff.py
    if ($LASTEXITCODE -ne 0) { throw "simple_dff example FAILED" }
    Write-Host "`nSetup verified: cocotb + Icarus Verilog running testbenches successfully." -ForegroundColor Green
} finally {
    Pop-Location
}
