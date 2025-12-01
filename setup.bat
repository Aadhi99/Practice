@echo off
echo.
echo ========================================
echo  Stock Analysis Application Setup
echo ========================================
echo.

echo Checking Python installation...
python --version >nul 2>&1
if errorlevel 1 (
    echo ERROR: Python is not installed or not in PATH
    echo Please install Python 3.8 or higher from https://python.org
    pause
    exit /b 1
)

python --version
echo.

echo Installing required packages...
python -m pip install --upgrade pip
python -m pip install -r requirements.txt

if errorlevel 1 (
    echo.
    echo ERROR: Failed to install some packages
    echo Please check the error messages above
    pause
    exit /b 1
)

echo.
echo Running tests...
python test_app.py

echo.
echo ========================================
echo  Setup Complete!
echo ========================================
echo.
echo You can now use the application:
echo   1. Web App: streamlit run app.py
echo   2. CLI: python cli.py AAPL
echo   3. Jupyter: jupyter notebook examples.ipynb
echo.
echo Remember: This is for educational purposes only!
echo.
pause
