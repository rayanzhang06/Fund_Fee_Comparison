#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Flask Web应用 - 基金交易成本对比分析系统
提供本地化H5页面，在同一页面完成输入和输出
"""

from flask import Flask, render_template, request, jsonify
from datetime import datetime
import os
import sys

# 添加项目根目录到Python路径
web_dir = os.path.dirname(os.path.abspath(__file__))
project_root = os.path.dirname(os.path.dirname(web_dir))
sys.path.insert(0, project_root)

# 导入分析模块
from src.core.fund_data_fetcher import FundDataFetcher
from src.core.trading_cost_calculator import TradingCostCalculator
from src.core.ft_style_visualizer import FTStyleVisualizer

# 设置Flask模板和静态文件路径
template_dir = os.path.join(project_root, 'web_assets', 'templates')
static_dir = os.path.join(project_root, 'web_assets', 'static')

app = Flask(__name__, template_folder=template_dir, static_folder=static_dir)
app.config['JSON_AS_ASCII'] = False  # 支持中文JSON

# 初始化核心组件
data_fetcher = FundDataFetcher()
cost_calculator = TradingCostCalculator()
visualizer = FTStyleVisualizer()


@app.route('/')
def index():
    """主页"""
    return render_template('index.html')


@app.route('/api/analyze', methods=['POST'])
def analyze():
    """
    分析基金交易成本API

    接收参数:
    - fund_codes: 基金代码列表 (逗号分隔)
    - purchase_amount: 购入金额 (万元)
    - discount_rate: 买入费用折扣率 (0-1)

    返回JSON格式的分析结果
    """
    try:
        # 获取参数
        fund_codes_input = request.form.get('fund_codes', '')
        purchase_amount = float(request.form.get('purchase_amount', 1))
        discount_rate = float(request.form.get('discount_rate', 1.0))

        # 处理基金代码
        fund_codes_input = fund_codes_input.replace('，', ',')  # 替换中文逗号
        fund_codes = []
        for code in fund_codes_input.split(','):
            code = code.strip()
            clean_code = ''.join(c for c in code if c.isdigit())
            if clean_code and len(clean_code) == 6:
                fund_codes.append(clean_code)

        if not fund_codes:
            return jsonify({
                'success': False,
                'error': '请输入有效的6位数字基金代码'
            })

        # 验证基金代码并获取数据
        valid_codes = data_fetcher.validate_fund_codes(fund_codes)
        if not valid_codes:
            return jsonify({
                'success': False,
                'error': '所有基金代码都无效，请检查后重试'
            })

        funds_data = data_fetcher.get_multiple_funds_info(valid_codes)
        if not funds_data:
            return jsonify({
                'success': False,
                'error': '未能获取到任何基金数据'
            })

        # 计算交易成本
        funds_timelines = {}
        fund_names = {}

        for fund_code, info in funds_data.items():
            basic_info = info['basic_info']
            trading_rules = info['trading_rules']

            original_fund_name = basic_info.get('基金名称', f'基金-{fund_code}')
            fund_name = f"{original_fund_name}【{fund_code}】"
            fund_names[fund_code] = fund_name

            timeline = cost_calculator.calculate_cost_timeline(
                trading_rules, purchase_amount, discount_rate, max_months=24
            )
            funds_timelines[fund_code] = timeline

        # 生成图表HTML
        comparison_chart_html = generate_comparison_chart_html(
            funds_timelines, fund_names, purchase_amount, discount_rate
        )

        # 生成基金概况表格
        summary_table_html = generate_summary_table_html(funds_data)

        # 生成最优选择分析表
        optimal_table_html = generate_optimal_table_html(funds_timelines, fund_names)

        # 生成成本优势分析文字
        cost_advantage_html = generate_cost_advantage_html(funds_timelines, fund_names)

        # 准备返回数据
        result = {
            'success': True,
            'data': {
                'fund_count': len(funds_data),
                'purchase_amount': purchase_amount,
                'discount_rate': discount_rate,
                'funds_info': [],
                'summary_table': summary_table_html,
                'comparison_chart': comparison_chart_html,
                'optimal_table': optimal_table_html,
                'cost_advantage': cost_advantage_html
            }
        }

        # 添加各基金基本信息
        for fund_code, info in funds_data.items():
            basic_info = info['basic_info']
            result['data']['funds_info'].append({
                'code': fund_code,
                'name': fund_names[fund_code],
                'type': basic_info.get('基金类型', 'N/A'),
                'establish_date': basic_info.get('成立时间', 'N/A'),
                'scale': basic_info.get('最新规模', 'N/A'),
                'company': basic_info.get('基金公司', 'N/A')
            })

        return jsonify(result)

    except Exception as e:
        return jsonify({
            'success': False,
            'error': f'分析过程中出错: {str(e)}'
        })


def generate_comparison_chart_html(funds_timelines, fund_names, purchase_amount, discount_rate):
    """生成对比图表的HTML文件路径"""
    try:
        from bokeh.plotting import figure, save, output_file
        from bokeh.models import HoverTool, Legend, ColumnDataSource
        from bokeh.models import Div
        from bokeh.layouts import column
        import os

        # 创建web_assets/static/charts目录
        charts_dir = os.path.join(project_root, 'web_assets', 'static', 'charts')
        os.makedirs(charts_dir, exist_ok=True)

        # 生成唯一文件名
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S_%f")
        filename = f"chart_{timestamp}.html"
        filepath = os.path.join(charts_dir, filename)

        # 创建标题
        title_div = Div(text=f"""
        <div style="text-align: center; margin: 20px 0;">
            <h2 style="color: #2F4F4F; font-family: 'Microsoft YaHei', Arial, sans-serif;">
                基金交易成本对比分析
            </h2>
            <p style="color: #696969; font-family: 'Microsoft YaHei', Arial, sans-serif;">
                购入金额: {purchase_amount}万元 | 买入费用折扣: {discount_rate*100:.0f}%
            </p>
        </div>
        """)

        # 创建图表
        p = figure(
            title="基金交易成本对比分析",
            x_axis_label="持有月数",
            y_axis_label="总交易费率 (%)",
            width=1000,
            height=450,
            toolbar_location="above",
            tools="pan,wheel_zoom,box_zoom,reset,save"
        )

        # 设置样式
        p.title.text_font_size = "16pt"
        p.title.text_font = "Microsoft YaHei"
        p.title.align = "center"
        p.xaxis.axis_label_text_font_size = "12pt"
        p.yaxis.axis_label_text_font_size = "12pt"
        p.xaxis.axis_label_text_font = "Microsoft YaHei"
        p.yaxis.axis_label_text_font = "Microsoft YaHei"
        p.grid.grid_line_alpha = 0.3

        # 绘制各基金的成本曲线
        legend_items = []
        colors = visualizer.FT_COLORS

        for i, (fund_code, timeline_df) in enumerate(funds_timelines.items()):
            fund_display_name = fund_names.get(fund_code, f"基金-{fund_code}【{fund_code}】")
            color = colors[i % len(colors)]

            source = ColumnDataSource(data=dict(
                x=timeline_df['持有月数'].astype(float).tolist(),
                y=timeline_df['总交易费率'].astype(float).tolist(),
                fund_name=[fund_display_name] * len(timeline_df),
                fund_code=[fund_code] * len(timeline_df),
                purchase_fee=timeline_df['买入费用'].astype(float).tolist(),
                redemption_fee=timeline_df['卖出费用'].astype(float).tolist(),
                management_fee=timeline_df['基金管理费'].astype(float).tolist(),
                custody_fee=timeline_df['基金托管费'].astype(float).tolist()
            ))

            line = p.line('x', 'y', source=source, line_width=3, color=color, alpha=0.8)
            circle = p.scatter('x', 'y', source=source, size=6, color=color, alpha=0.8)
            legend_items.append((fund_display_name, [line, circle]))

        # 添加工具提示
        hover = HoverTool(
            tooltips=[
                ("基金信息", "@fund_name"),
                ("基金代码", "@fund_code"),
                ("持有月数", "@x 个月"),
                ("总费率", "@y{0.00}%"),
                ("买入费用", "@purchase_fee{0.00}%"),
                ("卖出费用", "@redemption_fee{0.00}%"),
                ("管理费", "@management_fee{0.00}%"),
                ("托管费", "@custody_fee{0.00}%")
            ]
        )
        p.add_tools(hover)

        # 设置图例
        legend = Legend(items=legend_items, location="top_right")
        legend.label_text_font = "Microsoft YaHei"
        legend.label_text_font_size = "11pt"
        p.add_layout(legend, 'right')
        p.legend.click_policy = "hide"

        # 创建布局
        layout = column(title_div, p)

        # 保存为HTML文件
        output_file(filepath, title="基金交易成本对比")
        save(layout)

        # 返回iframe HTML
        return f'''
        <iframe src="/static/charts/{filename}"
                width="100%"
                height="550"
                frameborder="0"
                style="border: 1px solid #ddd; border-radius: 8px;">
        </iframe>
        '''

    except Exception as e:
        import traceback
        error_details = traceback.format_exc()
        print(f"图表生成错误: {error_details}")
        return f'<div class="error">图表生成失败: {str(e)}</div>'


def generate_summary_table_html(funds_data):
    """生成基金概况表格HTML"""
    rows = []
    for fund_code, info in funds_data.items():
        basic_info = info['basic_info']
        rows.append(f"""
        <tr>
            <td>{fund_code}</td>
            <td>{basic_info.get('基金名称', 'N/A')}</td>
            <td>{basic_info.get('基金类型', 'N/A')}</td>
            <td>{basic_info.get('成立时间', 'N/A')}</td>
            <td>{basic_info.get('最新规模', 'N/A')}</td>
            <td>{basic_info.get('基金公司', 'N/A')}</td>
        </tr>
        """)

    return f"""
    <table class="data-table">
        <thead>
            <tr>
                <th>基金代码</th>
                <th>基金名称</th>
                <th>基金类型</th>
                <th>成立时间</th>
                <th>最新规模</th>
                <th>基金公司</th>
            </tr>
        </thead>
        <tbody>
            {''.join(rows)}
        </tbody>
    </table>
    """


def generate_optimal_table_html(funds_timelines, fund_names):
    """生成最优选择分析表HTML"""
    time_points = [1, 3, 6, 12, 18, 24]
    rows = []

    for months in time_points:
        min_cost = float('inf')
        best_fund_name = None
        all_costs = []

        for fund_code, timeline in funds_timelines.items():
            fund_name = fund_names[fund_code]
            month_data = timeline[timeline['持有月数'] == months]
            if not month_data.empty:
                cost = month_data.iloc[0]['总交易费率']
                all_costs.append((fund_name, cost))

                if cost < min_cost:
                    min_cost = cost
                    best_fund_name = fund_name

        all_costs.sort(key=lambda x: x[1])
        costs_text = " | ".join([f"{name}: {cost:.2f}%" for name, cost in all_costs[:3]])

        rows.append(f"""
        <tr>
            <td>{months}个月</td>
            <td class="best-fund">{best_fund_name}</td>
            <td class="best-cost">{min_cost:.2f}%</td>
            <td class="comparison">{costs_text}</td>
        </tr>
        """)

    return f"""
    <table class="data-table optimal-table">
        <thead>
            <tr>
                <th>持有期</th>
                <th>最优基金</th>
                <th>最低费率</th>
                <th>前三名对比</th>
            </tr>
        </thead>
        <tbody>
            {''.join(rows)}
        </tbody>
    </table>
    """


def generate_cost_advantage_html(funds_timelines, fund_names):
    """生成成本优势分析文字HTML"""
    # 收集所有月份的最优基金信息
    all_months = set()
    for timeline_df in funds_timelines.values():
        all_months.update(timeline_df['持有月数'].tolist())
    all_months = sorted(list(all_months))

    min_cost_data = {}
    for month in all_months:
        min_cost = float('inf')
        best_fund = None
        best_fund_name = None

        for fund_code, timeline_df in funds_timelines.items():
            month_data = timeline_df[timeline_df['持有月数'] == month]
            if not month_data.empty:
                cost = month_data.iloc[0]['总交易费率']
                if cost < min_cost:
                    min_cost = cost
                    best_fund = fund_code
                    best_fund_name = fund_names.get(fund_code, f'基金-{fund_code}【{fund_code}】')

        if best_fund:
            min_cost_data[month] = {
                'fund_code': best_fund,
                'fund_name': best_fund_name,
                'cost': min_cost
            }

    # 分析优势变化区间
    advantage_periods = []
    current_best = None
    start_month = None

    for month in sorted(min_cost_data.keys()):
        best_fund = min_cost_data[month]['fund_code']

        if current_best != best_fund:
            if current_best is not None and start_month is not None:
                end_month = month - 1
                advantage_periods.append({
                    'start': start_month,
                    'end': end_month,
                    'fund_name': min_cost_data.get(start_month, {}).get('fund_name', current_best)
                })

            current_best = best_fund
            start_month = month

    if current_best is not None and start_month is not None:
        max_month = max(min_cost_data.keys())
        advantage_periods.append({
            'start': start_month,
            'end': max_month,
            'fund_name': min_cost_data.get(start_month, {}).get('fund_name', current_best)
        })

    # 生成文字描述
    if not advantage_periods:
        return ""

    text_parts = []
    for i, period in enumerate(advantage_periods):
        if len(advantage_periods) == 1:
            text_parts.append(f"在所有持有期内，<strong>{period['fund_name']}</strong>成本最优")
        else:
            if i == 0:
                if period['end'] == period['start']:
                    text_parts.append(f"持有期限={period['start']}个月时")
                else:
                    text_parts.append(f"持有期限≤{period['end']}个月时")
            elif i == len(advantage_periods) - 1:
                prev_end = advantage_periods[i-1]['end']
                text_parts.append(f"{prev_end}个月<持有期限时")
            else:
                prev_end = advantage_periods[i-1]['end']
                text_parts.append(f"{prev_end}个月<持有期限≤{period['end']}个月时")

            text_parts.append(f"<strong>{period['fund_name']}</strong>成本最优")

            if i < len(advantage_periods) - 1:
                text_parts.append("；")

    description = "".join(text_parts)

    return f"""
    <div class="cost-advantage">
        <h4>📈 成本优势分析</h4>
        <p>{description}</p>
    </div>
    """


if __name__ == '__main__':
    print("="*60)
    print("  基金交易成本对比分析系统 - Web版")
    print("="*60)
    print("\n🚀 正在启动服务器...")
    print("📱 访问地址: http://127.0.0.1:5000")
    print("📝 按 Ctrl+C 停止服务器\n")

    # 启动Flask应用
    app.run(host='127.0.0.1', port=5000, debug=True)
