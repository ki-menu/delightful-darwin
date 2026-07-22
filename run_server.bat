@echo off
title LoL Champion Shard Manager Server

echo ==================================================
echo  Starting LoL Champion Shard Manager Server...
echo  Conda Environment: lol-cleaner
echo  Server URL: http://localhost:8000
echo ==================================================
echo.

call "%USERPROFILE%\miniconda3\Scripts\activate.bat" lol-cleaner
python server.py

if %ERRORLEVEL% NEQ 0 (
    echo.
    echo Server execution error occurred.
    pause
)
