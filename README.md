# 基金交易成本对比分析系统

一个专业的Python基金交易成本对比分析工具，帮助投资者对比不同基金的交易成本，做出明智的投资决策。

## 快速开始

### 前置要求
- Python 3.8 或更高版本
- 网络连接（用于获取基金数据）

### 首次安装

```bash
# 安装依赖
python scripts/install.py
```

### 命令行版本

```bash
# macOS/Linux
./scripts/start.sh

# Windows
scripts\start.bat
```

### Web版本

```bash
# macOS/Linux
./scripts/start_web.sh

# Windows
scripts\start_web.bat
```

然后访问: http://127.0.0.1:5000

## 项目结构

```
基金费用对比/
├── src/              # 源代码
│   ├── core/         # 核心业务模块
│   └── web/          # Web应用模块
├── scripts/          # 启动脚本和主程序
├── docs/             # 文档
├── outputs/          # 输出文件
│   ├── reports/      # HTML报告
│   ├── charts/       # 图表文件
│   └── logs/         # 日志文件
├── web_assets/       # Web资源
│   ├── templates/    # HTML模板
│   └── static/       # 静态文件
└── deprecated/       # 已废弃的代码
```

## 功能特点

- 📊 **多基金对比** - 支持同时分析多只基金的交易成本
- 📈 **成本可视化** - FT风格的专业图表展示
- 💰 **全面成本分析** - 包括买入费、卖出费、管理费、托管费等
- 🎯 **最优推荐** - 自动识别各持有期的最优基金选择
- 🌐 **双模式支持** - 命令行版本和Web界面版本

## 文档

- [CLAUDE.md](docs/CLAUDE.md) - 项目开发指南
- [WEB_README.md](docs/WEB_README.md) - Web版本说明
- [项目结构说明.md](docs/项目结构说明.md) - 详细项目结构

## 技术栈

- **数据获取**: akshare (中国金融数据API)
- **数据处理**: pandas, numpy
- **可视化**: bokeh (交互式图表)
- **Web框架**: Flask
- **开发语言**: Python 3.8+

## 许可证

本项目仅供学习和研究使用。

## 联系方式

如有问题或建议，欢迎反馈。
