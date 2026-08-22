@echo off
REM ============================================================
REM  AI-SOC Triage — Windows Setup & Run Script
REM  Run this from the project root folder
REM ============================================================

echo.
echo  ============================================================
echo   AI-Assisted Threat Detection ^& Triage System
echo   Mutebi Jonah Mark - Uganda Christian University
echo  ============================================================
echo.

REM Check Python is installed
python --version >nul 2>&1
if errorlevel 1 (
    echo  ERROR: Python not found. Install from https://python.org
    pause
    exit /b 1
)

REM Create virtual environment if it doesn't exist
if not exist "venv" (
    echo  [1] Creating virtual environment...
    python -m venv venv
    echo  Done.
) else (
    echo  [1] Virtual environment already exists.
)

REM Activate virtual environment
echo  [2] Activating virtual environment...
call venv\Scripts\activate.bat

REM Install dependencies
echo  [3] Installing dependencies...
pip install -r requirements.txt --quiet

REM Copy .env if not present
if not exist ".env" (
    echo  [4] Creating .env file...
    copy .env.example .env
) else (
    echo  [4] .env already exists.
)

REM Create folders
echo  [5] Creating data folders...
if not exist "data\raw"       mkdir data\raw
if not exist "data\processed" mkdir data\processed
if not exist "models"         mkdir models
if not exist "docs"           mkdir docs

echo.
echo  ============================================================
echo   Setup complete!
echo  ============================================================
echo.
echo  NEXT STEPS:
echo.
echo  1. Download NSL-KDD dataset:
echo     https://www.unb.ca/cic/datasets/nsl.html
echo     Place KDDTrain+.txt and KDDTest+.txt in data\raw\
echo.
echo  2. Run preprocessing:
echo     python src\preprocessing\preprocess.py
echo.
echo  3. Train anomaly detector:
echo     python src\detection\train_isolation_forest.py
echo.
echo  4. Train classifiers:
echo     python src\classification\train_classifier.py
echo.
echo  5. Run triage engine:
echo     python src\triage\triage_engine.py
echo.
echo  6. Start API server:
echo     uvicorn src.api.main:app --reload
echo.
echo  7. Run tests:
echo     pytest tests\ -v
echo.
pause
