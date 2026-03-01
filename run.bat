@echo off
chcp 65001 > nul
title PeonPing Voice Pack Selector
cd /d "%~dp0"
py peonping_selector.py
if errorlevel 1 (
    echo.
    echo [오류] 실행 실패. Python이 설치되어 있는지 확인하세요.
    pause
)
