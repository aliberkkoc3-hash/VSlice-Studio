@echo off
title PyCache Temizleyici
echo [TEMIZLIK] Proje icindeki tum __pycache__ klasorleri, build/dist ve .pyc dosyalari siliniyor...

for /d /r . %%d in (__pycache__) do @if exist "%%d" (
    echo Siliniyor: "%%d"
    rd /s /q "%%d"
)

if exist "build" rd /s /q "build"
if exist "dist" rd /s /q "dist"
del /q *.spec >nul 2>&1
del /s /q *.pyc >nul 2>&1

echo [TAMAM] Temizlik bitti kanka!
timeout /t 2 >nul
