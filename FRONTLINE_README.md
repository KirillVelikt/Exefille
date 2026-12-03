# FRONTLINE: BF-320

Windows 10/11, 64-bit, Godot 4.3, third-person 3D shooter foundation.

## What is included
- Godot 4 project with a procedural industrial arena and third-person movement.
- Four procedural operator appearances, weapon handling, shooting and reload.
- Offline training mode with targets.
- Direct ENet/UDP peer-to-peer room hosting and joining.
- Local settings and progress saved on the PC.
- Desktop launcher and Inno Setup installer. The installer asks for access code BF-320.
- Generated original ambient music and game sound effects.
- A GitHub Actions workflow to compile the Windows installer.

## Build
Push or manually run the **FRONTLINE Windows installer** workflow on branch `feature/frontline-bf320`. It restores the source archive, installs Godot 4.3, exports the Windows game, packages the launcher, and compiles the installer.

## Multiplayer network model
No game server, account system, relay, or matchmaking service is included. The room code BF-320 is a local access code, not a global lookup service. The host must share its public IP and expose UDP port 24567, or both players must join the same third-party VPN/overlay network and use the host's virtual IP. A short room code alone cannot traverse arbitrary NAT/firewalls.

## Assets and licensing
Uploaded third-party FBX models and their original license files are in the private user-facing ZIP, not the public source branch. Several supplied packs state personal-use-only terms; do not redistribute or use commercially without the required permission. One imported human model was found; four character slots currently use generated procedural appearances.

## Status
This is a playable project foundation, not a fully tested competitive multiplayer release. It does not yet include public matchmaking, relay/NAT traversal, anti-cheat, voice chat, dedicated servers, or production-grade latency compensation. The Windows installer must pass the GitHub Actions build before it can be considered a compiled release.
