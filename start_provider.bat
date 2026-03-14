@echo off
title PO Token Provider
echo === PO TOKEN PROVIDER ===
echo.
cd /d "E:\Tool\downloadYT\bgutil-ytdlp-pot-provider\server"
echo Dang chay provider tai http://127.0.0.1:4416
echo.
echo NHAN CTRL+C DE DUNG PROVIDER
echo.
node build/main.js --port 4416
pause
