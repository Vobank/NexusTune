# Security policy

Kremen (NexusTune) is a Windows desktop app that changes system settings. The packaged build asks for administrator
rights at start (`uac_admin=True` in `Kremen.spec`; `build_exe.py` passes `--uac-admin`). When run from source it works
without them, but many features need them. This page describes what the code does (checked against the source at the
time of writing).

## What it can change

All of it is local; the app has no account, no update service and no telemetry upload. The only code that opens network
connections is the connection list/reverse-DNS view (`core/netwatch.py`), pings, and a socket to a local OpenRGB server
(`core/rgb.py`, `127.0.0.1` by default). `core/drivers.py` only contains links to the vendors' download pages; it
downloads and installs nothing.

- **Registry tweaks** (`core/optimizer.py`, `core/policies.py`, `core/explorer.py`, `core/expert.py`): telemetry,
  gaming and network values, Windows Update / Explorer policies, context-menu handlers. Each tweak reads its current
  state from the system and has a reverse operation. Before a batch the app saves a snapshot of the previous values in
  `%LOCALAPPDATA%\Kremen\snapshots`, and the System and Expert pages can create a Windows restore point (administrator only).
- **Services and scheduled tasks** (`core/services.py`, `core/cleanup.py`): disable/stop selected services and tasks.
  Services are classed as critical (the UI refuses to touch them), safe, or situational. Changes are logged so they can
  be reverted.
- **Boot and kernel settings** (`core/expert.py`): `bcdedit`, `netsh`, `powercfg` and registry values (for example
  `disabledynamictick`, `useplatformclock`). Some marked "medium" risk and some need a reboot.
- **Preinstalled apps** (`core/appx.py`): removes Store (AppX) packages from a list; packages on a protected list are
  not offered. Removed apps are reinstalled from the Microsoft Store.
- **Programs** (`core/uninstall.py`): starts the program's own uninstaller; it does not delete files by hand.
- **GPU and CPU** (`core/overclock.py`, `core/autooc.py`): power limit through the NVIDIA driver tool (`nvidia-smi`) and
  processor policies through `powercfg`. Frequency offsets are only shown as a plan for another tool.
- **Game configs** (`core/gameconfig.py`): edits existing config files only, after making a backup, and not while the
  game is running.
- **Deleting data** (irreversible): junk/temp/cache cleanup (`core/cleanup.py`), traces such as recent files and
  thumbnails (`core/privacy.py`), and free-space wiping with `cipher /w` (this overwrites free space, not your files).
  There is no undo for these.
- **Closing programs** (`core/boost.py`, `core/profiles.py`): "Turbo" and profiles terminate (and after 5 seconds kill)
  processes you selected.
- **Ultimatum mode** (`core/ultimatum.py`): the most dangerous feature. When engaged it stops and sets to manual about
  two dozen services (including Windows Update and Security Center), turns the Windows firewall off for all profiles
  (`netsh advfirewall`) and turns Defender real-time monitoring off (`Set-MpPreference`). Tamper Protection may reject
  the Defender change. It does not touch the anti-cheat/audio services on its protected list. It stores the previous
  state in `ultimatum.json`, and has a "disengage" button and an auto-off time (120 minutes by default); the code checks whether that time has passed when the app starts (`recover_if_expired`), so do not rely on it switching off by itself while you keep Windows running without the app. While it is on,
  the PC is not protected by the firewall or real-time antivirus; do not browse or open downloads in that mode.
- **Autostart and scheduled maintenance**: an optional `Run` entry in `HKCU` (`core/settings.py`) and an optional
  scheduled task `KremenMaintenance` for the current user (`core/maintenance.py`).

## What to review before running

1. Run it from source or from a build you made yourself (`Собрать EXE для друзей.bat` / `build_exe.py`) if you can
   read the code; do not run a `.exe` from an unknown source.
2. Create a restore point (the System and Expert pages have a button for it, or use Windows System Protection) and make a backup before the first
   run of the optimizer, the Expert page or Ultimatum.
3. Do not enable "Expert" tweaks you do not understand; read the description, risk and reboot marker of each one.
4. Do not use Ultimatum on a PC that is online or used for anything else.
5. Check that anti-cheat software you rely on is not affected by what you enable.

## How to undo

Use the app's rollback / "Откатить" button (restores the saved snapshot), the Ultimatum "disengage" button, re-enable
services and tasks on their pages, and reinstall removed apps from the Store. For anything else use the Windows restore
point. Logs and snapshots are in `%LOCALAPPDATA%\Kremen` (`kremen.log`, `snapshots`, `ultimatum.json`). Deleted
files and wiped free space cannot be restored.

## Reporting a vulnerability

Please report security problems privately through GitHub: open the repository's **Security** tab and choose
**Report a vulnerability**, or go to https://github.com/Vobank/NexusTune/security/advisories/new. Please do not open a
public issue for an exploitable problem. Include the version, what you did and what happened. Only the current
version in the default branch is supported.
