@echo off
echo Starting MiMo AI App...
echo.

:: Set Rust path
set PATH=%USERPROFILE%\.cargo\bin;%PATH%

:: Install dependencies if needed
if not exist "node_modules" (
    echo Installing dependencies...
    npm install
    echo.
)

:: Start development server
echo Starting development server...
echo.
npm run tauri dev

pause