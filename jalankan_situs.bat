@echo off
REM Klik dua kali untuk menyalakan situs Atlas Peminat PTN (http://127.0.0.1:8000)
cd /d "%~dp0"
.venv\Scripts\python.exe scripts\jalankan_situs.py %*
pause
