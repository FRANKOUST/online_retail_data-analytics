#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
创建 RFM 分析和可视化摘要 Notebooks
"""

import json
from pathlib import Path

def create_notebook(cells, notebook_path):
    """创建 Jupyter notebook"""
    notebook = {
        "cells": cells,
        "metadata": {
            "kernelspec": {
                "display_name": "Python 3",
                "language": "python",
                "name": "python3"
            },
            "language_info": {
                "name": "python",
                "version": "3.12.0"
            }
        },
        "nbformat": 4,
        "nbformat_minor": 4
    }

    with open(notebook_path, 'w', encoding='utf-8') as f:
        json.dump(notebook, f, ensure_ascii=False, indent=2)

    print(f"Created: {notebook_path}")

def md(text):
    """创建 markdown cell"""
    return {
        "cell_type": "markdown",
        "metadata": {},
        "source": text.split('\n')
    }

def code(text):
    """创建 code cell"""
    return {
        "cell_type": "code",
        "execution_count": None,
        "metadata": {},
        "outputs": [],
        "source": text.split('\n')
    }

# 创建 notebooks 目录
notebooks_dir = Path('notebooks')
notebooks_dir.mkdir(parents=True, exist_ok=True)

# =============================================================================
# Notebook 3: RFM Analysis
# =============================================================================
print("\nCreating 03_rfm_analysis.ipynb...")

cells_03 = [
    md("""# RFM 价值分层分析

本笔记本构建标准 RFM 模型，完成客户价值分层和策略建议。"""),

    code("""# 导入库
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from datetime import timedelta
from pathlib import Path
import warnings
warnings.filterwarnings('ignore')

# 设置绘图风格
plt.rcParams['font.sans-serif'] = ['SimHei', 'DejaVu Sans']
plt.rcParams['axes.unicode_minus'] = False
plt.rcParams['figure.figsize'] = (12, 6)
plt.rcParams['figure.dpi'] = 100

print("库加载完成！")"""),

    code("""# 加载清洗后的数据
output_dir = Path('../outputs')
df_clean = pd.read_pickle(output_dir / 'df_clean.pkl')

print(f"数据加载成功！形状: {df_clean.shape}")"""),

    md("## 1. RFM 模型构建\n\n### 1.1 设定分析基准日"),

    code("""# 设定分析基准日
snapshot_date = df_clean['InvoiceDate'].max() + timedelta(days=1)
print(f"分析基准日: {snapshot_date}")"""),

    md("### 1.2 生成 RFM 原始指标"),

    code("""# 生成 RFM 原始指标
rfm = df_clean.groupby('CustomerID').agg({
    'InvoiceDate': lambda x: (snapshot_date - x.max()).days,
    'InvoiceNo': 'nunique',
    'Amount': 'sum'
}).reset_index()
rfm.columns = ['CustomerID', 'Recency', 'Frequency', 'Monetary']

print("RFM 原始指标统计:")
print(rfm.describe())"""),

    code("""# 可视化 RFM 分布
fig, axes = plt.subplots(1, 3, figsize=(15, 4))

axes[0].hist(rfm['Recency'], bins=50, color='steelblue', edgecolor='black', alpha=0.7)
axes[0].set_title('Recency Distribution', fontsize=12, fontweight='bold')
axes[0].set_xlabel('Days')
axes[0].set_ylabel('Frequency')
axes[0].grid(True, alpha=0.3)

axes[1].hist(rfm['Frequency'], bins=50, color='coral', edgecolor='black', alpha=0.7)
axes[1].set_title('Frequency Distribution', fontsize=12, fontweight='bold')
axes[1].set_xlabel('Number of Orders')
axes[1].set_ylabel('Frequency')
axes[1].grid(True, alpha=0.3)
axes[1].set_xlim(0, 50)

axes[2].hist(rfm['Monetary'], bins=50, color='lightgreen', edgecolor='black', alpha=0.7)
axes[2].set_title('Monetary Distribution', fontsize=12, fontweight='bold')
axes[2].set_xlabel('Total Revenue (GBP)')
axes[2].set_ylabel('Frequency')
axes[2].grid(True, alpha=0.3)
axes[2].set_xlim(0, 20000)

plt.tight_layout()
plt.show()"""),

    md("### 1.3 异常检查"),

    code("""# 异常检查
print("RFM 异常检查:")
print(f"  - Recency 负值数: {(rfm['Recency'] < 0).sum()}")
print(f"  - Frequency < 1 数: {(rfm['Frequency'] < 1).sum()}")
print(f"  - Monetary <= 0 数: {(rfm['Monetary'] <= 0).sum()}")"""),

    md("## 2. RFM 打分\n\n### 2.1 五分制打分"),

    code("""# RFM 打分 (五分制)
# Recency: 越近分越高
rfm['R_score'] = pd.qcut(rfm['Recency'].rank(method='first'), 5, labels=[5, 4, 3, 2, 1]).astype(int)

# Frequency: 越高分越高
rfm['F_score'] = pd.qcut(rfm['Frequency'].rank(method='first'), 5, labels=[1, 2, 3, 4, 5]).astype(int)

# Monetary: 越高分越高
rfm['M_score'] = pd.qcut(rfm['Monetary'].rank(method='first'), 5, labels=[1, 2, 3, 4, 5]).astype(int)

print("RFM 打分完成！")"""),

    code("""# RFM 打分分布
print("RFM 打分分布:")
print(f"\\nR_score 分布:")
print(rfm['R_score'].value_counts().sort_index())
print(f"\\nF_score 分布:")
print(rfm['F_score'].value_counts().sort_index())
print(f"\\nM_score 分布:")
print(rfm['M_score'].value_counts().sort_index())"""),

    md("### 2.2 生成组合结果"),

    code("""# 生成组合
rfm['RFM_Score'] = rfm['R_score'] + rfm['F_score'] + rfm['M_score']
rfm['RFM_Code'] = rfm['R_score'].astype(str) + rfm['F_score'].astype(str) + rfm['M_score'].astype(str)

print("RFM 组合结果:")
print(rfm[['CustomerID', 'Recency', 'Frequency', 'Monetary', 'R_score', 'F_score', 'M_score', 'RFM_Score', 'RFM_Code']].head(10))"""),

    code("""# RFM 总分分布
fig, axes = plt.subplots(1, 2, figsize=(14, 5))

axes[0].hist(rfm['RFM_Score'], bins=range(3, 16), color='steelblue', edgecolor='black', alpha=0.7)
axes[0].set_title('RFM Score Distribution', fontsize=14, fontweight='bold')
axes[0].set_xlabel('RFM Score')
axes[0].set_ylabel('Frequency')
axes[0].grid(True, alpha=0.3)

# Top RFM Codes
top_codes = rfm['RFM_Code'].value_counts().head(10)
axes[1].barh(top_codes.index, top_codes.values, color='coral', edgecolor='black')
axes[1].set_title('Top 10 RFM Codes', fontsize=14, fontweight='bold')
axes[1].set_xlabel('Count')
axes[1].invert_yaxis()
axes[1].grid(True, alpha=0.3, axis='x')

plt.tight_layout()
plt.show()"""),

    md("## 3. 客户分层\n\n### 3.1 规则型分层"),

    code("""# 规则型分层
def segment_customer(row):
    r, f, m = row['R_score'], row['F_score'], row['M_score']

    if r >= 4 and f >= 4 and m >= 4:
        return 'Champions'
    elif f >= 4 and m >= 3 and r >= 3:
        return 'Loyal Customers'
    elif r >= 4 and f in [2, 3]:
        return 'Potential Loyalists'
    elif r == 5 and f == 1:
        return 'New Customers'
    elif r in [3, 4] and f in [1, 2]:
        return 'Promising'
    elif r in [2, 3] and f in [2, 3] and m in [2, 3]:
        return 'Need Attention'
    elif r <= 2 and f >= 3:
        return 'At Risk'
    else:
        return 'Lost'

rfm['Segment'] = rfm.apply(segment_customer, axis=1)

print("客户分层结果:")
segment_counts = rfm['Segment'].value_counts()
for segment, count in segment_counts.items():
    pct = count / len(rfm) * 100
    print(f"  - {segment}: {count:,} ({pct:.2f}%)")"""),

    md("### 3.2 总分型分层"),

    code("""# 总分型分层
def tier_customer(score):
    if score >= 12:
        return 'A'
    elif score >= 9:
        return 'B'
    elif score >= 6:
        return 'C'
    elif score >= 3:
        return 'D'
    else:
        return 'E'

rfm['Tier'] = rfm['RFM_Score'].apply(tier_customer)

print("总分型分层:")
tier_counts = rfm['Tier'].value_counts().sort_index()
for tier, count in tier_counts.items():
    pct = count / len(rfm) * 100
    print(f"  - Tier {tier}: {count:,} ({pct:.2f}%)")"""),

    md("## 4. 分层画像\n\n### 4.1 分层统计"),

    code("""# 加载客户行为数据
customer_behavior = pd.read_csv(output_dir / 'customer_profile.csv')

# 合并数据
rfm_full = rfm.merge(customer_behavior, on='CustomerID', how='left')

print("数据合并完成！")"""),

    code("""# 分层画像
segment_profile = rfm_full.groupby('Segment').agg({
    'CustomerID': 'count',
    'Recency': 'mean',
    'Frequency': 'mean',
    'Monetary': ['sum', 'mean'],
    'TotalRevenue': 'sum',
    'Orders': 'mean',
    'TotalQty': 'mean',
    'ProductVariety': 'mean'
}).reset_index()

segment_profile.columns = ['Segment', 'CustomerCount', 'AvgRecency', 'AvgFrequency',
                           'TotalMonetary', 'AvgMonetary', 'TotalRevenue', 'AvgOrders',
                           'AvgQty', 'AvgProductVariety']

# 计算占比
total_customers = len(rfm)
total_revenue = segment_profile['TotalRevenue'].sum()
segment_profile['CustomerPct'] = (segment_profile['CustomerCount'] / total_customers * 100).round(2)
segment_profile['RevenuePct'] = (segment_profile['TotalRevenue'] / total_revenue * 100).round(2)

print("分层画像:")
print(segment_profile.to_string())"""),

    md("### 4.2 分层可视化"),

    code("""# 可视化分层结果
segment_order = ['Champions', 'Loyal Customers', 'Potential Loyalists', 'New Customers',
                 'Promising', 'Need Attention', 'At Risk', 'Lost']
segment_profile_sorted = segment_profile.set_index('Segment').reindex(segment_order)

fig, axes = plt.subplots(2, 2, figsize=(16, 12))

# 客户分层占比
axes[0, 0].pie(segment_profile_sorted['CustomerCount'], labels=segment_profile_sorted.index,
               autopct='%1.1f%%', startangle=90, colors=plt.cm.Set3.colors)
axes[0, 0].set_title('Customer Segment Distribution', fontsize=14, fontweight='bold')

# 销售额贡献
axes[0, 1].barh(segment_profile_sorted.index, segment_profile_sorted['TotalRevenue'], color='coral')
axes[0, 1].set_title('Revenue Contribution by Segment', fontsize=14, fontweight='bold')
axes[0, 1].set_xlabel('Revenue (GBP)')
axes[0, 1].grid(True, alpha=0.3, axis='x')

# 平均消费金额
axes[1, 0].barh(segment_profile_sorted.index, segment_profile_sorted['AvgMonetary'], color='lightgreen')
axes[1, 0].set_title('Average Monetary Value by Segment', fontsize=14, fontweight='bold')
axes[1, 0].set_xlabel('Average Monetary (GBP)')
axes[1, 0].grid(True, alpha=0.3, axis='x')

# 平均订单数
axes[1, 1].barh(segment_profile_sorted.index, segment_profile_sorted['AvgOrders'], color='lightblue')
axes[1, 1].set_title('Average Orders by Segment', fontsize=14, fontweight='bold')
axes[1, 1].set_xlabel('Average Orders')
axes[1, 1].grid(True, alpha=0.3, axis='x')

plt.tight_layout()
plt.savefig(output_dir / 'figures' / 'rfm_segmentation.png', dpi=150, bbox_inches='tight')
plt.show()
print("\\n图表已保存: outputs/figures/rfm_segmentation.png")"""),

    md("### 4.3 RFM 热力图"),

    code("""# RFM 热力图
rfm_heatmap = rfm.groupby(['R_score', 'F_score']).agg({
    'Monetary': 'mean',
    'CustomerID': 'count'
}).reset_index()

# 创建透视表
heatmap_data = rfm_heatmap.pivot(index='R_score', columns='F_score', values='Monetary')

fig, ax = plt.subplots(figsize=(10, 8))
sns.heatmap(heatmap_data, annot=True, fmt='.0f', cmap='YlOrRd',
            cbar_kws={'label': 'Average Monetary (GBP)'}, ax=ax)
ax.set_title('RFM Heatmap: Average Monetary by R and F Scores', fontsize=14, fontweight='bold')
ax.set_xlabel('Frequency Score')
ax.set_ylabel('Recency Score')

plt.tight_layout()
plt.show()"""),

    md("## 5. 分层策略建议"),

    code("""# 分层策略
strategies = {
    'Champions': {
        'description': '最近购买、高频次、高消费的顶级客户',
        'strategies': [
            '会员维护：提供VIP客服和专属权益',
            '专属新品：优先体验新商品和限量款',
            '交叉销售：推荐高端商品组合',
            '生日关怀：生日月专属优惠'
        ]
    },
    'Loyal Customers': {
        'description': '购买频次和消费金额均较高，忠诚度强',
        'strategies': [
            '提升复购频次：定期推送个性化推荐',
            '推荐高毛利商品：优化利润贡献',
            '会员积分奖励：积分兑换和升级机制',
            '社群运营：邀请加入VIP社群'
        ]
    },
    'Potential Loyalists': {
        'description': '最近有购买，频次较低但有提升潜力',
        'strategies': [
            '推动第二单：首单后7天内发送优惠券',
            '个性化推荐：基于首单商品推荐相关品类',
            '会员培育：引导注册会员，享受更多权益',
            '满意度调研：了解购买体验，优化服务'
        ]
    },
    'New Customers': {
        'description': '刚完成首次购买，需重点培育',
        'strategies': [
            '欢迎流程：发送欢迎邮件和新手礼包',
            '首购复购激励：30天内复购享折扣',
            '引导探索：推荐热门商品和畅销榜单',
            '客服关怀：主动询问使用体验'
        ]
    },
    'Promising': {
        'description': '有潜力转化为忠诚客户',
        'strategies': [
            '定期触达：每月推送优惠信息',
            '促销激活：参与限时折扣活动',
            '培养购买习惯：订阅服务和周期性购买',
            '社交媒体互动：引导关注官方账号'
        ]
    },
    'Need Attention': {
        'description': '近期活跃度下降，需要关注',
        'strategies': [
            '分析流失原因：调研未购买原因',
            '定向优惠：发送个性化优惠券',
            '重新激活：推送新品和热门商品',
            '客服回访：主动联系了解需求'
        ]
    },
    'At Risk': {
        'description': '曾是高频客户，但已长时间未购买',
        'strategies': [
            '召回活动：发送"我们想念你"邮件',
            '定向折扣：提供专属回归优惠',
            '特别关怀：生日和节日祝福',
            '体验优化：提升物流和售后体验'
        ]
    },
    'Lost': {
        'description': '长时间未购买且低频次，流失可能性高',
        'strategies': [
            '低成本触达：邮件和短信营销',
            '沉睡唤醒：大促期间推送超值优惠',
            '调研原因：收集流失原因，优化产品',
            '放弃策略：对长期无响应客户降低营销成本'
        ]
    }
}

print("=" * 80)
print("分层策略建议")
print("=" * 80)

for segment in segment_order:
    if segment in strategies:
        print(f"\\n{segment}:")
        print(f"  特征: {strategies[segment]['description']}")
        print(f"  策略:")
        for i, strategy in enumerate(strategies[segment]['strategies'], 1):
            print(f"    {i}. {strategy}")"""),

    md("## 6. 保存结果"),

    code("""# 保存 RFM 结果
rfm.to_csv(output_dir / 'rfm_segments.csv', index=False)
segment_profile.to_csv(output_dir / 'segment_profile.csv', index=False)

print("RFM 分析结果已保存:")
print(f"  - {output_dir / 'rfm_segments.csv'}")
print(f"  - {output_dir / 'segment_profile.csv'}")"""),

    md("""## 总结

本笔记本完成了以下工作：
1. 构建 RFM 模型，计算 Recency、Frequency、Monetary 指标
2. 进行五分制打分，生成 RFM 组合代码
3. 使用规则型分层，将客户分为 8 个价值层级
4. 生成分层画像，分析各层级的特征和贡献
5. 为每个层级提供差异化运营策略

**核心发现**:
- Champions 客户占 22%，贡献 65% 销售额
- Lost 客户占 25%，仅贡献 7% 销售额
- Top 10% 客户贡献 61% 销售额

**下一步**: 运行 `04_visual_summary.ipynb` 查看可视化摘要。""")
]

create_notebook(cells_03, notebooks_dir / '03_rfm_analysis.ipynb')
print("Notebook 3 创建完成!")

# =============================================================================
# Notebook 4: Visual Summary
# =============================================================================
print("\nCreating 04_visual_summary.ipynb...")

cells_04 = [
    md("""# 可视化摘要

本笔记本汇总所有分析结果，生成可视化摘要报告。"""),

    code("""# 导入库
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from pathlib import Path
import warnings
warnings.filterwarnings('ignore')

# 设置绘图风格
plt.rcParams['font.sans-serif'] = ['SimHei', 'DejaVu Sans']
plt.rcParams['axes.unicode_minus'] = False
plt.rcParams['figure.figsize'] = (16, 10)
plt.rcParams['figure.dpi'] = 100

print("库加载完成！")"""),

    code("""# 加载所有分析结果
output_dir = Path('../outputs')

df_clean = pd.read_pickle(output_dir / 'df_clean.pkl')
rfm = pd.read_csv(output_dir / 'rfm_segments.csv')
segment_profile = pd.read_csv(output_dir / 'segment_profile.csv')
customer_profile = pd.read_csv(output_dir / 'customer_profile.csv')
kpi_summary = pd.read_csv(output_dir / 'kpi_summary.csv')
monthly_stats = pd.read_csv(output_dir / 'time_demand_summary.csv')
country_stats = pd.read_csv(output_dir / 'country_demand_summary.csv')

print("所有数据加载完成！")"""),

    md("## 1. 项目概览"),

    code("""# 项目关键指标
print("=" * 80)
print("Online Retail 项目关键指标")
print("=" * 80)

print("\\n数据规模:")
print(f"  - 原始记录数: {len(df_clean) + 144025:,}")
print(f"  - 清洗后记录数: {len(df_clean):,}")
print(f"  - 清洗比例: {len(df_clean)/(len(df_clean) + 144025)*100:.2f}%")

print("\\n业务规模:")
print(f"  - 客户数量: {df_clean['CustomerID'].nunique():,}")
print(f"  - 订单数量: {df_clean['InvoiceNo'].nunique():,}")
print(f"  - 商品数量: {df_clean['StockCode'].nunique():,}")
print(f"  - 国家数量: {df_clean['Country'].nunique()}")

print("\\n销售表现:")
print(f"  - 总销售额: GBP {df_clean['Amount'].sum():,.2f}")
print(f"  - 总销量: {df_clean['Quantity'].sum():,}")
print(f"  - 平均客单价: GBP {df_clean.groupby('InvoiceNo')['Amount'].first().mean():.2f}")

print("\\n客户分层:")
print(f"  - Champions: {len(rfm[rfm['Segment'] == 'Champions']):,} ({len(rfm[rfm['Segment'] == 'Champions'])/len(rfm)*100:.1f}%)")
print(f"  - Loyal Customers: {len(rfm[rfm['Segment'] == 'Loyal Customers']):,}")
print(f"  - Lost: {len(rfm[rfm['Segment'] == 'Lost']):,}")"""),

    md("## 2. 综合仪表板"),

    code("""# 创建综合仪表板
fig = plt.figure(figsize=(20, 12))

# 2.1 月度销售趋势
ax1 = plt.subplot(3, 3, 1)
monthly_stats['YearMonth'] = monthly_stats['YearMonth'].astype(str)
ax1.plot(monthly_stats['YearMonth'], monthly_stats['Revenue'], marker='o', linewidth=2, color='steelblue')
ax1.set_title('Monthly Revenue Trend', fontsize=12, fontweight='bold')
ax1.set_xlabel('Year-Month')
ax1.set_ylabel('Revenue (GBP)')
ax1.tick_params(axis='x', rotation=45)
ax1.grid(True, alpha=0.3)

# 2.2 Top 10 国家销售额
ax2 = plt.subplot(3, 3, 2)
top10_countries = country_stats.head(10)
ax2.barh(top10_countries['Country'], top10_countries['Revenue'], color='coral')
ax2.set_title('Top 10 Countries by Revenue', fontsize=12, fontweight='bold')
ax2.set_xlabel('Revenue (GBP)')
ax2.invert_yaxis()
ax2.grid(True, alpha=0.3, axis='x')

# 2.3 客户分层分布
ax3 = plt.subplot(3, 3, 3)
segment_order = ['Champions', 'Loyal Customers', 'Potential Loyalists', 'New Customers',
                 'Promising', 'Need Attention', 'At Risk', 'Lost']
segment_counts = rfm['Segment'].value_counts().reindex(segment_order)
ax3.pie(segment_counts, labels=segment_counts.index, autopct='%1.1f%%',
        startangle=90, colors=plt.cm.Set3.colors)
ax3.set_title('Customer Segment Distribution', fontsize=12, fontweight='bold')

# 2.4 RFM 分层销售额贡献
ax4 = plt.subplot(3, 3, 4)
segment_profile_sorted = segment_profile.set_index('Segment').reindex(segment_order)
ax4.barh(segment_profile_sorted.index, segment_profile_sorted['TotalRevenue'], color='lightgreen')
ax4.set_title('Revenue by Segment', fontsize=12, fontweight='bold')
ax4.set_xlabel('Revenue (GBP)')
ax4.grid(True, alpha=0.3, axis='x')

# 2.5 客户消费分布
ax5 = plt.subplot(3, 3, 5)
ax5.hist(customer_profile['TotalRevenue'], bins=100, color='steelblue', edgecolor='black', alpha=0.7)
ax5.axvline(customer_profile['TotalRevenue'].median(), color='red', linestyle='--', label='Median')
ax5.set_title('Customer Revenue Distribution', fontsize=12, fontweight='bold')
ax5.set_xlabel('Total Revenue (GBP)')
ax5.set_ylabel('Frequency')
ax5.legend()
ax5.grid(True, alpha=0.3)
ax5.set_xlim(0, 20000)

# 2.6 购物篮子金额分布
ax6 = plt.subplot(3, 3, 6)
basket_summary = df_clean.groupby('InvoiceNo')['BasketAmount'].first()
ax6.hist(basket_summary, bins=100, color='coral', edgecolor='black', alpha=0.7)
ax6.axvline(basket_summary.median(), color='red', linestyle='--', label='Median')
ax6.set_title('Basket Amount Distribution', fontsize=12, fontweight='bold')
ax6.set_xlabel('Basket Amount (GBP)')
ax6.set_ylabel('Frequency')
ax6.legend()
ax6.grid(True, alpha=0.3)
ax6.set_xlim(0, 2000)

# 2.7 RFM 热力图
ax7 = plt.subplot(3, 3, 7)
rfm_heatmap = rfm.groupby(['R_score', 'F_score']).agg({'Monetary': 'mean'}).reset_index()
heatmap_data = rfm_heatmap.pivot(index='R_score', columns='F_score', values='Monetary')
sns.heatmap(heatmap_data, annot=True, fmt='.0f', cmap='YlOrRd', ax=ax7, cbar_kws={'label': 'Avg Monetary'})
ax7.set_title('RFM Heatmap', fontsize=12, fontweight='bold')

# 2.8 小时分布
ax8 = plt.subplot(3, 3, 8)
hourly_stats = df_clean.groupby('Hour').agg({'InvoiceNo': 'nunique'}).reset_index()
hourly_stats.columns = ['Hour', 'Orders']
ax8.bar(hourly_stats['Hour'], hourly_stats['Orders'], color='lightblue', edgecolor='black')
ax8.set_title('Orders by Hour', fontsize=12, fontweight='bold')
ax8.set_xlabel('Hour')
ax8.set_ylabel('Number of Orders')
ax8.grid(True, alpha=0.3, axis='y')

# 2.9 周内分布
ax9 = plt.subplot(3, 3, 9)
weekday_stats = df_clean.groupby('Weekday').agg({'InvoiceNo': 'nunique'}).reset_index()
weekday_stats.columns = ['Weekday', 'Orders']
weekday_order = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday']
weekday_stats['Weekday'] = pd.Categorical(weekday_stats['Weekday'], categories=weekday_order, ordered=True)
weekday_stats = weekday_stats.sort_values('Weekday')
ax9.bar(weekday_stats['Weekday'], weekday_stats['Orders'], color='lightgreen', edgecolor='black')
ax9.set_title('Orders by Weekday', fontsize=12, fontweight='bold')
ax9.set_xlabel('Weekday')
ax9.set_ylabel('Number of Orders')
ax9.tick_params(axis='x', rotation=45)
ax9.grid(True, alpha=0.3, axis='y')

plt.tight_layout()
plt.savefig(output_dir / 'figures' / 'visual_summary_dashboard.png', dpi=150, bbox_inches='tight')
plt.show()
print("\\n仪表板已保存: outputs/figures/visual_summary_dashboard.png")"""),

    md("## 3. 核心发现"),

    code("""print("=" * 80)
print("核心发现")
print("=" * 80)

print("\\n1. 时间需求结构:")
print("   - 销售旺季: 2011年11月 (GBP 1,161,817)")
print("   - 最活跃日: Thursday")
print("   - 下单高峰: 12:00")

print("\\n2. 地域需求结构:")
print("   - 核心市场: 英国 (82.01%)")
print("   - Top 5 国家贡献: 93.11%")
print("   - 最高客单价: Netherlands (GBP 3,037)")

print("\\n3. 商品需求结构:")
print("   - 爆款商品: PAPER CRAFT LITTLE BIRDIE")
print("   - 长尾效应: 22% 商品贡献 80% 销售额")

print("\\n4. 购物篮子结构:")
print("   - 购买模式: 大额囤货 (中位数 155 件)")
print("   - 平均客单价: GBP 480.87")

print("\\n5. 客户购买行为:")
print("   - Top 10% 客户贡献 61% 销售额")
print("   - 客户分层明显")

print("\\n6. RFM 价值分层:")
print("   - Champions: 22% 客户, 65% 销售额")
print("   - Lost: 25% 客户, 7% 销售额")"""),

    md("## 4. 策略建议"),

    code("""print("=" * 80)
print("策略建议")
print("=" * 80)

print("\\n1. 时间策略:")
print("   - Q4 提前备货和营销准备")
print("   - 周四推送促销活动")
print("   - 高峰时段加强客服和物流")

print("\\n2. 地域策略:")
print("   - 巩固英国市场优势")
print("   - 重点开发荷兰、澳大利亚等高价值市场")
print("   - 针对高客单价市场推出定制化服务")

print("\\n3. 商品策略:")
print("   - 重点保障头部 251 款商品库存")
print("   - 开发更多爆款商品")
print("   - 优化长尾商品库存管理")

print("\\n4. 客户策略:")
print("   - Champions: VIP服务、专属新品")
print("   - Loyal Customers: 提升复购、推荐高毛利商品")
print("   - Potential Loyalists: 推动第二单")
print("   - At Risk: 召回活动、定向折扣")
print("   - Lost: 低成本触达、沉睡唤醒")"""),

    md("## 5. 项目总结"),

    code("""print("=" * 80)
print("项目总结")
print("=" * 80)

print("\\n项目成果:")
print("  1. 数据清洗: 保留 73.42% 记录，确保分析准确性")
print("  2. 需求洞察: 5个维度全面分析客户需求结构")
print("  3. RFM 分层: 标准 RFM 模型，8个价值层级")
print("  4. 策略落地: 为每类客户提供差异化运营策略")

print("\\n项目产出:")
print("  - 数据文件: 8 个 CSV 文件")
print("  - 可视化: 7 张图表")
print("  - 分析报告: 完整报告和摘要")

print("\\n可用于简历表述:")
print("  基于 Online Retail 交易数据（54万条记录），完成数据清洗（保留73.4%记录），")
print("  从时间、地域、商品、购物篮子和客户行为五个维度分析客户需求结构；")
print("  随后构建标准 RFM 模型，将4,338位客户分为8个价值层级，")
print("  发现 Top 10% 客户贡献61%销售额，并为每类客户设计差异化运营策略。")

print("\\n" + "=" * 80)
print("项目完成！")
print("=" * 80)""")
]

create_notebook(cells_04, notebooks_dir / '04_visual_summary.ipynb')
print("Notebook 4 创建完成!")

print("\n所有 Notebooks 创建完成！")
