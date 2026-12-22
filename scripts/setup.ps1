$ErrorActionPreference = "Stop"
Set-Location (Join-Path $PSScriptRoot "..")
foreach ($command in 'node','npm.cmd') {
    if (!(Get-Command $command -ErrorAction SilentlyContinue)) { throw "Install Node.js 24 with npm first." }
}
node -e "if (process.versions.node.split('.')[0] !== '24') process.exit(1)"
if ($LASTEXITCODE) { throw "Expected Node.js 24" }
if (!(Test-Path .venv)) {
    if (!(Get-Command py -ErrorAction SilentlyContinue)) { throw "Create .venv using 64-bit Python 3.12 first." }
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
npm.cmd --prefix frontend ci
if ($LASTEXITCODE) { throw "Frontend installation failed" }
