@echo off
chcp 65001 >nul
cd /d "%~dp0"
title VoiceSign Canli Tanima
if not exist "model.pkl" (
    echo Once "4_EGIT.bat" ile modeli egitmelisin.
    pause
    exit /b 1
)
"venv\Scripts\python.exe" -c "import sklearn" 2>nul
if errorlevel 1 (
    echo scikit-learn yukleniyor, bir dakika surebilir...
    "venv\Scripts\python.exe" -m pip install scikit-learn
)
"venv\Scripts\python.exe" -c "import edge_tts" 2>nul
if errorlevel 1 (
    echo Turkce ses paketi yukleniyor...
    "venv\Scripts\python.exe" -m pip install edge-tts
)
echo Kamera aciliyor... Kapatmak icin kamera penceresinde Q tusuna bas.
"venv\Scripts\python.exe" tani.py
pause
