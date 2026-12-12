@echo off
setlocal
cd /d "%~dp0"
set "SIM=%LOCALAPPDATA%\IsaacSim\6.2.0"
set "PYTHONDONTWRITEBYTECODE=1"
if not exist "%SIM%\python.bat" (
  echo Missing Isaac Sim at "%SIM%".
  pause
  exit /b 1
)
if not exist "%~dp0Warehouse.usdc" (
  echo Warehouse.usdc is missing. See README.md to rebuild the scene.
  pause
  exit /b 1
)
echo Starting Warehouse Lab. Wait for the 3D viewport and Warehouse Lab panel.
call "%SIM%\python.bat" -B "%~dp0lab.py" %*
if errorlevel 1 (
  echo Warehouse Lab stopped with an error. Check the preceding messages.
  if "%~1"=="" pause
  exit /b 1
)
endlocal
