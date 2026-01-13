// 基金交易成本对比分析系统 - 前端JavaScript

document.addEventListener('DOMContentLoaded', function() {
    const form = document.getElementById('analysisForm');
    const submitBtn = document.getElementById('submitBtn');
    const loadingContainer = document.getElementById('loadingContainer');
    const errorContainer = document.getElementById('errorContainer');
    const resultSection = document.getElementById('resultSection');

    // 表单提交处理
    form.addEventListener('submit', function(e) {
        e.preventDefault();

        // 隐藏之前的错误和结果
        hideError();
        hideResult();

        // 显示加载状态
        showLoading();

        // 禁用提交按钮
        submitBtn.disabled = true;

        // 获取表单数据
        const formData = new FormData(form);

        // 发送AJAX请求
        fetch('/api/analyze', {
            method: 'POST',
            body: formData
        })
        .then(response => response.json())
        .then(data => {
            hideLoading();
            submitBtn.disabled = false;

            if (data.success) {
                displayResults(data.data);
            } else {
                showError(data.error || '分析失败，请重试');
            }
        })
        .catch(error => {
            hideLoading();
            submitBtn.disabled = false;
            console.error('Error:', error);
            showError('网络错误或服务器异常，请检查连接后重试');
        });
    });

    // 显示加载状态
    function showLoading() {
        loadingContainer.style.display = 'block';
        // 滚动到加载区域
        loadingContainer.scrollIntoView({ behavior: 'smooth', block: 'center' });
    }

    // 隐藏加载状态
    function hideLoading() {
        loadingContainer.style.display = 'none';
    }

    // 显示错误信息
    function showError(message) {
        const errorMessage = document.getElementById('errorMessage');
        errorMessage.textContent = '❌ ' + message;
        errorContainer.style.display = 'block';
        errorContainer.scrollIntoView({ behavior: 'smooth', block: 'center' });

        // 3秒后自动隐藏错误信息
        setTimeout(() => {
            hideError();
        }, 5000);
    }

    // 隐藏错误信息
    function hideError() {
        errorContainer.style.display = 'none';
    }

    // 显示分析结果
    function displayResults(data) {
        // 显示基金概况
        document.getElementById('summaryTable').innerHTML = data.summary_table;

        // 显示成本优势分析
        const costAdvantageCard = document.getElementById('costAdvantageCard');
        const costAdvantage = document.getElementById('costAdvantage');

        if (data.cost_advantage && data.cost_advantage.trim() !== '') {
            costAdvantage.innerHTML = data.cost_advantage;
            costAdvantageCard.style.display = 'block';
        } else {
            costAdvantageCard.style.display = 'none';
        }

        // 显示对比图表
        document.getElementById('comparisonChart').innerHTML = data.comparison_chart;

        // 显示最优选择
        document.getElementById('optimalTable').innerHTML = data.optimal_table;

        // 显示结果区域
        resultSection.style.display = 'block';

        // 平滑滚动到结果区域
        setTimeout(() => {
            resultSection.scrollIntoView({ behavior: 'smooth', block: 'start' });
        }, 100);

        // 初始化Bokeh图表（如果有）
        if (window.Bokeh) {
            window.Bokeh.index || (window.Bokeh.index = {});
        }
    }

    // 隐藏分析结果
    function hideResult() {
        resultSection.style.display = 'none';
    }

    // 输入验证和格式化
    const fundCodesInput = document.getElementById('fund_codes');

    fundCodesInput.addEventListener('blur', function() {
        let value = this.value;

        // 移除空格
        value = value.replace(/\s+/g, '');

        // 替换中文逗号为英文逗号
        value = value.replace(/，/g, ',');

        // 移除连续的逗号
        value = value.replace(/,+/g, ',');

        // 移除开头和结尾的逗号
        value = value.replace(/^,+|,+$/g, '');

        this.value = value;
    });

    // 购入金额验证
    const purchaseAmountInput = document.getElementById('purchase_amount');

    purchaseAmountInput.addEventListener('change', function() {
        let value = parseFloat(this.value);

        if (value < 0.01) {
            showError('购入金额必须大于0');
            this.value = 1;
        } else if (value >= 1000) {
            showError('注意：系统不支持购入金额大于等于1000万的情况');
        }
    });

    // 折扣率验证
    const discountRateInput = document.getElementById('discount_rate');

    discountRateInput.addEventListener('change', function() {
        let value = parseFloat(this.value);

        if (value < 0.01 || value > 1) {
            showError('折扣率必须在0.01-1之间');
            this.value = 0.1;
        }
    });

    // 添加输入提示动画
    const inputs = document.querySelectorAll('.form-input');

    inputs.forEach(input => {
        input.addEventListener('focus', function() {
            this.parentElement.classList.add('focused');
        });

        input.addEventListener('blur', function() {
            this.parentElement.classList.remove('focused');
        });
    });

    // 页面加载完成提示
    console.log('基金交易成本对比分析系统已加载');
    console.log('如遇问题，请检查浏览器控制台');
});
