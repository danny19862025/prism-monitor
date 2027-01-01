<img src="docs/assets/favicon.svg" width="44" height="44" alt="Prism Monitor mark" align="right">

# Prism Monitor

**Live FPS, thermals and fans in one quiet desktop overlay for Windows 10/11 and Linux.**

An always-on-top, open-source desktop widget showing game FPS, CPU and GPU temperature and load, memory, disk activity, motherboard fan speeds, controller, keyboard and headset batteries and optional local weather. Strictly read-only — it never touches fan curves, voltages or clocks, and sends zero telemetry.

[**Website & Live Preview**](https://danny19862025.github.io/prism-monitor/) · [**Download for Windows**](#windows-10--11) · [**Download for Linux**](#linux) · [**User Guide**](docs/GUIDE.md) · [**Issues**](https://github.com/danny19862025/prism-monitor/issues) · [**Buy Me a Coffee**](https://buymeacoffee.com/danny1986)

<p align="center">
  <a href="https://danny19862025.github.io/prism-monitor/">
    <img src="docs/assets/website-preview.png" alt="Prism Monitor website: serif headline above a prism splitting one beam into FPS, CPU, GPU and fan readings" width="100%">
  </a>
</p>

---

## On your desktop

Actual unretouched captures of Prism Monitor running in Poster look on desktop and while gaming (with FPS automatically replacing CPU temperature as the primary figure):

<p align="center">
  <img src="docs/poster.png" alt="Prism Monitor in the Poster look: CPU temperature as the big number, then system, fans and batteries" width="340">
  &nbsp;&nbsp;
  <img src="docs/poster-gaming.png" alt="Prism Monitor while gaming: FPS as the big number" width="340">
</p>

## New in 1.2.1

- **Website link:** the About page now has a **Website** button next to **Source code**, opening [the Prism Monitor site](https://danny19862025.github.io/prism-monitor/).
- **Update check fix:** copies built from the old prism-light source showed an error on **Check for updates** and linked to the wrong repository. All links and the update check now use this repository. If your About page shows that error, install 1.2.1 from the [latest release](https://github.com/danny19862025/prism-monitor/releases/latest) once, by hand.

## New in 1.2.0

- **Weather:** current temperature and conditions, today's high and low, and feels-like temperature for your city, at the top or bottom of the widget in °C or °F. Off until you turn it on (**Show weather** in the right-click menu, then enter your city in **Settings → Weather**).
- **Disk activity:** a Disk section showing how busy your drives are along with live read and write speeds. Turn it on with **Show disk activity**.
- **Keep awake keeps the screen on:** the screen now stays awake along with the PC (unless you choose otherwise), and Poster look shows a clickable **KEEP AWAKE** row while active.

## Download and install

### Windows 10 / 11

| Download | CPU temperature, CPU power and motherboard fans | Updates |
| --- | --- | --- |
| [**Installer (.exe)**](https://github.com/danny19862025/prism-monitor/releases/latest) | Yes, with the sensor helper | Run the new installer |
| [**Microsoft Store**](https://apps.microsoft.com/detail/9pfvprr5q4ld) | No, Store apps can't run as administrator | Automatic |

To install the full version:

1. Download **`PrismMonitor-Setup-<version>.exe`** from the [latest release](https://github.com/danny19862025/prism-monitor/releases/latest).
2. Run it. It installs for your account only, with no administrator prompt (choose *all users* in the first dialog if you want that).
   The installer is not code-signed, so Windows SmartScreen may warn. Check the SHA-256 listed in the release, then choose **More info → Run anyway**.
3. Start **Prism Monitor** from the Start menu. The widget appears at the top right of your main screen, and a tray icon (four bars) appears in the notification area.
4. **CPU temperature, CPU power and motherboard fans** need a small sensor helper. Keep **Set up CPU sensors** ticked in the installer, or click the tray notification on first start. Windows asks for administrator approval once. After that the helper starts automatically, with no prompt.

Prefer no installer? Download **`PrismMonitor-windows.zip`** from the same release, extract it and run `PrismMonitor\PrismMonitor.exe`. Keep the folder together.

- **Updating:** run the new installer over the old one. Your settings are kept. **Settings → About → Check for updates** tells you when a new version is out.
- **Uninstalling:** **Settings → Apps → Installed apps → Prism Monitor → Uninstall**. Your settings stay in `%APPDATA%\PrismMonitor`.

### Linux

Tested on Arch Linux with KDE Plasma 6 (Wayland). No administrator rights are needed: all sensors come from the kernel.

**1. Install prerequisites** (Python and git; a C compiler and Vulkan tools for game FPS). Pick your distribution:

<img src="https://cdn.simpleicons.org/archlinux/1793D1" width="16" height="16" alt="" valign="middle" /> **Arch, Manjaro, EndeavourOS, CachyOS**

```sh
sudo pacman -S --needed git python gcc vulkan-icd-loader vulkan-tools
```

<img src="https://cdn.simpleicons.org/debian/D70A53" width="16" height="16" alt="" valign="middle" /> **Debian, Ubuntu, Linux Mint, Pop!_OS**

```sh
sudo apt install git python3 python3-venv gcc libvulkan1 vulkan-tools
```

<img src="https://cdn.simpleicons.org/fedora/51A2DA" width="16" height="16" alt="" valign="middle" /> **Fedora, Nobara**

```sh
sudo dnf install git python3 gcc vulkan-loader vulkan-tools
```

<img src="https://cdn.simpleicons.org/opensuse/73BA25" width="16" height="16" alt="" valign="middle" /> **openSUSE**

```sh
sudo zypper install git python3 gcc libvulkan1 vulkan-tools
```

<img src="https://cdn.simpleicons.org/gentoo/9F92E8" width="16" height="16" alt="" valign="middle" /> **Gentoo** *(Python and gcc are already in the base system)*

```sh
sudo emerge --ask --noreplace dev-vcs/git media-libs/vulkan-loader dev-util/vulkan-tools x11-libs/xcb-util-cursor x11-libs/xcb-util-keysyms x11-libs/xcb-util-wm
```

Game FPS also needs your GPU's Vulkan driver. On Arch, add `vulkan-radeon` (AMD), `vulkan-intel` (Intel) or `nvidia-utils` (NVIDIA); on Debian, Ubuntu and Fedora, AMD and Intel use `mesa-vulkan-drivers`; on Gentoo, they need `media-libs/mesa` built with the `vulkan` USE flag. Full per-GPU commands are in the [guide](docs/GUIDE.md#installing-what-fps-needs).

**2. Clone and run the installer:**

```sh
git clone https://github.com/danny19862025/prism-monitor.git
cd prism-monitor
./Install-Linux.sh
```

The installer sets up a Python environment in the folder, builds the game FPS layer, adds **Prism Monitor** to your app menu, turns on **Start when I sign in** and starts it. On KDE Plasma 6 and GNOME it also installs a desktop widget (see below). Running it again is safe.

**3. Turn on game FPS:** right-click the widget and switch on **Show FPS**. Games started after that are counted, including Windows games on Steam/Proton. No launch options are needed.

**Updating:**

```sh
cd prism-monitor
git pull
./Install-Linux.sh
```

**Desktop widget (KDE Plasma 6 and GNOME 45–49):** On KDE, right-click the desktop → **Add or Manage Widgets** → search **Prism Monitor** and drag it onto the desktop. On GNOME, sign out and back in once, and the widget appears behind your windows. Prism Monitor keeps running in the tray and feeds the widget. **Show widget** in the tray menu brings its own window back.

## Using it

- **Move** it by dragging. **Right-click** the widget or the tray icon for the menu. **Double-click** opens Settings.
- **Widget position:** *On top of windows* (see it over games), *Normal*, or *Behind windows* (on the desktop like a clock, under every window).
- **Looks:** *Poster* (no panel, bold Barlow lettering, a big primary number) or *Card* (a dark panel with history graphs). In Poster you can choose the size, a background panel and its opacity, the font, the text colour and the number colour.
- **Big number:** CPU or GPU temperature, replaced by FPS while you play.
- **Sections:** turn FPS, CPU / GPU / memory, disk activity, fans, batteries and weather on or off from the menu.
- **Themes:** Dark, Midnight, Light, or System (follows OS light/dark mode).
- **Keep awake:** keep the PC and its screen awake for a set duration, or until a download, render or app finishes, then optionally sleep or shut down (like `caffeinate` on macOS).
- **Weather:** pick your city in **Settings → Weather**, place it at the top or bottom, and choose °C or °F. Hover it for humidity, wind and last update time.
- **Click-through** lets clicks pass to the game underneath. Turn it off from the tray icon.

## What it reads

| Metric | Windows 10 / 11 | Linux (Wayland & X11) |
| --- | --- | --- |
| **CPU** | Load from Windows; temperature, power and measured clocks from the sensor helper (LibreHardwareMonitor) | `/proc`, `cpufreq`, hwmon (`k10temp`, `coretemp`, `zenpower`), RAPL power |
| **GPU** | AMD driver (ADL): temperature, hotspot, load, clock, power, fan, VRAM | `amdgpu` sysfs: temperature, power, clock, fan, load, VRAM |
| **Memory and swap** | Windows memory status and page file | `/proc/meminfo` (swap partitions, swap files and `zram`) |
| **Fans** | Motherboard fans through the sensor helper | Kernel hwmon fan inputs (such as `nct6775` or `it87`) |
| **Game FPS** | Bundled Intel PresentMon (DirectX, Vulkan and OpenGL) | Lightweight native Vulkan layer (including Steam/Proton and DXVK) |
| **Batteries** | PlayStation and Xbox controllers, Bluetooth keyboards, mice and headsets, laptop battery | `UPower` (controllers, BlueZ devices, Logitech, laptop battery) |
| **Disk** | Windows performance counters: active time, read and write speed | `/proc/diskstats`: active time, read and write speed |
| **Weather** (optional) | [Open-Meteo](https://open-meteo.com/), free with no account or key | The same |

Your sensor readings stay on your PC. Prism Monitor only goes online in two cases: one request to GitHub when you click **Check for updates**, and—if you turn weather on—sending the city you type to Open-Meteo to look it up, then that location's coordinates every 20 minutes for the forecast. With weather off, nothing is requested.

The [user guide](docs/GUIDE.md) covers every setting, the sensor helper, FPS details and troubleshooting.

## Build from source

**Windows** (Python 3.12–3.14 with the `py` launcher):

```bat
Run-PrismMonitor.cmd      :: set up and run from source
Build-Windows.cmd         :: test, then build dist\PrismMonitor-windows.zip
```

The installer `dist\PrismMonitor-Setup-<version>.exe` is built too when [Inno Setup 6](https://jrsoftware.org/isinfo.php) is installed (`winget install JRSoftware.InnoSetup`).

**Tests** (any platform):

```sh
QT_QPA_PLATFORM=offscreen .venv/bin/python -m unittest discover -s tests -v
```

## Support

Prism Monitor is free, open-source, and has no ads or tracking. If you find it useful, you can [buy me a coffee](https://buymeacoffee.com/danny1986).

Licence: **GPL-3.0**. See [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md) for bundled components.
