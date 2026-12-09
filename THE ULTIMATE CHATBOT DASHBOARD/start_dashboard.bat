@echo off
setlocal
cd /d "%~dp0"

rem ===========================================================================
rem PROCESS STEP 09 of 11 - One-click launcher for the Flask RAG server
rem ===========================================================================
set "PY="
where py >nul 2>nul && set "PY=py -3"
if not defined PY (
  where python >nul 2>nul && set "PY=python"
)
if not defined PY (
  echo [ERROR] Python 3 was not found on this machine.
  echo Install Python 3.10 or newer from https://www.python.org/downloads/ and try again.
  pause
  exit /b 1
)

echo Using interpreter: %PY%

rem ---------------------------------------------------------------------------
rem Install the small requirement set if it is missing.
rem ---------------------------------------------------------------------------
%PY% -c "import flask, flask_cors, pypdf" >nul 2>nul
if errorlevel 1 (
  echo Installing dependencies from requirements.txt ...
  %PY% -m pip install -r requirements.txt
)

echo Starting Hospital Operations + Gen 3 Self-Healing RAG Studio on http://127.0.0.1:8502 ...
rem Open the browser a few seconds later so the server is already listening.
start "" powershell -NoProfile -WindowStyle Hidden -Command "Start-Sleep -Seconds 4; Start-Process 'http://127.0.0.1:8502'"
%PY% rag_server.py

echo.
echo The studio has stopped.
pause
endlocal
