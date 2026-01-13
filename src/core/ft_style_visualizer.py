
#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
数据可视化模块
使用Bokeh创建符合FT风格的交互式图表
"""

import pandas as pd
import numpy as np
from bokeh.plotting import figure, save, output_file
from bokeh.models import HoverTool, Legend, ColumnDataSource, LabelSet, Div
from bokeh.layouts import column, row, gridplot
from bokeh.palettes import Category10
from bokeh.transform import dodge
from bokeh.io import show
from datetime import datetime
import os
from typing import Dict, List, Optional
import logging

logger = logging.getLogger(__name__)


class FTStyleVisualizer:
    """FT风格数据可视化器"""
    
    # FT风格配色方案
    FT_COLORS = [
        '#1f77b4',  # 蓝色
        '#ff7f0e',  # 橙色  
        '#2ca02c',  # 绿色
        '#d62728',  # 红色
        '#9467bd',  # 紫色
        '#8c564b',  # 棕色
        '#e377c2',  # 粉色
        '#7f7f7f',  # 灰色
        '#bcbd22',  # 橄榄色
        '#17becf'   # 青色
    ]
    
    def __init__(self):
        self.width = 1200
        self.height = 600
        self.font_size = "14pt"
        self.title_font_size = "18pt"
    
    def create_cost_comparison_chart(self, funds_data: Dict[str, pd.DataFrame], 
                                   fund_names: Dict[str, str],
                                   output_path: str = "fund_cost_comparison.html") -> str:
        """
        创建基金交易成本对比图表
        
        Args:
            funds_data: 各基金的成本时间线数据 {fund_code: timeline_df}
            fund_names: 基金代码到名称的映射 {fund_code: fund_name}
            output_path: 输出文件路径
            
        Returns:
            生成的HTML文件路径
        """
        # 创建图表
        p = figure(
            title="基金交易成本对比分析",
            x_axis_label="持有月数",
            y_axis_label="总交易费率 (%)",
            width=self.width,
            height=self.height,
            toolbar_location="above",
            tools="pan,wheel_zoom,box_zoom,reset,save"
        )
        
        # 设置标题样式
        p.title.text_font_size = self.title_font_size
        p.title.text_font = "Microsoft YaHei"
        p.title.align = "center"
        
        # 设置坐标轴样式
        p.xaxis.axis_label_text_font_size = self.font_size
        p.yaxis.axis_label_text_font_size = self.font_size
        p.xaxis.axis_label_text_font = "Microsoft YaHei"
        p.yaxis.axis_label_text_font = "Microsoft YaHei"
        
        # 添加网格线
        p.grid.grid_line_alpha = 0.3
        
        # 绘制各基金的成本曲线
        legend_items = []
        
        for i, (fund_code, timeline_df) in enumerate(funds_data.items()):
            fund_display_name = fund_names.get(fund_code, f"基金-{fund_code}【{fund_code}】")
            color = self.FT_COLORS[i % len(self.FT_COLORS)]
            
            # 确保数据类型正确并处理编码问题
            try:
                # 转换数据为字符串以避免编码问题
                fund_name_str = str(fund_display_name) if fund_display_name else f"基金-{fund_code}【{fund_code}】"
                fund_code_str = str(fund_code)
                
                # 确保数值数据为float类型
                x_data = timeline_df['持有月数'].astype(float).tolist()
                y_data = timeline_df['总交易费率'].astype(float).tolist()
                purchase_fee_data = timeline_df['买入费用'].astype(float).tolist()
                redemption_fee_data = timeline_df['卖出费用'].astype(float).tolist()
                management_fee_data = timeline_df['基金管理费'].astype(float).tolist()
                custody_fee_data = timeline_df['基金托管费'].astype(float).tolist()
                other_fee_data = timeline_df['其他费用'].astype(float).tolist()
                
                # 创建数据源
                source = ColumnDataSource(data=dict(
                    x=x_data,
                    y=y_data,
                    fund_name=[fund_name_str] * len(timeline_df),
                    fund_code=[fund_code_str] * len(timeline_df),
                    purchase_fee=purchase_fee_data,
                    redemption_fee=redemption_fee_data,
                    management_fee=management_fee_data,
                    custody_fee=custody_fee_data,
                    other_fee=other_fee_data
                ))
                
            except Exception as e:
                logger.warning(f"处理基金 {fund_code} 数据时出现问题: {e}")
                # 使用默认值继续处理
                fund_name_str = f"基金-{fund_code}【{fund_code}】"
                fund_code_str = str(fund_code)
                
                source = ColumnDataSource(data=dict(
                    x=timeline_df['持有月数'].tolist(),
                    y=timeline_df['总交易费率'].tolist(),
                    fund_name=[fund_name_str] * len(timeline_df),
                    fund_code=[fund_code_str] * len(timeline_df),
                    purchase_fee=timeline_df['买入费用'].tolist(),
                    redemption_fee=timeline_df['卖出费用'].tolist(),
                    management_fee=timeline_df['基金管理费'].tolist(),
                    custody_fee=timeline_df['基金托管费'].tolist(),
                    other_fee=timeline_df['其他费用'].tolist()
                ))
            
            # 绘制折线
            line = p.line('x', 'y', source=source, line_width=3, 
                         color=color, alpha=0.8)
            
            # 添加数据点
            circle = p.scatter('x', 'y', source=source, size=6, 
                              color=color, alpha=0.8)
            
            legend_items.append((fund_name_str, [line, circle]))
        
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
                ("托管费", "@custody_fee{0.00}%"),
                ("其他费用", "@other_fee{0.00}%")
            ]
        )
        p.add_tools(hover)
        
        # 设置图例
        legend = Legend(items=legend_items, location="top_right")
        legend.label_text_font = "Microsoft YaHei"
        legend.label_text_font_size = "12pt"
        p.add_layout(legend, 'right')
        p.legend.click_policy = "hide"
        
        # 输出文件
        output_file(output_path, title="基金交易成本对比")
        save(p)
        
        logger.info(f"图表已保存到: {output_path}")
        return output_path
    
    def create_cost_breakdown_chart(self, fund_code: str, timeline_df: pd.DataFrame,
                                  fund_name: str, output_path: Optional[str] = None) -> str:
        """
        创建单个基金的成本分解图表
        
        Args:
            fund_code: 基金代码
            timeline_df: 成本时间线数据
            fund_name: 基金名称
            output_path: 输出文件路径
            
        Returns:
            生成的HTML文件路径
        """
        if output_path is None:
            output_path = f"fund_{fund_code}_breakdown.html"
        
        # 准备数据
        months = timeline_df['持有月数'].tolist()
        
        # 创建堆叠条形图数据
        categories = ['买入费用', '卖出费用', '基金管理费', '基金托管费', '其他费用']
        colors = self.FT_COLORS[:len(categories)]
        
        data = {'months': [str(m) for m in months]}
        for category in categories:
            data[category] = timeline_df[category].tolist()
        
        source = ColumnDataSource(data=data)
        
        # 创建图表
        p = figure(
            x_range=[str(m) for m in months],
            title=f"{fund_name} ({fund_code}) 交易成本分解",
            x_axis_label="持有月数",
            y_axis_label="费率 (%)",
            width=self.width,
            height=self.height,
            toolbar_location="above"
        )
        
        # 设置样式
        p.title.text_font_size = self.title_font_size
        p.title.text_font = "Microsoft YaHei"
        p.xaxis.axis_label_text_font = "Microsoft YaHei"
        p.yaxis.axis_label_text_font = "Microsoft YaHei"
        
        # 创建堆叠条形图
        renderers = []
        for i, (category, color) in enumerate(zip(categories, colors)):
            if i == 0:
                r = p.vbar(x='months', top=category, width=0.6, 
                          source=source, color=color, legend_label=category)
            else:
                bottom_sum = categories[0]
                for j in range(1, i):
                    bottom_sum = f"{bottom_sum} + {categories[j]}"
                
                r = p.vbar(x='months', top=f"{bottom_sum} + {category}", 
                          bottom=bottom_sum, width=0.6,
                          source=source, color=color, legend_label=category)
            renderers.append(r)
        
        # 设置图例
        p.legend.location = "top_left"
        p.legend.label_text_font = "Microsoft YaHei"
        p.legend.click_policy = "hide"
        
        # 添加网格线
        p.grid.grid_line_alpha = 0.3
        
        # 输出文件
        output_file(output_path, title=f"{fund_name}成本分解")
        save(p)
        
        logger.info(f"成本分解图表已保存到: {output_path}")
        return output_path
    
    def create_summary_table_chart(self, funds_info: Dict, output_path: str = "funds_summary.html") -> str:
        """
        创建基金概况汇总表格
        
        Args:
            funds_info: 基金信息字典
            output_path: 输出文件路径
            
        Returns:
            生成的HTML文件路径
        """
        # 准备表格数据
        table_data = []
        for fund_code, info in funds_info.items():
            basic_info = info['basic_info']
            table_data.append({
                '基金代码': fund_code,
                '基金名称': basic_info.get('基金名称', 'N/A'),
                '基金类型': basic_info.get('基金类型', 'N/A'),
                '成立时间': basic_info.get('成立时间', 'N/A'),
                '最新规模': basic_info.get('最新规模', 'N/A'),
                '基金公司': basic_info.get('基金公司', 'N/A')
            })
        
        df = pd.DataFrame(table_data)
        
        # 创建HTML表格
        html_content = f"""
        <!DOCTYPE html>
        <html>
        <head>
            <meta charset="utf-8">
            <title>基金概况汇总</title>
            <style>
                body {{
                    font-family: "Microsoft YaHei", Arial, sans-serif;
                    margin: 20px;
                    background-color: #ffffff;
                }}
                h1 {{
                    color: #333;
                    text-align: center;
                    font-size: 24px;
                }}
                table {{
                    width: 100%;
                    border-collapse: collapse;
                    margin: 20px 0;
                    box-shadow: 0 2px 4px rgba(0,0,0,0.1);
                }}
                th, td {{
                    padding: 12px;
                    text-align: left;
                    border: 1px solid #ddd;
                }}
                th {{
                    background-color: #f8f9fa;
                    font-weight: bold;
                    color: #333;
                }}
                tr:nth-child(even) {{
                    background-color: #f9f9f9;
                }}
                tr:hover {{
                    background-color: #f5f5f5;
                }}
            </style>
        </head>
        <body>
            <h1>基金概况汇总</h1>
            {df.to_html(index=False, escape=False, classes='table')}
        </body>
        </html>
        """
        
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(html_content)
        
        logger.info(f"基金概况汇总表已保存到: {output_path}")
        return output_path
        
    def create_comprehensive_report(self, funds_data: Dict[str, pd.DataFrame], 
                                   fund_names: Dict[str, str],
                                   funds_info: Dict,
                                   purchase_amount: float,
                                   discount_rate: float,
                                   output_dir: str = "results") -> str:
        """
        创建包含所有分析结果的综合报告页面
        
        Args:
            funds_data: 各基金的成本时间线数据
            fund_names: 基金代码到名称的映射
            funds_info: 基金基本信息
            purchase_amount: 购入金额
            discount_rate: 买入费用折扣率
            output_dir: 输出目录
            
        Returns:
            生成的HTML文件路径
        """
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        output_path = os.path.join(output_dir, f"fund_analysis_report_{timestamp}.html")
        
        # 确保输出目录存在
        os.makedirs(output_dir, exist_ok=True)
        
        # 创建标题和说明
        title_div = Div(text=f"""
        <div style="text-align: center; margin: 20px 0;">
            <h1 style="color: #2F4F4F; font-family: 'Microsoft YaHei', Arial, sans-serif;">基金交易成本对比分析报告</h1>
            <h3 style="color: #696969; font-family: 'Microsoft YaHei', Arial, sans-serif;">分析时间: {datetime.now().strftime('%Y年%m月%d日 %H:%M')}</h3>
            <p style="color: #696969; font-family: 'Microsoft YaHei', Arial, sans-serif;">购入金额: {purchase_amount}万元 | 买入费用折扣: {discount_rate*100:.0f}%</p>
        </div>
        """, width=1200, height=120)
        
        # 创建基金概况汇总表
        summary_html = self._create_fund_summary_table(funds_info)
        summary_div = Div(text=f"""
        <div style="margin: 30px 0;">
            <h2 style="color: #2F4F4F; font-family: 'Microsoft YaHei', Arial, sans-serif; border-bottom: 2px solid #2F4F4F; padding-bottom: 10px;">📋 基金概况汇总</h2>
            {summary_html}
        </div>
        """, width=1200)
        
        # 创建基金收费规则表格
        charging_rules_html = self._create_fund_charging_rules_table(funds_info)
        charging_rules_div = Div(text=f"""
        <div style="margin: 30px 0;">
            <h2 style="color: #2F4F4F; font-family: 'Microsoft YaHei', Arial, sans-serif; border-bottom: 2px solid #2F4F4F; padding-bottom: 10px;">💳 基金收费规则</h2>
            {charging_rules_html}
        </div>
        """, width=1200)
        
        # 创建成本优势分析文字
        cost_advantage_text = self._create_cost_advantage_text(funds_data, fund_names)
        cost_advantage_div = Div(text=cost_advantage_text, width=1200) if cost_advantage_text else None
        
        # 创建交易成本对比图表
        comparison_plot = self._create_comparison_plot(funds_data, fund_names)
        
        # 创建最优选择分析表
        optimal_analysis_html = self._create_optimal_analysis_table(funds_data, fund_names)
        optimal_div = Div(text=f"""
        <div style="margin: 30px 0;">
            <h2 style="color: #2F4F4F; font-family: 'Microsoft YaHei', Arial, sans-serif; border-bottom: 2px solid #2F4F4F; padding-bottom: 10px;">🏆 各持有期最优选择</h2>
            {optimal_analysis_html}
        </div>
        """, width=1200)
        
        # 创建成本分解图表（每行2个图表）
        breakdown_plots = []
        fund_codes = list(funds_data.keys())
        
        for i in range(0, len(fund_codes), 2):
            row_plots = []
            for j in range(2):
                if i + j < len(fund_codes):
                    fund_code = fund_codes[i + j]
                    fund_name = fund_names[fund_code]
                    timeline_df = funds_data[fund_code]
                    
                    breakdown_plot = self._create_single_breakdown_plot(
                        fund_code, timeline_df, fund_name
                    )
                    row_plots.append(breakdown_plot)
            
            # 只有当row_plots不为空时才创建row
            if row_plots:
                if len(row_plots) == 1:
                    # 单个图表时直接添加，不需要填充None
                    breakdown_plots.append(row([row_plots[0]]))
                else:
                    # 多个图表时正常创建row
                    breakdown_plots.append(row(row_plots))
        
        # 创建成本分解标题
        breakdown_title_div = Div(text="""
        <div style="margin: 30px 0 20px 0;">
            <h2 style="color: #2F4F4F; font-family: 'Microsoft YaHei', Arial, sans-serif; border-bottom: 2px solid #2F4F4F; padding-bottom: 10px;">📊 各基金成本分解详情</h2>
        </div>
        """, width=1200)
        
        # 创建其他费用详情备注表格
        other_fees_detail_html = self._create_other_fees_detail_table(funds_info)
        other_fees_div = Div(text=other_fees_detail_html, width=1200) if other_fees_detail_html else None
        
        # 组装所有组件
        layout_components = [title_div, summary_div, charging_rules_div]
        
        # 添加交易成本对比分析模块（文字+图表）
        comparison_title_div = Div(text="""
        <div style="margin: 30px 0 10px 0;">
            <h2 style="color: #2F4F4F; font-family: 'Microsoft YaHei', Arial, sans-serif; border-bottom: 2px solid #2F4F4F; padding-bottom: 10px;">📈 交易成本对比分析</h2>
        </div>
        """, width=1200)
        layout_components.append(comparison_title_div)
        
        if cost_advantage_div:
            layout_components.append(cost_advantage_div)
        layout_components.append(comparison_plot)
        
        layout_components.extend([optimal_div, breakdown_title_div] + breakdown_plots)
        
        # 如果有其他费用详情，添加到布局中
        if other_fees_div:
            layout_components.append(other_fees_div)
        
        # 创建最终布局
        final_layout = column(*layout_components)
        
        # 输出文件
        output_file(output_path, title="基金交易成本对比分析报告")
        save(final_layout)
        
        logger.info(f"综合分析报告已保存到: {output_path}")
        return output_path
    
    def _create_fund_summary_table(self, funds_info: Dict) -> str:
        """创建基金概况汇总表格HTML"""
        table_rows = []
        
        for fund_code, info in funds_info.items():
            basic_info = info['basic_info']
            table_rows.append(f"""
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
        <table style="width: 100%; border-collapse: collapse; margin: 20px 0; box-shadow: 0 2px 4px rgba(0,0,0,0.1); font-family: 'Microsoft YaHei', Arial, sans-serif;">
            <thead>
                <tr style="background-color: #f8f9fa;">
                    <th style="padding: 12px; text-align: left; border: 1px solid #ddd; font-weight: bold; color: #333;">基金代码</th>
                    <th style="padding: 12px; text-align: left; border: 1px solid #ddd; font-weight: bold; color: #333;">基金名称</th>
                    <th style="padding: 12px; text-align: left; border: 1px solid #ddd; font-weight: bold; color: #333;">基金类型</th>
                    <th style="padding: 12px; text-align: left; border: 1px solid #ddd; font-weight: bold; color: #333;">成立时间</th>
                    <th style="padding: 12px; text-align: left; border: 1px solid #ddd; font-weight: bold; color: #333;">最新规模</th>
                    <th style="padding: 12px; text-align: left; border: 1px solid #ddd; font-weight: bold; color: #333;">基金公司</th>
                </tr>
            </thead>
            <tbody>
                {''.join(table_rows)}
            </tbody>
        </table>
        """
    
    def _create_fund_charging_rules_table(self, funds_info: Dict) -> str:
        """创建基金收费规则表格"""
        from trading_cost_calculator import TradingCostCalculator
        calculator = TradingCostCalculator()
        
        fund_rules_html = []
        
        for fund_code, info in funds_info.items():
            basic_info = info['basic_info']
            trading_rules = info['trading_rules']
            fund_name = basic_info.get('基金名称', f'基金-{fund_code}')
            
            # 获取所有交易规则汇总
            rules_summary = calculator.get_all_trading_rules_summary(trading_rules)
            
            # 创建买入规则表格
            purchase_rows = []
            for rule in rules_summary['买入规则']:
                purchase_rows.append(f"""
                <tr>
                    <td style="padding: 8px; border: 1px solid #ddd;">{rule['条件']}</td>
                    <td style="padding: 8px; border: 1px solid #ddd; text-align: center; color: #d63384; font-weight: bold;">{rule['费率']}</td>
                </tr>
                """)
            
            # 创建卖出规则表格
            redemption_rows = []
            for rule in rules_summary['卖出规则']:
                redemption_rows.append(f"""
                <tr>
                    <td style="padding: 8px; border: 1px solid #ddd;">{rule['条件']}</td>
                    <td style="padding: 8px; border: 1px solid #ddd; text-align: center; color: #d63384; font-weight: bold;">{rule['费率']}</td>
                </tr>
                """)
            
            # 创建其他费用表格
            other_fee_rows = []
            for rule in rules_summary['其他费用']:
                other_fee_rows.append(f"""
                <tr>
                    <td style="padding: 8px; border: 1px solid #ddd;">{rule['费用名称']}</td>
                    <td style="padding: 8px; border: 1px solid #ddd; text-align: center; color: #d63384; font-weight: bold;">{rule['年费率']}</td>
                </tr>
                """)
            
            fund_rules_html.append(f"""
            <div style="margin: 30px 0; border: 1px solid #ddd; border-radius: 8px; padding: 20px; background-color: #fafafa;">
                <h3 style="color: #2F4F4F; margin-bottom: 20px; border-bottom: 1px solid #ddd; padding-bottom: 10px;">{fund_name}【{fund_code}】 - 收费规则</h3>
                
                <div style="display: flex; gap: 20px; flex-wrap: wrap;">
                    <!-- 买入规则 -->
                    <div style="flex: 1; min-width: 300px;">
                        <h4 style="color: #666; margin-bottom: 10px;">💰 买入规则</h4>
                        <table style="width: 100%; border-collapse: collapse; font-size: 12px;">
                            <thead>
                                <tr style="background-color: #e3f2fd;">
                                    <th style="padding: 8px; border: 1px solid #ddd; font-weight: bold;">购买金额条件</th>
                                    <th style="padding: 8px; border: 1px solid #ddd; font-weight: bold;">费率</th>
                                </tr>
                            </thead>
                            <tbody>
                                {''.join(purchase_rows)}
                            </tbody>
                        </table>
                    </div>
                    
                    <!-- 卖出规则 -->
                    <div style="flex: 1; min-width: 300px;">
                        <h4 style="color: #666; margin-bottom: 10px;">📈 卖出规则</h4>
                        <table style="width: 100%; border-collapse: collapse; font-size: 12px;">
                            <thead>
                                <tr style="background-color: #fff3e0;">
                                    <th style="padding: 8px; border: 1px solid #ddd; font-weight: bold;">持有期限条件</th>
                                    <th style="padding: 8px; border: 1px solid #ddd; font-weight: bold;">费率</th>
                                </tr>
                            </thead>
                            <tbody>
                                {''.join(redemption_rows)}
                            </tbody>
                        </table>
                    </div>
                    
                    <!-- 其他费用 -->
                    <div style="flex: 1; min-width: 300px;">
                        <h4 style="color: #666; margin-bottom: 10px;">📄 其他费用</h4>
                        <table style="width: 100%; border-collapse: collapse; font-size: 12px;">
                            <thead>
                                <tr style="background-color: #f3e5f5;">
                                    <th style="padding: 8px; border: 1px solid #ddd; font-weight: bold;">费用名称</th>
                                    <th style="padding: 8px; border: 1px solid #ddd; font-weight: bold;">年费率</th>
                                </tr>
                            </thead>
                            <tbody>
                                {''.join(other_fee_rows)}
                            </tbody>
                        </table>
                    </div>
                </div>
            </div>
            """)
        
        return ''.join(fund_rules_html)
    
    def _create_comparison_plot(self, funds_data: Dict[str, pd.DataFrame], 
                               fund_names: Dict[str, str]):
        """创建交易成本对比图表"""
        # 创建图表
        p = figure(
            title="基金交易成本对比分析",
            x_axis_label="持有月数",
            y_axis_label="总交易费率 (%)",
            width=1200,
            height=500,
            toolbar_location="above",
            tools="pan,wheel_zoom,box_zoom,reset,save"
        )
        
        # 设置标题样式
        p.title.text_font_size = "18pt"
        p.title.text_font = "Microsoft YaHei"
        p.title.align = "center"
        
        # 设置坐标轴样式
        p.xaxis.axis_label_text_font_size = "14pt"
        p.yaxis.axis_label_text_font_size = "14pt"
        p.xaxis.axis_label_text_font = "Microsoft YaHei"
        p.yaxis.axis_label_text_font = "Microsoft YaHei"
        
        # 添加网格线
        p.grid.grid_line_alpha = 0.3
        
        # 绘制各基金的成本曲线
        legend_items = []
        
        for i, (fund_code, timeline_df) in enumerate(funds_data.items()):
            fund_display_name = fund_names.get(fund_code, f"基金-{fund_code}【{fund_code}】")
            color = self.FT_COLORS[i % len(self.FT_COLORS)]
            
            # 确保数据类型正确并处理编码问题
            try:
                # 转换数据为字符串以避免编码问题
                fund_name_str = str(fund_display_name) if fund_display_name else f"基金-{fund_code}【{fund_code}】"
                fund_code_str = str(fund_code)
                
                # 确保数值数据为float类型
                x_data = timeline_df['持有月数'].astype(float).tolist()
                y_data = timeline_df['总交易费率'].astype(float).tolist()
                purchase_fee_data = timeline_df['买入费用'].astype(float).tolist()
                redemption_fee_data = timeline_df['卖出费用'].astype(float).tolist()
                management_fee_data = timeline_df['基金管理费'].astype(float).tolist()
                custody_fee_data = timeline_df['基金托管费'].astype(float).tolist()
                other_fee_data = timeline_df['其他费用'].astype(float).tolist()
                
                # 创建数据源
                source = ColumnDataSource(data=dict(
                    x=x_data,
                    y=y_data,
                    fund_name=[fund_name_str] * len(timeline_df),
                    fund_code=[fund_code_str] * len(timeline_df),
                    purchase_fee=purchase_fee_data,
                    redemption_fee=redemption_fee_data,
                    management_fee=management_fee_data,
                    custody_fee=custody_fee_data,
                    other_fee=other_fee_data
                ))
                
            except Exception as e:
                logger.warning(f"处理基金 {fund_code} 数据时出现问题: {e}")
                # 使用默认值继续处理
                fund_name_str = f"基金-{fund_code}【{fund_code}】"
                fund_code_str = str(fund_code)
                
                source = ColumnDataSource(data=dict(
                    x=timeline_df['持有月数'].tolist(),
                    y=timeline_df['总交易费率'].tolist(),
                    fund_name=[fund_name_str] * len(timeline_df),
                    fund_code=[fund_code_str] * len(timeline_df),
                    purchase_fee=timeline_df['买入费用'].tolist(),
                    redemption_fee=timeline_df['卖出费用'].tolist(),
                    management_fee=timeline_df['基金管理费'].tolist(),
                    custody_fee=timeline_df['基金托管费'].tolist(),
                    other_fee=timeline_df['其他费用'].tolist()
                ))
            
            # 绘制折线
            line = p.line('x', 'y', source=source, line_width=3, 
                         color=color, alpha=0.8)
            
            # 添加数据点
            circle = p.scatter('x', 'y', source=source, size=6, 
                              color=color, alpha=0.8)
            
            legend_items.append((fund_name_str, [line, circle]))
        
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
                ("托管费", "@custody_fee{0.00}%"),
                ("其他费用", "@other_fee{0.00}%")
            ]
        )
        p.add_tools(hover)
        
        # 设置图例
        legend = Legend(items=legend_items, location="top_right")
        legend.label_text_font = "Microsoft YaHei"
        legend.label_text_font_size = "12pt"
        p.add_layout(legend, 'right')
        p.legend.click_policy = "hide"
        
        return p
    
    def _create_cost_advantage_text(self, funds_data: Dict[str, pd.DataFrame], 
                                  fund_names: Dict[str, str]) -> str:
        """
        生成成本优势变化的文字描述
        
        Args:
            funds_data: 各基金的成本时间线数据
            fund_names: 基金代码到名称的映射
            
        Returns:
            HTML文字描述
        """
        # 收集所有月份的最优基金信息
        min_cost_data = {}
        
        # 获取所有可用的月份
        all_months = set()
        for timeline_df in funds_data.values():
            all_months.update(timeline_df['持有月数'].tolist())
        all_months = sorted(list(all_months))
        
        # 找出每个月的最优基金
        for month in all_months:
            min_cost = float('inf')
            best_fund = None
            best_fund_name = None
            
            for fund_code, timeline_df in funds_data.items():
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
                # 发生了变化
                if current_best is not None and start_month is not None:
                    # 结束上一个区间
                    end_month = month - 1
                    advantage_periods.append({
                        'start': start_month,
                        'end': end_month,
                        'fund_code': current_best,
                        'fund_name': min_cost_data.get(start_month, {}).get('fund_name', current_best)
                    })
                
                # 开始新区间
                current_best = best_fund
                start_month = month
        
        # 处理最后一个区间
        if current_best is not None and start_month is not None:
            max_month = max(min_cost_data.keys())
            advantage_periods.append({
                'start': start_month,
                'end': max_month,
                'fund_code': current_best,
                'fund_name': min_cost_data.get(start_month, {}).get('fund_name', current_best)
            })
        
        # 生成文字描述
        if not advantage_periods:
            return ""
        
        text_parts = []
        for i, period in enumerate(advantage_periods):
            if len(advantage_periods) == 1:
                # 只有一个基金一直最优
                text_parts.append(f"在所有持有期内，{period['fund_name']}成本最优")
            else:
                if i == 0:
                    # 第一个区间
                    if period['end'] == period['start']:
                        text_parts.append(f"持有期限={period['start']}个月时")
                    else:
                        text_parts.append(f"持有期限≤{period['end']}个月时")
                elif i == len(advantage_periods) - 1:
                    # 最后一个区间
                    prev_end = advantage_periods[i-1]['end']
                    text_parts.append(f"{prev_end}个月<持有期限时")
                else:
                    # 中间区间
                    prev_end = advantage_periods[i-1]['end']
                    text_parts.append(f"{prev_end}个月<持有期限≤{period['end']}个月时")
                
                text_parts.append(f"{period['fund_name']}成本最优")
                
                if i < len(advantage_periods) - 1:
                    text_parts.append("；")
        
        description = "".join(text_parts)
        
        return f"""
        <div style="margin: 20px 0; padding: 15px; background-color: #f8f9fa; border-left: 4px solid #007bff; border-radius: 5px;">
            <h4 style="color: #2F4F4F; margin-bottom: 10px; font-size: 16px;">📈 成本优势分析</h4>
            <p style="margin: 0; font-size: 14px; color: #333; line-height: 1.6;">{description}</p>
        </div>
        """
    
    def _create_optimal_analysis_table(self, funds_data: Dict[str, pd.DataFrame], 
                                     fund_names: Dict[str, str]) -> str:
        """创建最优选择分析表格"""
        time_points = [1, 3, 6, 12, 18, 24]
        table_rows = []
        
        for months in time_points:
            min_cost = float('inf')
            best_fund = None
            best_fund_name = None
            all_costs = []
            
            for fund_code, timeline in funds_data.items():
                fund_name = fund_names[fund_code]
                month_data = timeline[timeline['持有月数'] == months]
                if not month_data.empty:
                    cost = month_data.iloc[0]['总交易费率']
                    all_costs.append((fund_name, cost))
                    
                    if cost < min_cost:
                        min_cost = cost
                        best_fund = fund_code
                        best_fund_name = fund_name
            
            # 排序所有基金的费率
            all_costs.sort(key=lambda x: x[1])
            costs_text = " | ".join([f"{name}: {cost:.2f}%" for name, cost in all_costs[:3]])
            
            table_rows.append(f"""
            <tr>
                <td style="font-weight: bold; color: #2F4F4F;">{months}个月</td>
                <td style="font-weight: bold; color: #d63384;">{best_fund_name}</td>
                <td style="color: #d63384; font-weight: bold;">{min_cost:.2f}%</td>
                <td style="font-size: 12px; color: #666;">{costs_text}</td>
            </tr>
            """)
        
        return f"""
        <table style="width: 100%; border-collapse: collapse; margin: 20px 0; box-shadow: 0 2px 4px rgba(0,0,0,0.1); font-family: 'Microsoft YaHei', Arial, sans-serif;">
            <thead>
                <tr style="background-color: #f8f9fa;">
                    <th style="padding: 12px; text-align: left; border: 1px solid #ddd; font-weight: bold; color: #333;">持有期</th>
                    <th style="padding: 12px; text-align: left; border: 1px solid #ddd; font-weight: bold; color: #333;">最优基金</th>
                    <th style="padding: 12px; text-align: left; border: 1px solid #ddd; font-weight: bold; color: #333;">最低费率</th>
                    <th style="padding: 12px; text-align: left; border: 1px solid #ddd; font-weight: bold; color: #333;">前三名对比</th>
                </tr>
            </thead>
            <tbody>
                {''.join(table_rows)}
            </tbody>
        </table>
        """
        time_points = [1, 3, 6, 12, 18, 24]
        table_rows = []
        
        for months in time_points:
            min_cost = float('inf')
            best_fund = None
            best_fund_name = None
            all_costs = []
            
            for fund_code, timeline in funds_data.items():
                fund_name = fund_names[fund_code]
                month_data = timeline[timeline['持有月数'] == months]
                if not month_data.empty:
                    cost = month_data.iloc[0]['总交易费率']
                    all_costs.append((fund_name, cost))
                    
                    if cost < min_cost:
                        min_cost = cost
                        best_fund = fund_code
                        best_fund_name = fund_name
            
            # 排序所有基金的费率
            all_costs.sort(key=lambda x: x[1])
            costs_text = " | ".join([f"{name}: {cost:.2f}%" for name, cost in all_costs[:3]])
            
            table_rows.append(f"""
            <tr>
                <td style="font-weight: bold; color: #2F4F4F;">{months}个月</td>
                <td style="font-weight: bold; color: #d63384;">{best_fund_name}</td>
                <td style="color: #d63384; font-weight: bold;">{min_cost:.2f}%</td>
                <td style="font-size: 12px; color: #666;">{costs_text}</td>
            </tr>
            """)
        
        return f"""
        <table style="width: 100%; border-collapse: collapse; margin: 20px 0; box-shadow: 0 2px 4px rgba(0,0,0,0.1); font-family: 'Microsoft YaHei', Arial, sans-serif;">
            <thead>
                <tr style="background-color: #f8f9fa;">
                    <th style="padding: 12px; text-align: left; border: 1px solid #ddd; font-weight: bold; color: #333;">持有期</th>
                    <th style="padding: 12px; text-align: left; border: 1px solid #ddd; font-weight: bold; color: #333;">最优基金</th>
                    <th style="padding: 12px; text-align: left; border: 1px solid #ddd; font-weight: bold; color: #333;">最低费率</th>
                    <th style="padding: 12px; text-align: left; border: 1px solid #ddd; font-weight: bold; color: #333;">前三名对比</th>
                </tr>
            </thead>
            <tbody>
                {''.join(table_rows)}
            </tbody>
        </table>
        """
    
    def _create_single_breakdown_plot(self, fund_code: str, timeline_df: pd.DataFrame,
                                     fund_name: str):
        """创建单个基金的成本分解图表"""
        # 准备数据 - 只显示关键时间点
        key_months = [1, 3, 6, 12, 18, 24]
        filtered_data = timeline_df[timeline_df['持有月数'].isin(key_months)].copy()
        
        if filtered_data.empty:
            filtered_data = timeline_df.head(6)  # 如果没有关键月份数据，取前6个
        
        months = filtered_data['持有月数'].tolist()
        
        # 创建图表
        p = figure(
            x_range=[str(m) for m in months],
            title=f"{fund_name} 成本分解",
            x_axis_label="持有月数",
            y_axis_label="费率 (%)",
            width=580,
            height=400,
            toolbar_location="above",
            tools="pan,wheel_zoom,box_zoom,reset,save"
        )
        
        # 设置样式
        p.title.text_font_size = "14pt"
        p.title.text_font = "Microsoft YaHei"
        p.xaxis.axis_label_text_font = "Microsoft YaHei"
        p.yaxis.axis_label_text_font = "Microsoft YaHei"
        
        # 准备堆叠数据
        categories = ['买入费用', '卖出费用', '基金管理费', '基金托管费', '其他费用']
        colors = self.FT_COLORS[:len(categories)]
        
        data = {'months': [str(m) for m in months]}
        for category in categories:
            data[category] = filtered_data[category].tolist()
        
        source = ColumnDataSource(data=data)
        
        # 创建堆叠条形图
        renderers = []
        bottom_data = [0] * len(months)  # 初始底部为0
        
        for i, (category, color) in enumerate(zip(categories, colors)):
            if i == 0:
                # 第一个直接从0开始
                r = p.vbar(x='months', top=category, width=0.6, 
                          source=source, color=color, legend_label=category,
                          alpha=0.8)
            else:
                # 计算累积底部值
                for j in range(len(months)):
                    bottom_data[j] = sum(filtered_data.iloc[j][cat] for cat in categories[:i])
                
                # 添加底部数据到source
                bottom_col_name = f'bottom_{i}'
                source.data[bottom_col_name] = bottom_data.copy()
                
                # 计算顶部值
                top_data = [bottom_data[j] + filtered_data.iloc[j][category] for j in range(len(months))]
                top_col_name = f'top_{i}'
                source.data[top_col_name] = top_data
                
                r = p.vbar(x='months', top=top_col_name, bottom=bottom_col_name,
                          width=0.6, source=source, color=color, 
                          legend_label=category, alpha=0.8)
            
            renderers.append(r)
        
        # 设置图例
        p.legend.location = "top_left"
        p.legend.label_text_font = "Microsoft YaHei"
        p.legend.label_text_font_size = "10pt"
        p.legend.click_policy = "hide"
        
        # 添加网格线
        p.grid.grid_line_alpha = 0.3
        
        return p
    
    def _create_other_fees_detail_table(self, funds_info: Dict) -> str:
        """为成本分解详情创建其他费用的详细表格"""
        from trading_cost_calculator import TradingCostCalculator
        calculator = TradingCostCalculator()
        
        other_fees_tables = []
        
        for fund_code, info in funds_info.items():
            basic_info = info['basic_info']
            trading_rules = info['trading_rules']
            fund_name = basic_info.get('基金名称', f'基金-{fund_code}')
            
            # 获取其他费用的详细信息
            detailed_other_fees = calculator.get_detailed_other_fees(trading_rules)
            
            if detailed_other_fees:
                # 创建表格行
                fee_rows = []
                for fee in detailed_other_fees:
                    fee_rows.append(f"""
                    <tr>
                        <td style="padding: 8px; border: 1px solid #ddd; text-align: center;">{fee['费用名称']}</td>
                        <td style="padding: 8px; border: 1px solid #ddd; text-align: center; color: #d63384; font-weight: bold;">{fee['费率']}</td>
                    </tr>
                    """)
                
                other_fees_tables.append(f"""
                <div style="margin: 20px 0; padding: 15px; border: 1px solid #e0e0e0; border-radius: 5px; background-color: #f9f9f9;">
                    <h4 style="color: #2F4F4F; margin-bottom: 15px; font-size: 14px;">{fund_name}【{fund_code}】 - 其他费用详情</h4>
                    <table style="width: 100%; border-collapse: collapse; font-size: 12px;">
                        <thead>
                            <tr style="background-color: #f0f8ff;">
                                <th style="padding: 8px; border: 1px solid #ddd; font-weight: bold; text-align: center;">费用名称</th>
                                <th style="padding: 8px; border: 1px solid #ddd; font-weight: bold; text-align: center;">年费率</th>
                            </tr>
                        </thead>
                        <tbody>
                            {''.join(fee_rows)}
                        </tbody>
                    </table>
                    <p style="margin-top: 10px; font-size: 11px; color: #666; font-style: italic;">
                        备注：以上费用为年化费率，实际扣取按持有期限按比例计算。“其他费用”栏目中已排除基金管理费和托管费。
                    </p>
                </div>
                """)
            else:
                other_fees_tables.append(f"""
                <div style="margin: 20px 0; padding: 15px; border: 1px solid #e0e0e0; border-radius: 5px; background-color: #f9f9f9;">
                    <h4 style="color: #2F4F4F; margin-bottom: 15px; font-size: 14px;">{fund_name}【{fund_code}】 - 其他费用详情</h4>
                    <p style="text-align: center; color: #999; font-style: italic;">该基金无其他額外费用（除管理费和托管费外）</p>
                </div>
                """)
        
        if other_fees_tables:
            return f"""
            <div style="margin: 30px 0;">
                <h3 style="color: #2F4F4F; font-family: 'Microsoft YaHei', Arial, sans-serif; border-bottom: 1px solid #ddd; padding-bottom: 10px; margin-bottom: 20px;">📊 其他费用详情备注</h3>
                {''.join(other_fees_tables)}
            </div>
            """
        else:
            return ""


if __name__ == "__main__":
    # 测试代码
    visualizer = FTStyleVisualizer()
    
    # 创建测试数据
    test_timeline = pd.DataFrame({
        '持有月数': range(1, 25),
        '买入费用': [1.5] * 24,
        '卖出费用': [1.5 if i < 7 else 0.5 for i in range(1, 25)],
        '基金管理费': [1.2 * i / 12 for i in range(1, 25)],
        '基金托管费': [0.2 * i / 12 for i in range(1, 25)],
        '其他费用': [0.0] * 24
    })
    
    test_timeline['总交易费率'] = (
        test_timeline['买入费用'] + test_timeline['卖出费用'] + 
        test_timeline['基金管理费'] + test_timeline['基金托管费'] + 
        test_timeline['其他费用']
    )
    
    funds_data = {'000001': test_timeline}
    fund_names = {'000001': '华夏成长混合'}
    
    # 测试图表生成
    chart_path = visualizer.create_cost_comparison_chart(funds_data, fund_names)
    print(f"测试图表已生成: {chart_path}")