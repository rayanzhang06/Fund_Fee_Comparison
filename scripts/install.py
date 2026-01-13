#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
环境安装脚本
自动安装项目所需的依赖包
"""

import subprocess
import sys
import os

def install_requirements():
    """安装依赖包"""
    print("🔧 开始安装项目依赖...")
    
    requirements = [
        "akshare>=1.11.0",
        "bokeh>=3.2.0", 
        "pandas>=2.0.0",
        "numpy>=1.24.0",
        "matplotlib>=3.7.0"
    ]
    
    for requirement in requirements:
        try:
            print(f"📦 安装 {requirement}...")
            subprocess.check_call([
                sys.executable, "-m", "pip", "install", requirement
            ])
            print(f"✅ {requirement} 安装成功")
        except subprocess.CalledProcessError as e:
            print(f"❌ {requirement} 安装失败: {e}")
            return False
    
    print("\n🎉 所有依赖安装完成！")
    return True

def check_python_version():
    """检查Python版本"""
    if sys.version_info < (3, 8):
        print("❌ 需要Python 3.8或更高版本")
        return False
    print(f"✅ Python版本: {sys.version}")
    return True

def main():
    """主函数"""
    print("="*60)
    print("     基金购买判断系统 - 环境配置")
    print("="*60)
    
    # 检查Python版本
    if not check_python_version():
        return
    
    # 安装依赖
    if install_requirements():
        print("\n" + "="*60)
        print("🚀 环境配置完成！")
        print("💡 运行方式: python main.py")
        print("="*60)
    else:
        print("\n❌ 环境配置失败，请检查错误信息")

if __name__ == "__main__":
    main()