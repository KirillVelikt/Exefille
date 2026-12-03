@echo off
cd /d %~dp0\android-companion
where gradle >nul 2>nul
if %ERRORLEVEL%==0 (
  gradle assembleDebug
) else (
  echo Gradle is not installed. Open android-companion in Android Studio and choose Build - Build APK(s).
  pause
  exit /b 1
)
pause
