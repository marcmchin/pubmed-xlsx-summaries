#!/bin/bash
echo "Creating Python virtual environment..."
python3 -m venv .venv

echo "Activating virtual environment..."
source .venv/bin/activate

echo "Installing dependencies..."
pip install -r requirements.txt

echo
echo "Setup complete!"
echo "To run the script:"
echo "1. Activate the virtual environment: source .venv/bin/activate"
echo "2. Run: python summarize_pubmed.py"
