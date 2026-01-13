@echo off
REM 基金购买判断系统 - 快速启动脚本 (Windows)

echo ============================================================
echo         基金购买判断系统 - 快速启动
echo ============================================================

REM 检查Python
python --version >nul 2>&1
if errorlevel 1 (
    echo ❌ 未找到Python，请先安装Python
    pause
    exit /b 1
)

REM 切换到脚本所在目录
cd /d "%~dp0"

echo 📍 当前目录: %CD%
echo.

REM 检查是否需要安装依赖
if not exist "__pycache__" (
    echo 🔧 首次运行，正在安装依赖...
    python install.py
    echo.
)

REM 运行主程序
echo 🚀 启动基金购买判断系统...
echo.
python main.py

pause