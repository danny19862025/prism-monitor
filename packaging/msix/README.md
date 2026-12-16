# Prism Monitor for the Microsoft Store (MSIX)

This is the `microsoft-store` branch. It builds an unsigned MSIX package for Partner Center. The Store signs it on submission and delivers updates, so this build never checks for, downloads or installs updates itself.

## Before the first submission

1. In Partner Center, reserve the name **Prism Monitor**, then open **Product management → Product identity**.
2. Paste the three values into `AppxManifest.xml` (they are marked `TODO`):
   - `Package/Identity/Name` → `<Identity Name="…">`
   - `Package/Identity/Publisher` → `<Identity Publisher="CN=…">`
   - `Package/Properties/PublisherDisplayName` → `<PublisherDisplayName>…</PublisherDisplayName>`

`build.ps1` refuses to make a package while any of them still says TODO. Don't commit your real values; they belong to your Partner Center account.

## Build

With 64-bit Python 3.12+ and `requirements-build.txt` installed in `.venv`, and the Windows SDK installed:

```powershell
powershell -ExecutionPolicy Bypass -File packaging\msix\build.ps1
```

Output: `dist\PrismMonitor-<version>-x64.msix`. The package version is `prism_monitor\__init__.py`'s version plus `.0`. To try the build before the identity values are in, add `-AllowPlaceholders` (Partner Center rejects that package). `-Python <path>` uses another Python.

To redraw the logo assets (`Assets\`) after changing the app icon (`paint_icon` in `prism_monitor\app.py`), run `.venv\Scripts\python packaging\msix\make_assets.py`.

### Testing the package on your PC

With Developer Mode on (Settings → System → For developers), register the unpacked package that `build.ps1` leaves in `build\msix-stage`, start it from the Start menu, then remove it:

```powershell
Add-AppxPackage -Register build\msix-stage\AppxManifest.xml
Get-AppxPackage *PrismMonitor* | Remove-AppxPackage
```

Quit any other Prism Monitor first: only one copy runs at a time, and a second one just opens the first one's settings.

## What the package contains

- `PrismMonitor.exe` and its PyInstaller folder, as a full-trust desktop app (`runFullTrust`), x64, Windows 10 1809 (10.0.17763) or later.
- PresentMon for game FPS, the licences and the app's Python source.
- A start-up task (`windows.startupTask`, `PrismMonitorAtSignIn`) that opens Prism Monitor at sign-in.

## What this branch removes, and why

| Removed | Why |
|---|---|
| About → Check for updates, the Download button and `updates.py` | The Store delivers updates. A Store app must not download or install itself. |
| The sensor helper (`PrismSensorHost.exe` with LibreHardwareMonitorLib): Start/Stop helper, Set up automatic CPU sensors, Start the helper on launch, `--start-helper`, `--setup-helper` | It runs elevated through the administrator prompt, and the one-time setup copied it into Program Files and registered a scheduled task outside the package. Store apps run as a standard user. |
| FPS relayed through the helper | Same reason. PresentMon still runs directly; it needs membership of the Windows "Performance Log Users" group. |
| Launch at login through the Run key | Windows redirects a package's registry writes, so the Run entry would do nothing. The start-up task replaces it. |
| The Inno Setup installer, the portable ZIP and `Build-Windows.cmd` | The Store ships MSIX. |

About now shows the version (marked Microsoft Store), the Buy Me a Coffee button and links to the website, source code, privacy policy and issues page.

Without the helper there is no CPU temperature, CPU package power, measured core clocks or motherboard fans. The Poster look's big number shows CPU load instead (it already fell back to load when there was no temperature). GPU readings come from the AMD driver, as before.

## Opening at sign-in

The package declares a start-up task, on by default: Windows turns it on the first time Prism Monitor runs. **Start when I sign in…** in the menu, and **Launch at login** in Settings → Behaviour, open Settings → Apps → Startup, where the person switches it. Windows then keeps it off until they turn it back on there.
