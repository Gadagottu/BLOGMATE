@echo off

REM Start the BlogBoard Frontend (Windows)

echo ========================================
echo BlogBoard Frontend
echo ========================================
echo.
echo Starting frontend server...
echo Frontend will be available at: http://localhost:8080
echo.
echo Make sure the API is running at: http://localhost:8000
echo If not, run: start_api.bat
echo.
echo ========================================
echo.

python -m http.server 8080 --directory frontend
