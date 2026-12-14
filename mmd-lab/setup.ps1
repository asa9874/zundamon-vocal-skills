param(
    [string] $Python = "python"
)

$ErrorActionPreference = "Stop"
$PSNativeCommandUseErrorActionPreference = $true
Push-Location -LiteralPath $PSScriptRoot
try {
    node -e 'const [major, minor] = process.versions.node.split(".").map(Number); if (!(major === 22 && minor >= 12 || [24, 26].includes(major)) || process.platform !== "win32" || process.arch !== "x64") throw new Error("Use Windows x64 with Node 22.12+, 24 LTS or 26 LTS")'
    & $Python -c 'import struct, sys; assert sys.version_info[:2] == (3, 13) and sys.platform == "win32" and struct.calcsize("P") == 8, "Use CPython 3.13 x64 for this lockfile"'
    $encoders = (ffmpeg -hide_banner -encoders) -join "`n"
    if ($encoders -notmatch '\blibx264\b' -or $encoders -notmatch '\baac\b') {
        throw "FFmpeg must provide libx264 and AAC encoders."
    }
    ffprobe -version | Select-Object -First 1

    npm ci --no-audit --no-fund --cache .cache/npm
    $env:PLAYWRIGHT_BROWSERS_PATH = Join-Path $PSScriptRoot ".cache/playwright"
    node node_modules/playwright/cli.js install chromium --no-shell

    & $Python -m venv .venv
    $venvPython = Join-Path $PSScriptRoot ".venv/Scripts/python.exe"
    & $venvPython -m pip --cache-dir .cache/pip install --only-binary=:all: --require-hashes -r requirements.lock
    & $venvPython -m pip check
    & $venvPython scripts/fixtures.py
    npm run build
} finally {
    Pop-Location
}
