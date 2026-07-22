@echo off
chcp 65001 > nul
title LoL 챔피언 파편 자동 관리 서버

echo ==================================================
echo  LoL 챔피언 파편 자동 관리 서버를 시작합니다.
echo  Conda 환경: lol-cleaner
echo  접속 주소: http://localhost:8282
echo ==================================================
echo.

conda run -n lol-cleaner --no-capture-output python server.py

if %ERRORLEVEL% NEQ 0 (
    echo.
    echo 서버 실행 중 오류가 발생했습니다.
    pause
)
