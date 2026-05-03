@echo off
echo.
echo  ==========================================
echo   Deep Learning Lab - Starting Portal...
echo  ==========================================
echo.
echo  Installing core dependencies...
pip install flask flask-cors pillow numpy scikit-learn PyMuPDF python-docx --quiet

echo.
echo  Starting server...
echo  Open browser at: http://localhost:5000
echo.
python DL_Portal/app.py
pause
