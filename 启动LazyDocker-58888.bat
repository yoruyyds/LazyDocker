@echo off
title LazyDocker Control v3.0 (Rust + Axum) - Port 58888
color 0B

echo ========================================
echo   LazyDocker Control v3.0
echo   Rust + Axum + Embedded Modern Web UI
echo   Port: 58888
echo ========================================
echo.

cd /d "%~dp0"
if exist "target\release\lazydocker-control.exe" (
    start "LazyDocker Service" "target\release\lazydocker-control.exe" --port 58888
) else (
    echo Release binary not found, compiling and running via cargo...
    start "LazyDocker Service" cargo run --release -- --port 58888
)

timeout /t 1 /nobreak >nul
start "" "http://localhost:58888"

echo.
echo LazyDocker is running at: http://localhost:58888
echo.
pause >nul
