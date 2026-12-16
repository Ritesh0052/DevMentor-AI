$ErrorActionPreference = "Stop"
Set-Location (Join-Path $PSScriptRoot "..")
if (!(Test-Path .venv)) {
    py -3.12 -m venv .venv
    if ($LASTEXITCODE) { throw "Cannot create .venv" }
}
$python = ".\.venv\Scripts\python.exe"
& $python -c "import struct,sys; assert sys.version_info[:2]==(3,12) and struct.calcsize('P')==8"
if ($LASTEXITCODE) { throw "Expected 64-bit Python 3.12" }
& $python -m pip install --dry-run --only-binary=:all: -r backend/requirements.txt
if ($LASTEXITCODE) { throw "Resolution failed" }
& $python -m pip install --only-binary=:all: -r backend/requirements.txt
if ($LASTEXITCODE) { throw "Installation failed" }
& $python -m pip check
if ($LASTEXITCODE) { throw "Dependency conflict" }
npm.cmd --prefix frontend install
if ($LASTEXITCODE) { throw "Frontend installation failed" }
