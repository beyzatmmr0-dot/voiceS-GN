@echo off
chcp 65001 >nul
cd /d "%~dp0"
title VoiceSign Veri Toplama
if not exist "venv\Scripts\python.exe" (
    echo Once "1_KURULUM.bat" dosyasini calistirmalisin.
    pause
    exit /b 1
)
echo Kamera aciliyor... Tuslar kamera penceresinde yazili. Cikis: Q
"venv\Scripts\python.exe" veri_topla.py
pause
