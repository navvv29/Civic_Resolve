@echo off
echo ============================================
echo  CivicResolve Secure - Starting Server
echo  AI-Powered Governance Intelligence Platform
echo ============================================
echo.
echo Installing dependencies...
pip install -r requirements.txt
echo.
echo Starting server...
python app.py
pause
