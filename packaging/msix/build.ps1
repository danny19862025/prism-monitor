# Build Prism Monitor for the Microsoft Store: dist\PrismMonitor-<version>-x64.msix (unsigned).
#   powershell -ExecutionPolicy Bypass -File packaging\msix\build.ps1
# Needs: 64-bit Python 3.12+ with requirements-build.txt installed (.venv by default, or -Python),
# and the Windows 10/11 SDK (for makeappx.exe).
# The Store signs the package on submission, so nothing is signed here.
# -AllowPlaceholders builds even while AppxManifest.xml still has the TODO identity values
# (for a local check only: Partner Center rejects such a package).
# -Stage <folder> also leaves the unpacked package there (for Add-AppxPackage -Register tests).
param([switch]$AllowPlaceholders, [string]$Python = '.venv\Scripts\python.exe', [string]$Stage)
$ErrorActionPreference = 'Stop'
$root = Resolve-Path "$PSScriptRoot\..\.."
Set-Location $root

$version = (Select-String -Path prism_monitor\__init__.py -Pattern '__version__ = "(\d+)\.(\d+)\.(\d+)"').Matches[0]
if (-not $version) { throw 'prism_monitor\__init__.py has no plain x.y.z version' }
$plain = '{0}.{1}.{2}' -f $version.Groups[1].Value, $version.Groups[2].Value, $version.Groups[3].Value
# The Store needs four numbers and reserves the last one, which must be 0.
$msixVersion = "$plain.0"
Write-Host "==> Prism Monitor $msixVersion (MSIX)"

$manifest = Get-Content packaging\msix\AppxManifest.xml -Raw
if ($manifest -match 'Name="TODO|Publisher="CN=TODO|<PublisherDisplayName>TODO') {
    if (-not $AllowPlaceholders) {
        throw 'AppxManifest.xml still has TODO identity values. Paste Name, Publisher and PublisherDisplayName from Partner Center > Product identity first (or pass -AllowPlaceholders for a local test build).'
    }
    Write-Warning 'Building with TODO identity values: this package is for a local check only and the Store will reject it.'
}

$makeappx = Get-ChildItem "${env:ProgramFiles(x86)}\Windows Kits\10\bin\*\x64\makeappx.exe" -ErrorAction SilentlyContinue |
    Sort-Object { [version]$_.Directory.Parent.Name } | Select-Object -Last 1
if (-not $makeappx) { throw 'makeappx.exe not found. Install the Windows SDK.' }

Write-Host '==> App folder'
& $Python build.py
if ($LASTEXITCODE) { throw 'build.py failed' }

Write-Host '==> Package layout'
if (-not $Stage) { $Stage = Join-Path $root 'build\msix-stage' }
if (Test-Path $Stage) { Remove-Item -Recurse -Force $Stage }
Copy-Item -Recurse dist\PrismMonitor $Stage
New-Item -ItemType Directory -Force "$Stage\Assets" | Out-Null
Copy-Item packaging\msix\Assets\*.png "$Stage\Assets\"
$manifest = $manifest -replace 'Version="0\.0\.0\.0"', "Version=""$msixVersion"""
[IO.File]::WriteAllText("$Stage\AppxManifest.xml", $manifest)

Write-Host '==> makeappx'
$msix = Join-Path $root "dist\PrismMonitor-$plain-x64.msix"
& $makeappx.FullName pack /o /d $Stage /p $msix
if ($LASTEXITCODE) { throw 'makeappx failed' }

Write-Host "==> Done: $msix (unsigned; upload it in Partner Center)"
