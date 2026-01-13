#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
交易成本计算模块
根据基金交易规则计算不同持有期的交易成本
"""

import pandas as pd
import numpy as np
from typing import Dict, List, Tuple
import logging

logger = logging.getLogger(__name__)


class TradingCostCalculator:
    """交易成本计算器"""
    
    def __init__(self):
        pass
    
    def parse_purchase_fee(self, trading_rules: pd.DataFrame, purchase_amount: float) -> float:
        """
        解析买入费率
        
        Args:
            trading_rules: 交易规则DataFrame
            purchase_amount: 购入金额（万元）
            
        Returns:
            买入费率（百分比）
        """
        purchase_rules = trading_rules[trading_rules['费用类型'] == '买入规则'].copy()
        
        if purchase_rules.empty:
            logger.warning("未找到买入规则")
            return 0.0
        
        # 解析条件字符串并找到适用的费率
        for _, rule in purchase_rules.iterrows():
            condition = rule['条件或名称']
            fee = float(rule['费用'])
            
            try:
                # 解析类似 "0.0万<买入金额<100.0万" 的条件
                if '<买入金额<' in condition:
                    parts = condition.split('<买入金额<')
                    min_amount = float(parts[0].replace('万', ''))
                    max_amount = float(parts[1].replace('万', ''))
                    
                    if min_amount < purchase_amount <= max_amount:
                        return fee
                
                # 解析类似 "100.0万<=买入金额<500.0万" 的条件  
                elif '<=买入金额<' in condition:
                    parts = condition.split('<=买入金额<')
                    min_amount = float(parts[0].replace('万', ''))
                    max_amount = float(parts[1].replace('万', ''))
                    
                    if min_amount <= purchase_amount < max_amount:
                        return fee
                
                # 解析类似 "1000.0万<=买入金额" 的条件
                elif '<=买入金额' in condition:
                    min_amount = float(condition.split('<=买入金额')[0].replace('万', ''))
                    if purchase_amount >= min_amount:
                        return fee
                        
            except Exception as e:
                logger.warning(f"解析买入条件失败: {condition}, 错误: {e}")
                continue
        
        # 如果没有找到匹配的规则，返回最高费率
        if not purchase_rules.empty:
            return float(purchase_rules.iloc[0]['费用'])
        
        return 0.0
    
    def parse_redemption_fee(self, trading_rules: pd.DataFrame, holding_days: int) -> float:
        """
        解析卖出费率
        
        Args:
            trading_rules: 交易规则DataFrame
            holding_days: 持有天数
            
        Returns:
            卖出费率（百分比）
        """
        redemption_rules = trading_rules[trading_rules['费用类型'] == '卖出规则'].copy()
        
        if redemption_rules.empty:
            logger.warning("未找到卖出规则")
            return 0.0
        
        # 解析条件字符串并找到适用的费率
        for _, rule in redemption_rules.iterrows():
            condition = rule['条件或名称']
            fee = float(rule['费用'])
            
            try:
                # 解析类似 "0.0天<持有期限<7.0天" 的条件
                if '<持有期限<' in condition:
                    parts = condition.split('<持有期限<')
                    min_days = float(parts[0].replace('天', ''))
                    max_days = float(parts[1].replace('天', ''))
                    
                    if min_days < holding_days < max_days:
                        return fee
                
                # 解析包含年份的条件，如 "365.0天<=持有期限<2.0年" （优先处理）
                elif '<=持有期限<' in condition and '年' in condition:
                    parts = condition.split('<=持有期限<')
                    min_days = float(parts[0].replace('天', ''))
                    max_years = float(parts[1].replace('年', ''))
                    max_days = max_years * 365  # 转换为天数
                    
                    if min_days <= holding_days < max_days:
                        return fee
                
                # 解析类似 "7.0天<=持有期限<30.0天" 的条件  
                elif '<=持有期限<' in condition:
                    parts = condition.split('<=持有期限<')
                    min_days = float(parts[0].replace('天', ''))
                    max_days = float(parts[1].replace('天', ''))
                    
                    if min_days <= holding_days < max_days:
                        return fee
                
                # 解析类似 "2.0年<=持有期限" 的条件
                elif '<=持有期限' in condition and '年' in condition:
                    min_years = float(condition.split('<=持有期限')[0].replace('年', ''))
                    min_days = min_years * 365  # 转换为天数
                    if holding_days >= min_days:
                        return fee
                
                # 解析类似 "7.0天<=持有期限" 的条件（没有上限）
                elif '<=持有期限' in condition and '年' not in condition:
                    min_days = float(condition.split('<=持有期限')[0].replace('天', ''))
                    # 这种情况需要检查是否有更精确的匹配，暂时跳过
                    continue
                        
            except Exception as e:
                logger.warning(f"解析卖出条件失败: {condition}, 错误: {e}")
                continue
        
        # 如果没有找到匹配的规则，返回最低费率
        if not redemption_rules.empty:
            return float(redemption_rules.iloc[-1]['费用'])
        
        return 0.0
    
    def get_management_fee(self, trading_rules: pd.DataFrame) -> float:
        """获取基金管理费率"""
        other_fees = trading_rules[trading_rules['费用类型'] == '其他费用']
        management_fee_row = other_fees[other_fees['条件或名称'] == '基金管理费']
        
        if not management_fee_row.empty:
            return float(management_fee_row.iloc[0]['费用'])
        return 0.0
    
    def get_custody_fee(self, trading_rules: pd.DataFrame) -> float:
        """获取基金托管费率"""
        other_fees = trading_rules[trading_rules['费用类型'] == '其他费用']
        custody_fee_row = other_fees[other_fees['条件或名称'] == '基金托管费']
        
        if not custody_fee_row.empty:
            return float(custody_fee_row.iloc[0]['费用'])
        return 0.0
    
    def get_other_fees(self, trading_rules: pd.DataFrame) -> float:
        """获取其他费用（除管理费和托管费外的年费率）"""
        other_fees = trading_rules[trading_rules['费用类型'] == '其他费用']
        
        # 排除管理费和托管费
        excluded_names = ['基金管理费', '基金托管费']
        other_fee_rows = other_fees[~other_fees['条件或名称'].isin(excluded_names)]
        
        if not other_fee_rows.empty:
            # 如果有其他费用，加总
            total_other_fees = sum(float(row['费用']) for _, row in other_fee_rows.iterrows())
            return total_other_fees
        
        return 0.0
    
    def get_detailed_other_fees(self, trading_rules: pd.DataFrame) -> List[Dict[str, str]]:
        """获取其他费用的详细信息"""
        other_fees = trading_rules[trading_rules['费用类型'] == '其他费用']
        
        # 排除管理费和托管费
        excluded_names = ['基金管理费', '基金托管费']
        other_fee_rows = other_fees[~other_fees['条件或名称'].isin(excluded_names)]
        
        detailed_fees = []
        for _, row in other_fee_rows.iterrows():
            detailed_fees.append({
                '费用名称': row['条件或名称'],
                '费率': f"{float(row['费用']):.3f}%"
            })
        
        return detailed_fees
    
    def get_all_trading_rules_summary(self, trading_rules: pd.DataFrame) -> Dict[str, List[Dict]]:
        """获取所有交易规则的汇总信息"""
        summary = {
            '买入规则': [],
            '卖出规则': [],
            '其他费用': []
        }
        
        # 处理买入规则
        purchase_rules = trading_rules[trading_rules['费用类型'] == '买入规则']
        for _, rule in purchase_rules.iterrows():
            summary['买入规则'].append({
                '条件': rule['条件或名称'],
                '费率': f"{float(rule['费用']):.3f}%"
            })
        
        # 处理卖出规则
        redemption_rules = trading_rules[trading_rules['费用类型'] == '卖出规则']
        for _, rule in redemption_rules.iterrows():
            summary['卖出规则'].append({
                '条件': rule['条件或名称'],
                '费率': f"{float(rule['费用']):.3f}%"
            })
        
        # 处理其他费用
        other_fees = trading_rules[trading_rules['费用类型'] == '其他费用']
        for _, rule in other_fees.iterrows():
            summary['其他费用'].append({
                '费用名称': rule['条件或名称'],
                '年费率': f"{float(rule['费用']):.3f}%"
            })
        
        return summary
    
    def calculate_total_cost(self, trading_rules: pd.DataFrame, 
                           purchase_amount: float, holding_months: int, 
                           discount_rate: float = 1.0) -> Dict[str, float]:
        """
        计算总交易成本
        
        Args:
            trading_rules: 交易规则DataFrame
            purchase_amount: 购入金额（万元）
            holding_months: 持有月数
            discount_rate: 买入费用折扣率（如1折=0.1）
            
        Returns:
            各项费用详情字典
        """
        holding_days = holding_months * 30  # 近似转换
        
        # 买入费用
        purchase_fee_rate = self.parse_purchase_fee(trading_rules, purchase_amount)
        purchase_cost = purchase_fee_rate * discount_rate
        
        # 卖出费用
        redemption_cost = self.parse_redemption_fee(trading_rules, holding_days)
        
        # 年化费用
        management_fee_rate = self.get_management_fee(trading_rules)
        custody_fee_rate = self.get_custody_fee(trading_rules)
        other_fee_rate = self.get_other_fees(trading_rules)
        
        # 按持有月数计算年化费用
        management_cost = management_fee_rate * holding_months / 12
        custody_cost = custody_fee_rate * holding_months / 12
        other_cost = other_fee_rate * holding_months / 12
        
        # 总成本
        total_cost = purchase_cost + redemption_cost + management_cost + custody_cost + other_cost
        
        return {
            '买入费用': purchase_cost,
            '卖出费用': redemption_cost,
            '基金管理费': management_cost,
            '基金托管费': custody_cost,
            '其他费用': other_cost,
            '总交易费率': total_cost
        }
    
    def calculate_cost_timeline(self, trading_rules: pd.DataFrame,
                              purchase_amount: float, discount_rate: float = 1.0,
                              max_months: int = 24) -> pd.DataFrame:
        """
        计算不同持有期的成本时间线
        
        Args:
            trading_rules: 交易规则DataFrame
            purchase_amount: 购入金额（万元）
            discount_rate: 买入费用折扣率
            max_months: 最大持有月数
            
        Returns:
            包含各月份成本的DataFrame
        """
        months_range = list(range(1, max_months + 1))
        timeline_data = []
        
        for month in months_range:
            costs = self.calculate_total_cost(
                trading_rules, purchase_amount, month, discount_rate
            )
            costs['持有月数'] = month
            timeline_data.append(costs)
        
        return pd.DataFrame(timeline_data)


if __name__ == "__main__":
    # 测试代码
    calculator = TradingCostCalculator()
    
    # 创建测试数据
    test_data = pd.DataFrame([
        {'费用类型': '买入规则', '条件或名称': '0.0万<买入金额<100.0万', '费用': 1.5},
        {'费用类型': '买入规则', '条件或名称': '100.0万<=买入金额<500.0万', '费用': 1.2},
        {'费用类型': '卖出规则', '条件或名称': '0.0天<持有期限<7.0天', '费用': 1.5},
        {'费用类型': '卖出规则', '条件或名称': '7.0天<=持有期限', '费用': 0.5},
        {'费用类型': '其他费用', '条件或名称': '基金管理费', '费用': 1.2},
        {'费用类型': '其他费用', '条件或名称': '基金托管费', '费用': 0.2}
    ])
    
    # 测试计算
    result = calculator.calculate_total_cost(test_data, 10, 12, 0.1)
    print("测试结果:", result)