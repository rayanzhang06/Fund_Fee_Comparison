@echo off
REM 启动Web版基金交易成本对比分析系统

echo ==========================================
echo   基金交易成本对比分析系统 - Web版
echo ==========================================
echo.

REM 检查Flask是否已安装
python -c "import flask" 2>nul
if errorlevel 1 (
    echo 📦 检测到Flask未安装，正在安装...
    pip install Flask>=3.0.0
    echo.
)

REM 启动应用
echo 🚀 正在启动Web服务器...
echo.
python app.py
pause
