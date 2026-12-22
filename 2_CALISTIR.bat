@echo off
chcp 65001 >nul
cd /d "%~dp0"
title VoiceSign Kamera Testi
if not exist "venv\Scripts\python.exe" (
    echo Once "1_KURULUM.bat" dosyasini calistirmalisin.
    pause
    exit /b 1
)
echo Kamera aciliyor... Kapatmak icin kamera penceresinde Q tusuna bas.
"venv\Scripts\python.exe" kamera_test.py
pause
