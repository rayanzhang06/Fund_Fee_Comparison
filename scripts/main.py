#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
基金购买判断系统主程序
提供用户交互界面，整合所有功能模块
"""

import os
import sys
import pandas as pd
from typing import List, Dict
import logging
import webbrowser
import platform

# 添加项目根目录到Python路径
script_dir = os.path.dirname(os.path.abspath(__file__))
project_root = os.path.dirname(script_dir)
sys.path.insert(0, project_root)

# 导入自定义模块
from src.core.fund_data_fetcher import FundDataFetcher
from src.core.trading_cost_calculator import TradingCostCalculator
from src.core.ft_style_visualizer import FTStyleVisualizer

# 配置日志
log_dir = os.path.join(project_root, 'outputs', 'logs')
os.makedirs(log_dir, exist_ok=True)
log_file = os.path.join(log_dir, 'fund_analysis.log')

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler(log_file, encoding='utf-8'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)


class FundAnalysisSystem:
    """基金分析系统主类"""
    
    def __init__(self):
        self.data_fetcher = FundDataFetcher()
        self.cost_calculator = TradingCostCalculator()
        self.visualizer = FTStyleVisualizer()
    
    def open_html_report(self, report_path: str) -> None:
        """自动打开HTML报告"""
        try:
            # 转换为绝对路径
            abs_path = os.path.abspath(report_path)
            
            if not os.path.exists(abs_path):
                print(f"❌ 报告文件不存在: {abs_path}")
                return
            
            print(f"🌐 正在打开分析报告...")
            print(f"📄 文件路径: {abs_path}")
            
            # 使用系统默认浏览器打开文件
            if platform.system() == 'Darwin':  # macOS
                os.system(f'open "{abs_path}"')
            elif platform.system() == 'Windows':  # Windows
                os.system(f'start "" "{abs_path}"')
            else:  # Linux
                os.system(f'xdg-open "{abs_path}"')
                
            print("✅ 报告已在默认浏览器中打开")
            
        except Exception as e:
            print(f"❌ 无法自动打开报告: {e}")
            print(f"💡 请手动打开文件: {os.path.abspath(report_path)}")
        
    def get_user_input(self) -> tuple:
        """获取用户输入参数"""
        print("\n" + "="*60)
        print("          基金交易成本对比分析系统")
        print("="*60)
        
        # 获取基金代码列表
        while True:
            try:
                fund_codes_input = input("\n请输入基金代码列表（用逗号分隔，如：010624,010625,000001）: ").strip()
                if not fund_codes_input:
                    print("❌ 基金代码不能为空，请重新输入")
                    continue
                
                # 清理输入 - 移除可能的隐藏字符
                cleaned_input = ''.join(c for c in fund_codes_input if c.isprintable())
                if cleaned_input != fund_codes_input:
                    fund_codes_input = cleaned_input
                
                # 替换中文逗号为英文逗号
                fund_codes_input = fund_codes_input.replace('，', ',')
                
                # 分割基金代码并清理
                fund_codes = []
                for code in fund_codes_input.split(','):
                    code = code.strip()
                    # 移除非数字字符，保留纯数字
                    clean_code = ''.join(c for c in code if c.isdigit())
                    if clean_code:
                        fund_codes.append(clean_code)
                
                # 验证基金代码格式（必须是6位数字）
                valid_codes = []
                for code in fund_codes:
                    if len(code) == 6 and code.isdigit():
                        valid_codes.append(code)
                    else:
                        print(f"⚠️  警告: '{code}' 不是标准的6位数字基金代码，已跳过")
                
                if not valid_codes:
                    print("❌ 请至少输入一个有效的6位数字基金代码")
                    print("ℹ️  示例: 000001,110022,161725")
                    continue
                
                print(f"✅ 已输入 {len(valid_codes)} 个有效基金代码: {valid_codes}")
                fund_codes = valid_codes
                break
                
            except Exception as e:
                print(f"❌ 输入错误: {e}")
                
        # 获取购入金额
        while True:
            try:
                purchase_amount = float(input("\n请输入购入金额（万元，如：1）: ").strip())
                if purchase_amount <= 0:
                    print("❌ 购入金额必须大于0")
                    continue
                if purchase_amount >= 1000:
                    print("⚠️  注意：系统不考虑购入金额大于等于1000万的情况")
                    confirm = input("是否继续？(y/n): ").strip().lower()
                    if confirm != 'y':
                        continue
                print(f"✅ 购入金额: {purchase_amount} 万元")
                break
            except ValueError:
                print("❌ 请输入有效的数字")
                
        # 获取买入费用折扣
        while True:
            try:
                discount_input = input("\n请输入买入费用折扣（如：1折输入0.1，无折扣输入1）: ").strip()
                discount_rate = float(discount_input)
                if discount_rate <= 0 or discount_rate > 1:
                    print("❌ 折扣率必须在0-1之间")
                    continue
                print(f"✅ 买入费用折扣: {discount_rate * 100:.0f}%")
                break
            except ValueError:
                print("❌ 请输入有效的数字")
        
        return fund_codes, purchase_amount, discount_rate
    
    def validate_and_fetch_data(self, fund_codes: List[str]) -> Dict:
        """验证基金代码并获取数据"""
        print("\n" + "-"*50)
        print("📊 开始获取基金数据...")
        
        # 验证基金代码
        valid_codes = self.data_fetcher.validate_fund_codes(fund_codes)
        if not valid_codes:
            print("❌ 所有基金代码都无效，请检查后重试")
            return {}
            
        invalid_codes = set(fund_codes) - set(valid_codes)
        if invalid_codes:
            print(f"⚠️  以下基金代码无效: {list(invalid_codes)}")
            
        # 获取基金数据
        funds_data = self.data_fetcher.get_multiple_funds_info(valid_codes)
        
        if not funds_data:
            print("❌ 未能获取到任何基金数据")
            return {}
            
        print(f"✅ 成功获取 {len(funds_data)} 个基金的数据")
        return funds_data
    
    def display_funds_summary(self, funds_data: Dict) -> None:
        """显示基金概况表格"""
        print("\n" + "-"*50)
        print("📋 基金概况汇总:")
        print("-"*50)
        
        # 准备表格数据
        summary_data = []
        for fund_code, info in funds_data.items():
            basic_info = info['basic_info']
            summary_data.append({
                '基金代码': fund_code,
                '基金名称': basic_info.get('基金名称', 'N/A'),
                '基金类型': basic_info.get('基金类型', 'N/A'),
                '成立时间': basic_info.get('成立时间', 'N/A'),
                '最新规模': basic_info.get('最新规模', 'N/A')
            })
        
        # 创建并显示表格
        df_summary = pd.DataFrame(summary_data)
        print(df_summary.to_string(index=False))
        
        # 保存汇总表格
        self.visualizer.create_summary_table_chart(funds_data)
        print("\n💾 基金概况汇总表已保存为 funds_summary.html")
    
    def calculate_and_analyze_costs(self, funds_data: Dict, purchase_amount: float, 
                                  discount_rate: float) -> Dict[str, pd.DataFrame]:
        """计算并分析交易成本"""
        print("\n" + "-"*50)
        print("💰 开始计算交易成本...")
        
        funds_timelines = {}
        fund_names = {}
        
        for fund_code, info in funds_data.items():
            basic_info = info['basic_info']
            trading_rules = info['trading_rules']
            
            # 获取基金名称并采用新格式：基金名称【基金代码】
            original_fund_name = basic_info.get('基金名称', f'基金-{fund_code}')
            fund_name = f"{original_fund_name}【{fund_code}】"
            fund_names[fund_code] = fund_name
            
            # 计算成本时间线
            timeline = self.cost_calculator.calculate_cost_timeline(
                trading_rules, purchase_amount, discount_rate, max_months=24
            )
            
            funds_timelines[fund_code] = timeline
            
            # 显示关键成本点
            cost_1m = timeline[timeline['持有月数'] == 1].iloc[0]['总交易费率']
            cost_6m = timeline[timeline['持有月数'] == 6].iloc[0]['总交易费率']
            cost_12m = timeline[timeline['持有月数'] == 12].iloc[0]['总交易费率']
            cost_24m = timeline[timeline['持有月数'] == 24].iloc[0]['总交易费率']
            
            print(f"\n{fund_name}:")
            print(f"  1个月:  {cost_1m:.2f}%")
            print(f"  6个月:  {cost_6m:.2f}%")
            print(f"  12个月: {cost_12m:.2f}%")
            print(f"  24个月: {cost_24m:.2f}%")
        
        return funds_timelines, fund_names
    
    def create_visualizations(self, funds_timelines: Dict[str, pd.DataFrame], 
                            fund_names: Dict[str, str],
                            funds_info: Dict,
                            purchase_amount: float,
                            discount_rate: float) -> str:
        """创建可视化图表"""
        print("\n" + "-"*50)
        print("📈 生成可视化图表...")
        
        # 创建综合分析报告
        report_path = self.visualizer.create_comprehensive_report(
            funds_timelines, fund_names, funds_info, 
            purchase_amount, discount_rate
        )
        print(f"✅ 综合分析报告已生成: {report_path}")
        
        return report_path
    
    def find_optimal_choices(self, funds_timelines: Dict[str, pd.DataFrame], 
                           fund_names: Dict[str, str]) -> None:
        """找出各时期的最优选择"""
        print("\n" + "-"*50)
        print("🏆 最优选择分析:")
        print("-"*50)
        
        # 分析关键时间点
        time_points = [1, 3, 6, 12, 18, 24]
        
        for months in time_points:
            min_cost = float('inf')
            best_fund = None
            best_fund_name = None
            
            costs_at_month = {}
            
            for fund_code, timeline in funds_timelines.items():
                fund_name = fund_names[fund_code]
                month_data = timeline[timeline['持有月数'] == months]
                if not month_data.empty:
                    cost = month_data.iloc[0]['总交易费率']
                    costs_at_month[fund_name] = cost
                    
                    if cost < min_cost:
                        min_cost = cost
                        best_fund = fund_code
                        best_fund_name = fund_name
            
            print(f"\n📅 持有 {months} 个月:")
            print(f"   🥇 最优选择: {best_fund_name} - {min_cost:.2f}%")
            
            # 显示所有基金在该时间点的费率
            sorted_costs = sorted(costs_at_month.items(), key=lambda x: x[1])
            for i, (name, cost) in enumerate(sorted_costs[:3]):  # 显示前3名
                if i == 0:
                    print(f"   🥇 {name}: {cost:.2f}%")
                elif i == 1:
                    print(f"   🥈 {name}: {cost:.2f}%")
                elif i == 2:
                    print(f"   🥉 {name}: {cost:.2f}%")
    
    def run(self) -> None:
        """运行主程序"""
        try:
            # 获取用户输入
            fund_codes, purchase_amount, discount_rate = self.get_user_input()
            
            # 验证并获取基金数据
            funds_data = self.validate_and_fetch_data(fund_codes)
            if not funds_data:
                print("❌ 程序退出：无法获取基金数据")
                return
            
            # 显示基金概况
            self.display_funds_summary(funds_data)
            
            # 计算交易成本
            funds_timelines, fund_names = self.calculate_and_analyze_costs(
                funds_data, purchase_amount, discount_rate
            )
            
            # 创建可视化图表
            report_path = self.create_visualizations(
                funds_timelines, fund_names, funds_data, purchase_amount, discount_rate
            )
            
            # 分析最优选择
            self.find_optimal_choices(funds_timelines, fund_names)
            
            print("\n" + "="*60)
            print("✅ 分析完成！请查看生成的综合分析报告")
            print("📁 生成的文件:")
            print(f"   - {report_path} (综合分析报告)")
            print("📂 所有结果文件已保存在 outputs/reports/ 文件夹中")
            print("="*60)
            
            # 自动打开HTML报告
            self.open_html_report(report_path)
            
        except KeyboardInterrupt:
            print("\n\n👋 用户中断，程序退出")
        except Exception as e:
            logger.error(f"程序运行出错: {e}")
            print(f"\n❌ 程序运行出错: {e}")
            print("请检查日志文件 fund_analysis.log 获取详细信息")


def main():
    """主函数"""
    system = FundAnalysisSystem()
    system.run()


if __name__ == "__main__":
    main()