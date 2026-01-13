#!/bin/bash
# 基金交易成本对比分析系统 - 命令行版启动脚本

echo "============================================================"
echo "  基金交易成本对比分析系统 - 命令行版"
echo "============================================================"

# 切换到脚本所在目录
cd "$(dirname "$0")" || exit 1

# 检查虚拟环境
if [ ! -d "../venv" ]; then
    echo "❌ 虚拟环境不存在"
    echo "💡 请先运行: python3 install.py"
    exit 1
fi

echo "📍 当前目录: $(pwd)"
echo ""

# 激活虚拟环境并运行
source ../venv/bin/activate
echo "🚀 启动命令行版本..."
echo ""
python main.py