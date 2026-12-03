# TRAUMA PRO architecture

- Windows desktop UI: PySide6.
- Installed reference content: local JSON files.
- User settings/favorites/notes: local JSON under the user's profile.
- PDF and image assets: ordinary local files.
- Android companion: CameraX photo capture and explicit transfer to the PC over a trusted private Wi-Fi network.
- No cloud account, hosted API, external database, or persistent backend.
- Optional temporary LAN receiver exists only while explicitly enabled by the user; USB import is the alternative.

The current AI module retrieves matching local reference passages and links. It is not a generative diagnostic model and does not interpret images.
