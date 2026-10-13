@echo off
chcp 65001 >nul 2>&1
echo ========================================
echo MiMo AI Desktop App - Build Script
echo Copyright: 八方网域-无涯
echo ========================================
echo.

:: Set Rust path
set PATH=%USERPROFILE%\.cargo\bin;%PATH%

:: Check if node_modules exists
if not exist "node_modules" (
    echo [1/4] Installing dependencies...
    npm install
    echo.
)

:: Build frontend and Tauri app
echo [1/1] Building Tauri app...
call npx tauri build
if errorlevel 1 (
    echo Build failed!
    pause
    exit /b 1
)
echo.

:: Copy exe to project root
echo Copying exe to project root...
copy /Y "src-tauri\target\release\mimo-app.exe" "MiMo AI.exe" >nul
if exist "MiMo AI.exe" (
    echo Done: MiMo AI.exe
) else (
    echo Copy failed!
)
echo.

echo ========================================
echo Build complete!
echo Green exe: MiMo AI.exe
echo ========================================
pause