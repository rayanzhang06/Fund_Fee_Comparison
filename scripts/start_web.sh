#!/bin/bash
# 启动Web版基金交易成本对比分析系统

echo "=========================================="
echo "  基金交易成本对比分析系统 - Web版"
echo "=========================================="
echo ""

# 切换到项目根目录
script_dir="$(cd "$(dirname "$0")" && pwd)"
cd "$script_dir/.." || exit 1

# 检查Flask是否已安装
if ! python3 -c "import flask" 2>/dev/null; then
    echo "📦 检测到Flask未安装，正在安装..."
    pip install Flask>=3.0.0
    echo ""
fi

# 启动应用
echo "🚀 正在启动Web服务器..."
echo "📱 访问地址: http://127.0.0.1:5000"
echo "📝 按 Ctrl+C 停止服务器"
echo ""
python3 src/web/app.py
