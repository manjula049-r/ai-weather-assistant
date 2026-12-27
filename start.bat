@echo off
REM ============================================================
REM  AI Weather Assistant - startup script
REM  Your API key lives in the .env file, not here.
REM  Just double-click this file to start the website.
REM ============================================================

echo Starting AI Weather Assistant on http://127.0.0.1:8000 ...
echo (Close this window to stop the app)
"C:\Users\manju\AppData\Local\Programs\Python\Python312\python.exe" -m uvicorn app.main:app --port 8000
pause
