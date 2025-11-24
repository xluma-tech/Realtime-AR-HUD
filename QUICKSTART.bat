@echo off
echo.
echo ========================================
echo   JARVIS AR - QUICK START
echo ========================================
echo.
echo This will:
echo  1. Activate virtual environment
echo  2. Create sample 3D models
echo  3. Launch Jarvis AR
echo.
echo Press any key to continue...
pause >nul

call venv\Scripts\activate.bat

echo.
echo Creating sample models...
python create_sample_models.py

echo.
echo.
echo ========================================
echo   LAUNCHING JARVIS AR
echo ========================================
echo.
echo CONTROLS:
echo   SPACE - Load 3D/2D file
echo   TAB   - Switch models
echo   F     - Fullscreen
echo   ESC   - Exit
echo.
echo GESTURES:
echo   POINT      - Select/Delete
echo   PINCH      - Zoom
echo   GRAB       - Rotate
echo   OPEN PALM  - Reset
echo.
echo Starting in 3 seconds...
timeout /t 3 >nul

python camera2.py

pause
