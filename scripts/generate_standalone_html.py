#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
生成包含所有公募基金费率信息的独立HTML文件
"""

import json
import os
import sys
from datetime import datetime

# 添加项目根目录到Python路径
script_dir = os.path.dirname(os.path.abspath(__file__))
project_root = os.path.dirname(script_dir)
sys.path.insert(0, project_root)

from src.core.fund_data_fetcher import FundDataFetcher


def generate_fund_fund_html():
    """生成包含所有基金费率信息的独立HTML文件"""

    print("="*60)
    print("  生成独立基金费率查询HTML文件")
    print("="*60)

    data_fetcher = FundDataFetcher()

    # 获取所有基金列表
    print("\n📊 正在获取公募基金列表...")
    try:
        import akshare as ak
        # 尝试获取开放式基金列表
        fund_list = ak.fund_open_fund_info_em()
        print(f"✅ 获取到 {len(fund_list)} 只基金")
    except Exception as e:
        print(f"❌ 获取基金列表失败: {e}")
        try:
            # 备用方案：使用基金名称接口
            import akshare as ak
            fund_list = ak.fund_name_em(fund="全部")
            # 重命名列以匹配
            if '基金代码' in fund_list.columns:
                fund_list = fund_list.rename(columns={'基金代码': '基金代码'})
            print(f"✅ 备用方案获取到 {len(fund_list)} 只基金")
        except Exception as e2:
            print(f"❌ 备用方案也失败: {e2}")
            # 使用备用的基金代码列表
            fund_list = []
            # 生成一些常见的基金代码作为示例
            for i in range(1, 100):
                code = f"{i:06d}"
                fund_list.append({'基金代码': code, '基金名称': f'示例基金{i}'})

    # 不限制基金数量，生成完整的基金费率数据库
    print(f"📊 将处理全部 {len(fund_list)} 只基金")

    # 如果fund_list是DataFrame，转换为字典列表
    import pandas as pd
    if isinstance(fund_list, pd.DataFrame):
        fund_list = fund_list.to_dict('records')

    # 收集基金数据
    print(f"\n📈 正在收集基金费率数据（前 {len(fund_list)} 只）...")
    funds_data = []

    for idx, fund in enumerate(fund_list):
        if idx % 50 == 0:  # 每50只显示一次进度
            print(f"  进度: {idx}/{len(fund_list)} ({idx*100//len(fund_list)}%)")

        fund_code = fund.get('基金代码', '') if isinstance(fund, dict) else str(fund)

        try:
            # 获取基金基本信息
            basic_info = data_fetcher.get_fund_basic_info(fund_code)
            if not basic_info or '基金名称' not in basic_info:
                continue

            # 获取交易规则
            trading_rules = data_fetcher.get_fund_trading_rules(fund_code)

            # 提取费率信息
            fees = extract_fee_info(trading_rules)

            fund_data = {
                'code': fund_code,
                'name': basic_info.get('基金名称', ''),
                'type': basic_info.get('基金类型', ''),
                'company': basic_info.get('基金公司', ''),
                'establish_date': basic_info.get('成立时间', ''),
                'scale': basic_info.get('最新规模', ''),
                'fees': fees
            }

            funds_data.append(fund_data)

        except Exception as e:
            # 跳过获取失败的基金
            continue

    print(f"✅ 成功收集 {len(funds_data)} 只基金的数据")

    # 生成HTML
    print("\n📝 正在生成HTML文件...")
    html_content = generate_html_template(funds_data)

    # 保存文件
    output_file = os.path.join(project_root, 'outputs', 'reports', 'fund_fee_rates.html')
    os.makedirs(os.path.dirname(output_file), exist_ok=True)

    with open(output_file, 'w', encoding='utf-8') as f:
        f.write(html_content)

    file_size = os.path.getsize(output_file) / (1024 * 1024)  # MB

    print(f"\n✅ HTML文件生成成功！")
    print(f"📁 文件路径: {output_file}")
    print(f"📊 文件大小: {file_size:.2f} MB")
    print(f"📈 包含基金数量: {len(funds_data)}")
    print(f"💡 这是一个独立的HTML文件，可以在任何浏览器中打开使用")

    return output_file


def extract_fee_info(trading_rules):
    """从交易规则中提取费率信息"""
    fees = {
        'purchase_fee': '',
        'purchase_fee conditions': '',
        'redemption_fee': '',
        'redemption_fee_conditions': '',
        'management_fee': '',
        'custody_fee': '',
        'other_fees': ''
    }

    if trading_rules is None or trading_rules.empty:
        return fees

    try:
        # 买入费率
        purchase_rules = trading_rules[trading_rules['费用类型'] == '买入规则']
        if not purchase_rules.empty:
            fees['purchase_fee'] = purchase_rules.iloc[0].get('费用', '')
            fees['purchase_fee_conditions'] = purchase_rules.iloc[0].get('条件或名称', '')

        # 卖出费率
        redemption_rules = trading_rules[trading_rules['费用类型'] == '卖出规则']
        if not redemption_rules.empty:
            fees['redemption_fee'] = redemption_rules.iloc[0].get('费用', '')
            fees['redemption_fee_conditions'] = redemption_rules.iloc[0].get('条件或名称', '')

        # 其他费用
        other_fees = trading_rules[trading_rules['费用类型'] == '其他费用']
        if not other_fees.empty:
            for _, row in other_fees.iterrows():
                fee_name = row.get('条件或名称', '')
                fee_value = row.get('费用', '')
                if '管理费' in fee_name:
                    fees['management_fee'] = fee_value
                elif '托管费' in fee_name:
                    fees['custody_fee'] = fee_value
                else:
                    fees['other_fees'] += f"{fee_name}: {fee_value}; "
    except Exception as e:
        pass

    return fees


def generate_html_template(funds_data):
    """生成HTML模板"""

    # 将基金数据转换为JSON
    funds_json = json.dumps(funds_data, ensure_ascii=False)

    html = f'''<!DOCTYPE html>
<html lang="zh-CN">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>中国公募基金费率查询系统</title>
    <style>
        * {{
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }}

        body {{
            font-family: 'Microsoft YaHei', Arial, sans-serif;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            min-height: 100vh;
            padding: 20px;
        }}

        .container {{
            max-width: 1400px;
            margin: 0 auto;
            background: white;
            border-radius: 15px;
            box-shadow: 0 10px 40px rgba(0,0,0,0.2);
            overflow: hidden;
        }}

        .header {{
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            padding: 30px;
            text-align: center;
        }}

        .header h1 {{
            font-size: 32px;
            margin-bottom: 10px;
        }}

        .header p {{
            font-size: 16px;
            opacity: 0.9;
        }}

        .search-section {{
            padding: 30px;
            background: #f8f9fa;
            border-bottom: 2px solid #e9ecef;
        }}

        .search-box {{
            display: flex;
            gap: 15px;
            margin-bottom: 20px;
        }}

        .search-input {{
            flex: 1;
            padding: 12px 20px;
            border: 2px solid #ddd;
            border-radius: 8px;
            font-size: 16px;
            transition: all 0.3s;
        }}

        .search-input:focus {{
            outline: none;
            border-color: #667eea;
            box-shadow: 0 0 0 3px rgba(102, 126, 234, 0.1);
        }}

        .search-btn {{
            padding: 12px 30px;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            border: none;
            border-radius: 8px;
            font-size: 16px;
            cursor: pointer;
            transition: all 0.3s;
        }}

        .search-btn:hover {{
            transform: translateY(-2px);
            box-shadow: 0 5px 15px rgba(102, 126, 234, 0.3);
        }}

        .filters {{
            display: flex;
            gap: 15px;
            flex-wrap: wrap;
        }}

        .filter-select {{
            padding: 10px 15px;
            border: 2px solid #ddd;
            border-radius: 8px;
            font-size: 14px;
            cursor: pointer;
        }}

        .stats {{
            padding: 20px 30px;
            background: #e7f3ff;
            display: flex;
            justify-content: space-around;
            text-align: center;
        }}

        .stat-item {{
            flex: 1;
        }}

        .stat-number {{
            font-size: 28px;
            font-weight: bold;
            color: #667eea;
        }}

        .stat-label {{
            font-size: 14px;
            color: #666;
            margin-top: 5px;
        }}

        .results-section {{
            padding: 30px;
        }}

        .results-header {{
            display: flex;
            justify-content: space-between;
            align-items: center;
            margin-bottom: 20px;
        }}

        .results-count {{
            font-size: 18px;
            color: #666;
        }}

        .results-count strong {{
            color: #667eea;
            font-size: 24px;
        }}

        .table-container {{
            overflow-x: auto;
            border: 1px solid #e9ecef;
            border-radius: 8px;
        }}

        table {{
            width: 100%;
            border-collapse: collapse;
        }}

        thead {{
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
        }}

        th {{
            padding: 15px;
            text-align: left;
            font-weight: 600;
            white-space: nowrap;
        }}

        td {{
            padding: 15px;
            border-bottom: 1px solid #e9ecef;
        }}

        tbody tr:hover {{
            background: #f8f9fa;
        }}

        .fund-code {{
            font-weight: bold;
            color: #667eea;
        }}

        .fund-name {{
            font-weight: 600;
            color: #333;
        }}

        .fee-rate {{
            color: #e74c3c;
            font-weight: 600;
        }}

        .loading {{
            text-align: center;
            padding: 50px;
            font-size: 18px;
            color: #666;
        }}

        .no-results {{
            text-align: center;
            padding: 50px;
            font-size: 18px;
            color: #999;
        }}

        .footer {{
            padding: 20px;
            text-align: center;
            color: #666;
            font-size: 14px;
            background: #f8f9fa;
        }}

        @media (max-width: 768px) {{
            .search-box {{
                flex-direction: column;
            }}

            .stats {{
                flex-direction: column;
            }}

            th, td {{
                padding: 10px;
                font-size: 14px;
            }}
        }}
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>📊 中国公募基金费率查询系统</h1>
            <p>覆盖 {len(funds_data)} 只场外公募基金的费率信息</p>
            <p>数据更新时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}</p>
        </div>

        <div class="search-section">
            <div class="search-box">
                <input
                    type="text"
                    id="searchInput"
                    class="search-input"
                    placeholder="输入基金代码或基金名称搜索..."
                >
                <button class="search-btn" onclick="searchFunds()">🔍 搜索</button>
            </div>

            <div class="filters">
                <select id="typeFilter" class="filter-select" onchange="filterFunds()">
                    <option value="">全部类型</option>
                </select>

                <select id="feeFilter" class="filter-select" onchange="filterFunds()">
                    <option value="">全部费率</option>
                    <option value="low">低费率 (≤1.0%)</option>
                    <option value="medium">中等费率 (1.0%-1.5%)</option>
                    <option value="high">高费率 (>1.5%)</option>
                </select>

                <select id="sortFilter" class="filter-select" onchange="filterFunds()">
                    <option value="">默认排序</option>
                    <option value="code_asc">代码升序</option>
                    <option value="code_desc">代码降序</option>
                    <option value="fee_asc">费率从低到高</option>
                    <option value="fee_desc">费率从高到低</option>
                </select>
            </div>
        </div>

        <div class="stats">
            <div class="stat-item">
                <div class="stat-number" id="totalCount">{len(funds_data)}</div>
                <div class="stat-label">基金总数</div>
            </div>
            <div class="stat-item">
                <div class="stat-number" id="displayCount">0</div>
                <div class="stat-label">显示数量</div>
            </div>
            <div class="stat-item">
                <div class="stat-number" id="avgFee">-</div>
                <div class="stat-label">平均申购费率</div>
            </div>
        </div>

        <div class="results-section">
            <div class="results-header">
                <div class="results-count">
                    显示 <strong id="resultCount">0</strong> 只基金
                </div>
            </div>

            <div class="table-container">
                <table id="fundsTable">
                    <thead>
                        <tr>
                            <th>基金代码</th>
                            <th>基金名称</th>
                            <th>基金类型</th>
                            <th>基金公司</th>
                            <th>申购费率</th>
                            <th>赎回费率</th>
                            <th>管理费率</th>
                            <th>托管费率</th>
                        </tr>
                    </thead>
                    <tbody id="fundsBody">
                        <tr>
                            <td colspan="8" class="loading">请输入关键词搜索基金...</td>
                        </tr>
                    </tbody>
                </table>
            </div>
        </div>

        <div class="footer">
            <p>💡 提示：本系统数据来源于公开信息，仅供参考。具体费率请以基金公司公告为准。</p>
            <p>📅 数据更新时间：{datetime.now().strftime('%Y年%m月%d日')}</p>
        </div>
    </div>

    <script>
        // 基金数据
        const fundsData = {funds_json};

        // 当前显示的基金列表
        let currentFunds = [];

        // 初始化
        document.addEventListener('DOMContentLoaded', function() {{
            initFilters();
            // 显示所有基金
            displayFunds(fundsData.slice(0, 100)); // 默认显示前100个
            updateStats(fundsData.slice(0, 100));
        }});

        // 初始化筛选器
        function initFilters() {{
            // 获取所有基金类型
            const types = new Set();
            fundsData.forEach(fund => {{
                if (fund.type) types.add(fund.type);
            }});

            const typeFilter = document.getElementById('typeFilter');
            types.forEach(type => {{
                const option = document.createElement('option');
                option.value = type;
                option.textContent = type;
                typeFilter.appendChild(option);
            }});
        }}

        // 搜索基金
        function searchFunds() {{
            const keyword = document.getElementById('searchInput').value.trim().toLowerCase();
            filterFunds();
        }}

        // 筛选基金
        function filterFunds() {{
            const keyword = document.getElementById('searchInput').value.trim().toLowerCase();
            const typeFilter = document.getElementById('typeFilter').value;
            const feeFilter = document.getElementById('feeFilter').value;
            const sortFilter = document.getElementById('sortFilter').value;

            // 筛选
            let filtered = fundsData.filter(fund => {{
                // 关键词搜索
                const matchKeyword = !keyword ||
                    fund.code.includes(keyword) ||
                    fund.name.toLowerCase().includes(keyword) ||
                    (fund.company && fund.company.toLowerCase().includes(keyword));

                // 类型筛选
                const matchType = !typeFilter || fund.type === typeFilter;

                // 费率筛选
                let matchFee = true;
                if (feeFilter && fund.fees.purchase_fee) {{
                    const fee = parseFloat(fund.fees.purchase_fee) || 0;
                    if (feeFilter === 'low') matchFee = fee <= 1.0;
                    else if (feeFilter === 'medium') matchFee = fee > 1.0 && fee <= 1.5;
                    else if (feeFilter === 'high') matchFee = fee > 1.5;
                }}

                return matchKeyword && matchType && matchFee;
            }});

            // 排序
            if (sortFilter) {{
                filtered.sort((a, b) => {{
                    if (sortFilter === 'code_asc') return a.code.localeCompare(b.code);
                    if (sortFilter === 'code_desc') return b.code.localeCompare(a.code);
                    if (sortFilter === 'fee_asc') {{
                        const feeA = parseFloat(a.fees.purchase_fee) || 0;
                        const feeB = parseFloat(b.fees.purchase_fee) || 0;
                        return feeA - feeB;
                    }}
                    if (sortFilter === 'fee_desc') {{
                        const feeA = parseFloat(a.fees.purchase_fee) || 0;
                        const feeB = parseFloat(b.fees.purchase_fee) || 0;
                        return feeB - feeA;
                    }}
                    return 0;
                }});
            }}

            // 限制显示数量（性能考虑）
            currentFunds = filtered.slice(0, 1000);
            displayFunds(currentFunds);
            updateStats(currentFunds);
        }}

        // 显示基金列表
        function displayFunds(funds) {{
            const tbody = document.getElementById('fundsBody');
            document.getElementById('resultCount').textContent = funds.length;
            document.getElementById('displayCount').textContent = funds.length;

            if (funds.length === 0) {{
                tbody.innerHTML = '<tr><td colspan="8" class="no-results">😕 没有找到匹配的基金</td></tr>';
                return;
            }}

            tbody.innerHTML = funds.map(fund => `
                <tr>
                    <td class="fund-code">${{fund.code}}</td>
                    <td class="fund-name">${{fund.name}}</td>
                    <td>${{fund.type || '-'}}</td>
                    <td>${{fund.company || '-'}}</td>
                    <td class="fee-rate">${{fund.fees.purchase_fee || '-'}}</td>
                    <td class="fee-rate">${{fund.fees.redemption_fee || '-'}}</td>
                    <td class="fee-rate">${{fund.fees.management_fee || '-'}}</td>
                    <td class="fee-rate">${{fund.fees.custody_fee || '-'}}</td>
                </tr>
            `).join('');
        }}

        // 更新统计信息
        function updateStats(funds) {{
            if (funds.length === 0) {{
                document.getElementById('avgFee').textContent = '-';
                return;
            }}

            // 计算平均申购费率
            const fees = funds
                .map(f => parseFloat(f.fees.purchase_fee) || 0)
                .filter(f => f > 0);

            const avgFee = fees.length > 0
                ? (fees.reduce((a, b) => a + b, 0) / fees.length).toFixed(2)
                : '-';

            document.getElementById('avgFee').textContent = avgFee + '%';
        }}

        // 支持回车搜索
        document.getElementById('searchInput').addEventListener('keypress', function(e) {{
            if (e.key === 'Enter') {{
                searchFunds();
            }}
        }});
    </script>
</body>
</html>'''

    return html


if __name__ == '__main__':
    generate_fund_fund_html()
