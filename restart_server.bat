@echo off
echo ========================================
echo 지수 AI 서버 재시작 스크립트
echo ========================================
echo.

echo [1/3] 모든 Python 프로세스 종료 중...
taskkill /F /IM python.exe 2>nul
if errorlevel 1 (
    echo 실행 중인 Python 프로세스가 없습니다.
) else (
    echo Python 프로세스가 종료되었습니다.
)
echo.

echo [2/3] 3초 대기 중...
timeout /t 3 /nobreak >nul
echo.

echo [3/3] 서버 시작 중...
echo 서버 주소: http://localhost:8001
echo 고객용 쇼핑몰: http://localhost:8001/shop
echo 상품 상세: http://localhost:8001/shop/product/171
echo.
echo 서버를 종료하려면 Ctrl+C를 누르세요.
echo ========================================
echo.

cd /d "F:\지수_workspace"
python simple_server_v2.py

pause
