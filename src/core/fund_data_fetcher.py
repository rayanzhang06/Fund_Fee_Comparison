#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
基金数据获取模块
使用akshare接口获取基金基本信息和交易规则
"""

import akshare as ak
import pandas as pd
from typing import List, Dict, Optional
import logging

# 配置日志
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class FundDataFetcher:
    """基金数据获取器"""
    
    def __init__(self):
        self.cache = {}  # 简单缓存机制
    
    def get_fund_basic_info(self, symbol: str) -> Optional[Dict]:
        """
        获取基金基本信息
        
        Args:
            symbol: 基金代码
            
        Returns:
            基金基本信息字典，如果失败返回None
        """
        cache_key = f"basic_{symbol}"
        if cache_key in self.cache:
            return self.cache[cache_key]
            
        try:
            logger.info(f"获取基金 {symbol} 的基本信息...")
            df = ak.fund_individual_basic_info_xq(symbol=symbol)
            
            # 将DataFrame转换为字典并处理编码问题
            info_dict = {}
            for _, row in df.iterrows():
                try:
                    # 确保字符串正确编码
                    item_key = str(row['item']).strip() if pd.notna(row['item']) else ''
                    item_value = str(row['value']).strip() if pd.notna(row['value']) else ''
                    
                    if item_key and item_value:
                        info_dict[item_key] = item_value
                except Exception as e:
                    logger.warning(f"处理基金 {symbol} 信息项时出错: {e}")
                    continue
            
            self.cache[cache_key] = info_dict
            return info_dict
            
        except Exception as e:
            logger.error(f"获取基金 {symbol} 基本信息失败: {e}")
            return None
    
    def get_fund_trading_rules(self, symbol: str) -> Optional[pd.DataFrame]:
        """
        获取基金交易规则
        
        Args:
            symbol: 基金代码
            
        Returns:
            交易规则DataFrame，如果失败返回None
        """
        cache_key = f"trading_{symbol}"
        if cache_key in self.cache:
            return self.cache[cache_key]
            
        try:
            logger.info(f"获取基金 {symbol} 的交易规则...")
            df = ak.fund_individual_detail_info_xq(symbol=symbol)
            
            self.cache[cache_key] = df
            return df
            
        except Exception as e:
            logger.error(f"获取基金 {symbol} 交易规则失败: {e}")
            return None
    
    def get_multiple_funds_info(self, symbols: List[str]) -> Dict[str, Dict]:
        """
        获取多个基金的完整信息
        
        Args:
            symbols: 基金代码列表
            
        Returns:
            包含所有基金信息的字典
        """
        results = {}
        
        for symbol in symbols:
            fund_info = {
                'basic_info': self.get_fund_basic_info(symbol),
                'trading_rules': self.get_fund_trading_rules(symbol)
            }
            
            if fund_info['basic_info'] is not None and fund_info['trading_rules'] is not None:
                results[symbol] = fund_info
            else:
                logger.warning(f"基金 {symbol} 数据获取不完整，跳过")
        
        return results
    
    def validate_fund_codes(self, symbols: List[str]) -> List[str]:
        """
        验证基金代码有效性
        
        Args:
            symbols: 基金代码列表
            
        Returns:
            有效的基金代码列表
        """
        valid_symbols = []
        
        for symbol in symbols:
            basic_info = self.get_fund_basic_info(symbol)
            if basic_info is not None:
                valid_symbols.append(symbol)
            else:
                logger.warning(f"基金代码 {symbol} 无效或无法获取数据")
        
        return valid_symbols


if __name__ == "__main__":
    # 测试代码
    fetcher = FundDataFetcher()
    
    # 测试单个基金
    test_symbol = "000001"
    basic_info = fetcher.get_fund_basic_info(test_symbol)
    trading_rules = fetcher.get_fund_trading_rules(test_symbol)
    
    if basic_info:
        print(f"基金名称: {basic_info.get('基金名称', 'N/A')}")
        print(f"基金类型: {basic_info.get('基金类型', 'N/A')}")
    
    if trading_rules is not None:
        print("\n交易规则:")
        print(trading_rules.head())