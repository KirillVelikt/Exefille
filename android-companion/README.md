TRAUMA MOBILE — Android companion

CameraX-based companion app. It captures a photo locally, then sends it only after the user presses the send button and enters the PC address plus a one-time token.

## Build
Open this folder in Android Studio with JDK 17 and Android SDK 35. Sync Gradle, then choose Build → Build APK(s). The debug APK appears in app/build/outputs/apk/debug/.

## Network and privacy
This development bridge uses plain HTTP on a trusted private Wi-Fi network. Do not use public Wi-Fi and do not transfer identifiable patient images. The desktop receiver is temporary and should be stopped after use. This is not a production-ready medical-data transfer channel.
