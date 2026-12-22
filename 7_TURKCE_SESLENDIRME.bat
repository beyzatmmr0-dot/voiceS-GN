@echo off
chcp 65001 >nul
cd /d "%~dp0"
title VoiceSign Turkce Seslendirme
"venv\Scripts\python.exe" -c "import edge_tts" 2>nul
if errorlevel 1 (
    echo edge-tts yukleniyor...
    "venv\Scripts\python.exe" -m pip install edge-tts
)
"venv\Scripts\python.exe" seslendirme_tr.py
timeout /t 5 >nul
