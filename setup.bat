@echo off
echo Creating Python virtual environment...
python -m venv .venv

echo Activating virtual environment...
call .venv\Scripts\activate

echo Installing dependencies...
pip install -r requirements.txt

echo.
echo Setup complete!
echo To run the script:
echo 1. Activate the virtual environment: call .venv\Scripts\activate
echo 2. Run: python summarize_pubmed.py
pause
