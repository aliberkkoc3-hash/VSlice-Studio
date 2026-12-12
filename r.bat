@echo off
title FNF V-Slice Chart Studio
cd /d "%~dp0"

py -B main.py 2>nul || python -B main.py

if %errorlevel% neq 0 (
    echo.
    echo [HATA] Uygulama bir hatayla karsilasti! Yukaridaki mesaji kontrol et.
    pause
)
