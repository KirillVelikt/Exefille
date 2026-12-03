# FRONTLINE Android build

The Android CI target exports `FRONTLINE_MOBILE.apk` for ARM64 using Godot 4.3 and Android SDK 34. The package requests the Android Internet permission because the existing ENet multiplayer transport requires network access. The export is landscape and targets Android phones. The current pipeline is a build foundation; touch HUD adaptation and device-level multiplayer testing remain separate acceptance tasks.
