@echo off
title FNF V-Slice Chart Studio - EXE Derleyici
cd /d "%~dp0"

echo [1/3] PyInstaller kontrol ediliyor...
py -m pip show pyinstaller >nul 2>&1 || python -m pip show pyinstaller >nul 2>&1
if %errorlevel% neq 0 (
    echo PyInstaller bulunamadi, kuruluyor...
    py -m pip install pyinstaller || python -m pip install pyinstaller
)

echo [2/3] Tek dosya EXE derleniyor (Font, Ikon, Ok ve Hold Kuyruk Sprite'lari dahil)...
py -m PyInstaller --noconfirm --onefile --windowed --icon="icon.ico" --name "VSliceStudio" --add-data "core;core" --add-data "themes;themes" --add-data "ui;ui" --add-data "VCR OSD.ttf;." --add-data "icon.ico;." --add-data "ArrowsPlr.png;." --add-data "ArrowsOpp.png;." --add-data "HoldPlr.png;." --add-data "HoldOpp.png;." main.py 2>nul || python -m PyInstaller --noconfirm --onefile --windowed --icon="icon.ico" --name "VSliceStudio" --add-data "core;core" --add-data "themes;themes" --add-data "ui;ui" --add-data "VCR OSD.ttf;." --add-data "icon.ico;." --add-data "ArrowsPlr.png;." --add-data "ArrowsOpp.png;." --add-data "HoldPlr.png;." --add-data "HoldOpp.png;." main.py

if exist "dist\VSliceStudio.exe" (
    copy /y "dist\VSliceStudio.exe" "VSliceStudio.exe" >nul
    rmdir /s /q "build" >nul 2>&1
    rmdir /s /q "dist" >nul 2>&1
    del /q "VSliceStudio.spec" >nul 2>&1
    echo.
    echo [3/3] BASARILI! VSliceStudio.exe tum ozel sprite'larla olusturuldu kanka!
) else (
    echo.
    echo [HATA] EXE olusturulamadi, yukaridaki logu kontrol et.
)
pause
