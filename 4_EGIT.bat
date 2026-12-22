@echo off
chcp 65001 >nul
cd /d "%~dp0"
title VoiceSign Model Egitimi
if not exist "venv\Scripts\python.exe" (
    echo Once "1_KURULUM.bat" dosyasini calistirmalisin.
    pause
    exit /b 1
)
"venv\Scripts\python.exe" -c "import sklearn" 2>nul
if errorlevel 1 (
    echo scikit-learn ilk kez yukleniyor, bir dakika surebilir...
    "venv\Scripts\python.exe" -m pip install scikit-learn
)
"venv\Scripts\python.exe" egit.py
pause
