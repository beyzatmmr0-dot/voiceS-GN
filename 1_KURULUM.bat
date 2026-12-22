@echo off
chcp 65001 >nul
cd /d "%~dp0"
title VoiceSign Kurulum
echo ==========================================
echo   VoiceSign kurulumu basliyor...
echo   Bu pencereyi kapatma, bitince haber verecek.
echo ==========================================
echo.

set "PY=%LOCALAPPDATA%\Programs\Python\Python311\python.exe"

if exist "%PY%" goto python_var

echo [1/3] Python 3.11 bulunamadi, indiriliyor ve kuruluyor...
winget install -e --id Python.Python.3.11 --scope user --accept-package-agreements --accept-source-agreements
if not exist "%PY%" (
    echo.
    echo HATA: Python otomatik kurulamadi.
    echo python.org adresinden Python 3.11 kurup bu dosyayi tekrar calistir.
    pause
    exit /b 1
)

:python_var
echo [1/3] Python 3.11 hazir.
echo.

echo [2/3] Proje ortami (venv) olusturuluyor...
if not exist "venv\Scripts\python.exe" "%PY%" -m venv venv
echo.

echo [3/3] Kutuphaneler yukleniyor (mediapipe, opencv, scikit-learn). Birkac dakika surebilir...
"venv\Scripts\python.exe" -m pip install --upgrade pip
"venv\Scripts\python.exe" -m pip install mediapipe==0.10.21 opencv-python scikit-learn edge-tts
if errorlevel 1 (
    echo.
    echo HATA: Kutuphaneler yuklenemedi. Internet baglantini kontrol et.
    pause
    exit /b 1
)

echo.
echo ==========================================
echo   KURULUM TAMAM!
echo   Simdi "2_CALISTIR.bat" dosyasina cift tikla.
echo ==========================================
pause
