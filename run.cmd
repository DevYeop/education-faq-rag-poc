@echo off
setlocal
pushd "%~dp0"
set "PYTHONDONTWRITEBYTECODE=1"
curl.exe -fsS --max-time 2 http://127.0.0.1:8501/_stcore/health >nul 2>&1
if not errorlevel 1 (
    start "" http://127.0.0.1:8501
    exit /b 0
)
python -c "import langgraph.graph, openai, pydantic, streamlit" >nul 2>&1
if errorlevel 1 (
    python -m pip install -r requirements.txt
    if errorlevel 1 goto failed
)
python -m streamlit run app.py --server.address 127.0.0.1 --server.port 8501 --browser.gatherUsageStats false
if not errorlevel 1 exit /b 0
:failed
pause
exit /b 1
