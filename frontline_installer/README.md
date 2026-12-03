# FRONTLINE BF-320 — Windows installer

Custom PySide6 installer UI for the Godot 4.3 Windows game.

- FRONTLINE_BF320_Setup.exe is the full installer. It embeds the exported game and the slim launcher.
- The installer requires the access code BF-320.
- Select a destination, install, and create Start Menu/Desktop shortcuts.
- The installed FRONTLINE_Launcher.exe opens the local game launcher screen.
- Game settings/profile data remain on the player's PC.

## P2P connection

The game uses direct ENet peer-to-peer connections and does not include a project-owned server, relay, matchmaking backend, or account system. BF-320 is a room/access code only; it cannot discover a host globally on its own. For internet play, the host may need to forward UDP 24567 and share a reachable public IP, or both players can connect through the same third-party VPN/virtual LAN.

## Build

Run .github/workflows/frontline-installer.yml from GitHub Actions or push a change to feature/frontline-bf320. The workflow rebuilds the Godot export, creates the installer EXE, and uploads FRONTLINE_BF320_Setup_Windows_x64.
