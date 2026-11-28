@echo off
title MatchLens Server Launcher
color 0A

echo =====================================================================
echo                     MatchLens Application Launcher
echo        CampusPe AI/ML Internship Candidate-Job Suitability Tool
echo =====================================================================
echo.

:: Check Python
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo [ERROR] Python is not found in your PATH.
    echo Please install Python 3.10+ and add it to your PATH.
    pause
    exit /b 1
)

:: Verify model artifact exists; if not, train it automatically
if not exist "models\matchlens_model.joblib" (
    echo [INFO] Model artifact not found. Training model locally now...
    python -m matchlens.modeling.train
    if %errorlevel% neq 0 (
        echo [ERROR] Training failed. Please check errors above.
        pause
        exit /b 1
    )
    echo [SUCCESS] Model trained and saved to models/matchlens_model.joblib.
    echo.
)

:: Verify frontend build exists
if not exist "frontend\dist\index.html" (
    echo [INFO] Built frontend assets not found. Building React app...
    cd frontend
    call npm run build
    cd ..
    echo [SUCCESS] Frontend built successfully.
    echo.
)

echo Starting MatchLens FastAPI + React server...
echo Serving web application on: http://127.0.0.1:8000
echo.
echo Press CTRL+C to stop the server at any time.
echo.

:: Automatically open default browser after 2 seconds in the background
start "" cmd /c "ping 127.0.0.1 -n 3 >nul & start http://localhost:8000"

:: Start Uvicorn server
python -m uvicorn app:app --host 127.0.0.1 --port 8000 --reload

pause

