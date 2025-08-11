@echo off
echo Installing dependencies...
pip install -r requirements.txt

echo Starting Momentum Backtester...
streamlit run momentum_backtester.py

pause