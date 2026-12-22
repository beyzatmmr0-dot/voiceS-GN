@echo off
chcp 65001 >nul
cd /d "%~dp0"
title VoiceSign Video Seslendirme
echo Video icin Turkce seslendirme dosyalari hazirlaniyor...
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0seslendirme.ps1"
pause
