@echo off
echo === CAI DAT PO TOKEN PROVIDER ===
echo.

echo 1. Clone repository...
if exist bgutil-ytdlp-pot-provider (
    echo Da co thu muc, bo qua clone.
) else (
    git clone --branch 1.2.2 https://github.com/Brainicism/bgutil-ytdlp-pot-provider.git
)

echo 2. Cai dat dependencies...
cd bgutil-ytdlp-pot-provider\server
npm install

echo 3. Build TypeScript...
npx tsc

echo 4. Kiem tra ket qua...
if exist build\generate_once.js (
    echo ✅ Build thanh cong!
) else (
    echo ❌ Build that bai!
)

cd ..\..
echo.
echo === HOAN TAT ===
pause