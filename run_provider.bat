@echo off
echo === PO Token Provider ===
cd /d "E:\Tool\downloadYT\bgutil-ytdlp-pot-provider\server"
echo Dang chay provider tai http://127.0.0.1:4416
echo Nhan Ctrl+C de dung
node build/main.js --port 4416
pause
