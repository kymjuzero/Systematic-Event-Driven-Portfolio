@echo off
echo Starting BAI Funds Financial Analytics Dashboard...
echo.

echo Starting Backend (Flask API)...
start "Backend" cmd /k "cd backend && python -m venv venv && venv\Scripts\activate && pip install -r requirements.txt && python src\main.py"

echo Waiting for backend to start...
timeout /t 5 /nobreak > nul

echo Starting Frontend (React Dashboard)...
start "Frontend" cmd /k "cd frontend && npm install && npm run dev"

echo.
echo Both services are starting...
echo Backend will be available at: http://localhost:5000
echo Frontend will be available at: http://localhost:5173
echo.
echo Press any key to exit...
pause > nul

