@echo off
setlocal
cd /d "%~dp0"

echo Starting Boolean Logic Analyzer for local network sharing...
echo.

if not exist "backend\.venv\Scripts\activate.bat" (
  echo ERROR: backend virtual environment not found.
  echo Create it first with: cd backend ^&^& python -m venv .venv ^&^& .venv\Scripts\activate.bat ^&^& pip install -r requirements.txt
  pause
  exit /b 1
)

start "Boolean Backend" cmd /k "cd /d "%~dp0backend" && call .venv\Scripts\activate.bat && uvicorn app.main:app --reload --host 127.0.0.1 --port 8000"
start "Boolean Frontend" cmd /k "cd /d "%~dp0frontend" && npm run dev -- --host 0.0.0.0"

echo Two terminal windows were opened.
echo Find your IPv4 address with: ipconfig

echo A friend on the SAME Wi-Fi can open: http://YOUR-IPV4:5173
pause
