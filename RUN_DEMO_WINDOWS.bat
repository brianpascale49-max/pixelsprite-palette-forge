@echo off
setlocal
cd /d "%~dp0"
python cli\pixelsprite_batch.py --mode demo --input examples --out _demo_out
if errorlevel 1 (
  echo Check your Python installation and the recipe files.
  pause
  exit /b 1
)
echo Open _demo_out to view your sprites and atlas.
pause
