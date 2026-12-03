# FRONTLINE: BF-320

Windows 10/11 x64 tactical 3D shooter foundation built with Godot 4.3.

## Project features

- Procedural 3D industrial arena, lighting, fog, cover, containers and training targets.
- Four procedural operator appearances, third-person controller, rifle handling, shooting and reload.
- Offline training mode and direct ENet peer-to-peer multiplayer.
- Host/join UI for code **BF-320** and UDP port **24567**.
- Local settings and profile storage on each PC (Godot `user://`).
- Custom dark desktop launcher, Inno Setup wizard and locally generated original music/effects.
- Windows x64 installer produced by the GitHub Actions workflow.

## Multiplayer limits

No project-owned game server, relay, matchmaking service, or account backend is included. The room code is an access code only; it is not a global lookup mechanism. For cross-country direct play, the host must forward UDP port 24567 and share a reachable public IP, or both players must use the same third-party VPN/virtual LAN and connect to the host's virtual IP. A short room code alone cannot automatically traverse NAT/firewalls.

## Build and download

Open **Actions → FRONTLINE Windows installer** on this branch and run the workflow. Download the `FRONTLINE_BF320_Setup_Windows_x64` artifact after a successful run. Local Windows builds can use `build_windows.bat`.

The installer requests **BF-320** before it proceeds. The launcher includes play, settings and game-folder actions.

## Assets and licensing

The public branch contains project source and procedural fallbacks. Uploaded FBX models and their original license files are in the separate source/assets archive delivered to the project owner. Some provided packs explicitly state personal/student use only and require a premium license for commercial use. Do not redistribute or use them commercially unless the original license permits it.

## Current development status

This is an initial implementation, not a finished competitive release. Verify the Windows build and test P2P networking on two PCs before wider use. No anti-cheat, robust NAT traversal, latency compensation, voice chat, hosted matchmaking or relay service is included.
