# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

This is a **基金交易成本对比分析系统** (Fund Trading Cost Comparison Analysis System) - a Python application that helps investors compare trading costs across multiple mutual funds to make informed purchase decisions.

The system fetches fund data from akshare (Chinese financial data API), calculates trading costs over different holding periods (1-24 months), and generates interactive HTML reports with FT (Financial Times) style visualizations using Bokeh.

## Quick Start Commands

### Running the Application
```bash
# Primary entry point
python main.py

# Using platform-specific scripts
./start.sh          # macOS/Linux
start.bat           # Windows

# Installation (first time only)
python install.py   # Installs dependencies from requirements.txt
```

### Testing
```bash
# Run comprehensive system test
python tests/final_test.py
python tests/final_verification.py
python tests/test_complete_workflow.py

# Run quick test
python tests/quick_test.py

# Test specific features
python tests/test_auto_open.py           # Test auto-open HTML report
python tests/test_comprehensive_report.py # Test report generation
```

### Environment Setup
- Python version: >= 3.8 (tested with 3.14)
- All dependencies are managed in `requirements.txt`
- Virtual environment is already set up in `venv/` directory

## Core Architecture

### Module Structure

The system follows a **modular pipeline architecture** with clear separation of concerns:

```
用户输入 (User Input)
    ↓
FundDataFetcher (数据获取层)
    ↓
TradingCostCalculator (计算层)
    ↓
FTStyleVisualizer (可视化层)
    ↓
HTML报告输出 (HTML Report)
```

### Key Modules

1. **fund_data_fetcher.py** - Data Fetching Layer
   - Uses `akshare` library to fetch fund data from Chinese financial APIs
   - Implements caching mechanism to avoid redundant API calls
   - Fetches two types of data per fund:
     - Basic info: fund name, type, establishment date, scale, management company
     - Trading rules: purchase fees, redemption fees, management fees, custody fees
   - Validates fund codes (must be 6-digit numbers)

2. **trading_cost_calculator.py** - Cost Calculation Engine
   - Parses complex fee structure conditions (e.g., "0.0万<买入金额<100.0万")
   - Calculates costs for 5 components:
     - 买入费用 (Purchase fee) - one-time, discounted by user input
     - 卖出费用 (Redemption fee) - depends on holding period
     - 基金管理费 (Management fee) - annual rate, prorated by months
     - 基金托管费 (Custody fee) - annual rate, prorated by months
     - 其他费用 (Other fees) - annual rate, prorated by months
   - Generates timeline DataFrame (1-24 months) for each fund
   - **Key limitation**: Does not support purchase amounts >= 1000万 (10 million CNY)

3. **ft_style_visualizer.py** - Visualization Layer
   - Creates Bokeh-based interactive charts with FT style
   - FT style characteristics:
     - Color palette: Professional, muted colors (blue, orange, green, red, etc.)
     - Font: Microsoft YaHei (for Chinese support)
     - Large font sizes (14pt-18pt) for PPT presentation
     - Clean grid lines (alpha=0.3)
     - No background color
   - Generates comprehensive HTML reports with:
     - Fund summary table
     - Trading rules display
     - Cost comparison line chart
     - Cost breakdown stacked bar charts
     - Optimal fund analysis table
     - Cost advantage narrative text

4. **main.py** - Main Application Controller
   - `FundAnalysisSystem` class orchestrates the entire workflow
   - User input handling with smart validation:
     - Cleans hidden/non-printable characters
     - Converts Chinese commas to English commas
     - Extracts pure numbers from mixed input
     - Validates 6-digit fund code format
   - Generates timestamped output files in `results/` directory
   - Auto-opens HTML report in default browser (cross-platform)

### Data Flow

```
Input: fund_codes (List[str]), purchase_amount (float), discount_rate (float)
  ↓
For each fund_code:
  1. Fetch basic info → Dict[str, str]
  2. Fetch trading rules → DataFrame
  3. Parse fees and calculate timeline → DataFrame (24 rows × 6 columns)
  4. Store in funds_data: Dict[fund_code, timeline_df]
  ↓
Visualization:
  - Comparison chart: All funds on one line chart
  - Breakdown charts: Stacked bars for each fund
  - Analysis tables: Optimal funds at key time points
  ↓
Output: Single comprehensive HTML file
```

### Important Data Structures

**Trading Rules DataFrame** (from akshare):
```
费用类型        | 条件或名称                  | 费用
买入规则       | 0.0万<买入金额<100.0万     | 1.5
卖出规则       | 0.0天<持有期限<7.0天       | 1.5
其他费用       | 基金管理费                 | 1.2
其他费用       | 基金托管费                 | 0.2
```

**Timeline DataFrame** (calculated output):
```
持有月数 | 买入费用 | 卖出费用 | 基金管理费 | 基金托管费 | 其他费用 | 总交易费率
1       | 0.15     | 1.5     | 0.1       | 0.017     | 0.0     | 1.767
2       | 0.15     | 1.5     | 0.2       | 0.033     | 0.0     | 1.883
...
```

## Development Guidelines

### Adding New Features

1. **New fee types**: Add to `TradingCostCalculator` methods:
   - Add parsing method: `parse_new_fee_type()`
   - Update `calculate_total_cost()` to include new fee
   - Update `calculate_cost_timeline()` columns

2. **New visualizations**: Add to `FTStyleVisualizer` class:
   - Follow FT style: use `FT_COLORS` palette, Microsoft YaHei font
   - Accept DataFrames as input, return Bokeh figure
   - Integrate into `create_comprehensive_report()`

3. **Modifying workflow**: Update `FundAnalysisSystem.run()` in main.py

### Testing Strategy

- **Unit testing**: Test individual modules in `tests/` directory
- **Integration testing**: Use `tests/final_test.py` for full workflow
- **Debugging**: Use `tests/debug_*.py` files for isolated testing
- **Verification**: Use `tests/final_verification.py` before committing changes

### Code Style Conventions

- **Encoding**: All files use UTF-8 encoding (explicit in file headers)
- **Chinese comments**: Extensive Chinese comments for business logic
- **Logging**: Use Python's `logging` module (configured in main.py)
- **Error handling**: Try-except blocks with logging warnings, not failures
- **Type hints**: Used in function signatures (List, Dict, Optional)

### Output File Management

- All outputs go to `results/` directory (auto-created)
- File naming: `fund_analysis_report_YYYYMMDD_HHMMSS.html`
- Fund summary table: `funds_summary.html` (in root)
- Logs: `fund_analysis.log` (in root)
- **Never overwrite**: Timestamps prevent file overwrites

### Known Limitations

1. Purchase amount >= 1000万 is not supported (hardcoded in fee rules)
2. Chinese fund codes only (6-digit format validation)
3. Requires internet connection (akshare API)
4. Holding period calculation uses approximate 30 days/month
5. Some funds may have missing data (skipped with warning)

### Critical Dependencies

- **akshare** >= 1.11.0: Chinese financial data API (data source)
- **bokeh** >= 3.2.0: Interactive visualization library
- **pandas** >= 2.0.0: Data manipulation
- **numpy** >= 1.24.0: Numerical computing

### Common Issues

1. **Encoding errors**: Ensure all files are UTF-8 encoded
2. **Chinese font**: Bokeh charts use "Microsoft YaHei", may need fallback
3. **API failures**: akshare requires internet; fund codes must be valid
4. **Browser auto-open**: Cross-platform detection in `open_html_report()`
5. **Memory issues**: Large fund lists may cause slow visualization

### File Naming Convention (Fund Display)

- **Format**: `基金名称【基金代码】`
- Example: `华夏成长混合【000001】`
- Ensures uniqueness when funds share similar names
- Used throughout visualization and tables
