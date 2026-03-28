#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
创建 Jupyter Notebooks 用于 Online Retail 分析
"""

import json
import os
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

def create_markdown_cell(text):
    """创建 markdown cell"""
    return {
        "cell_type": "markdown",
        "metadata": {},
        "source": text.split('\n')
    }

def create_code_cell(code):
    """创建 code cell"""
    return {
        "cell_type": "code",
        "execution_count": None,
        "metadata": {},
        "outputs": [],
        "source": code.split('\n')
    }

# 创建 notebooks 目录
notebooks_dir = Path('notebooks')
notebooks_dir.mkdir(parents=True, exist_ok=True)

# =============================================================================
# Notebook 1: Data Audit
# =============================================================================
print("Creating 01_data_audit.ipynb...")

cells_01 = [
    create_markdown_cell("""# Online Retail 数据审计与清洗

本笔记本完成数据加载、质量检查和清洗工作。"""),

    create_code_cell("""# 导入库
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from pathlib import Path
import warnings
warnings.filterwarnings('ignore')

# 设置显示选项
pd.set_option('display.max_columns', 50)
pd.set_option('display.max_rows', 100)
pd.set_option('display.float_format', lambda x: '%.2f' % x)

# 设置绘图风格
plt.rcParams['font.sans-serif'] = ['SimHei', 'DejaVu Sans']
plt.rcParams['axes.unicode_minus'] = False
plt.rcParams['figure.figsize'] = (12, 6)
plt.rcParams['figure.dpi'] = 100

print("库加载完成！")"""),

    create_markdown_cell("## 1. 数据加载"),

    create_code_cell("""# 加载数据
df_raw = pd.read_excel('Online Retail.xlsx', sheet_name='Online Retail')

print(f"数据加载成功！")
print(f"原始数据形状: {df_raw.shape}")"""),

    create_code_cell("# 查看前几行\ndf_raw.head(10)"),

    create_code_cell("""# 查看字段类型
print("字段类型:")
print(df_raw.dtypes)"""),

    create_code_cell("# 基础统计\ndf_raw.describe()"),

    create_markdown_cell("## 2. 数据质量检查\n\n### 2.1 缺失值分析"),

    create_code_cell("""# 缺失值统计
missing = df_raw.isnull().sum()
missing_pct = (missing / len(df_raw) * 100).round(2)
missing_df = pd.DataFrame({
    '缺失数量': missing,
    '缺失比例(%)': missing_pct
})

print("缺失值统计:")
missing_df[missing_df['缺失数量'] > 0]"""),

    create_code_cell("""# 缺失值可视化
fig, ax = plt.subplots(figsize=(10, 6))
missing_counts = df_raw.isnull().sum()
missing_counts = missing_counts[missing_counts > 0]

if len(missing_counts) > 0:
    ax.bar(missing_counts.index, missing_counts.values, color='coral', edgecolor='black')
    ax.set_title('Missing Values by Column', fontsize=14, fontweight='bold')
    ax.set_xlabel('Column')
    ax.set_ylabel('Missing Count')
    ax.grid(True, alpha=0.3, axis='y')

    # 添加数值标签
    for i, v in enumerate(missing_counts.values):
        ax.text(i, v, f'{v:,}', ha='center', va='bottom')

    plt.tight_layout()
    plt.show()
else:
    print("没有缺失值！")"""),

    create_markdown_cell("### 2.2 重复值分析"),

    create_code_cell("""# 重复值统计
duplicates = df_raw.duplicated().sum()
print(f"重复行数: {duplicates:,} ({duplicates/len(df_raw)*100:.2f}%)")"""),

    create_markdown_cell("### 2.3 业务关键字段检查"),

    create_code_cell("""# 日期范围
print(f"日期范围: {df_raw['InvoiceDate'].min()} 至 {df_raw['InvoiceDate'].max()}")

# 国家数量
print(f"国家数量: {df_raw['Country'].nunique()}")

# 客户数量
print(f"客户数量(含空): {df_raw['CustomerID'].nunique()}")

# 订单数量
print(f"订单数量: {df_raw['InvoiceNo'].nunique()}")

# 商品数量
print(f"商品数量: {df_raw['StockCode'].nunique()}")"""),

    create_markdown_cell("### 2.4 特殊记录检查"),

    create_code_cell("""# 转换InvoiceNo为字符串
df_raw['InvoiceNo_str'] = df_raw['InvoiceNo'].astype(str)

# 取消订单 (C开头)
cancelled = df_raw[df_raw['InvoiceNo_str'].str.startswith('C', na=False)]
print(f"取消订单数(C开头): {len(cancelled):,} ({len(cancelled)/len(df_raw)*100:.2f}%)")

# 非正数量
negative_qty = df_raw[df_raw['Quantity'] <= 0]
print(f"非正数量记录: {len(negative_qty):,} ({len(negative_qty)/len(df_raw)*100:.2f}%)")

# 非正单价
zero_price = df_raw[df_raw['UnitPrice'] <= 0]
print(f"非正单价记录: {len(zero_price):,} ({len(zero_price)/len(df_raw)*100:.2f}%)")

# 无客户ID
null_customer = df_raw[df_raw['CustomerID'].isnull()]
print(f"无客户ID记录: {len(null_customer):,} ({len(null_customer)/len(df_raw)*100:.2f}%)")"""),

    create_code_cell("""# 可视化特殊记录分布
special_records = {
    '取消订单': len(cancelled),
    '非正数量': len(negative_qty),
    '非正单价': len(zero_price),
    '无客户ID': len(null_customer)
}

fig, ax = plt.subplots(figsize=(10, 6))
bars = ax.bar(special_records.keys(), special_records.values(),
               color=['coral', 'lightblue', 'lightgreen', 'gold'], edgecolor='black')
ax.set_title('Special Records Distribution', fontsize=14, fontweight='bold')
ax.set_ylabel('Count')
ax.grid(True, alpha=0.3, axis='y')

# 添加数值标签
for bar in bars:
    height = bar.get_height()
    ax.text(bar.get_x() + bar.get_width()/2., height,
            f'{int(height):,}',
            ha='center', va='bottom', fontsize=10)

plt.tight_layout()
plt.show()"""),

    create_markdown_cell("""## 3. 数据清洗

### 3.1 清洗规则

根据agent.md规范，保留以下记录：
1. CustomerID 非空
2. InvoiceNo 不以 C 开头（排除取消订单）
3. Quantity > 0
4. UnitPrice > 0"""),

    create_code_cell("""# 字段类型转换
df_raw['InvoiceNo'] = df_raw['InvoiceNo'].astype(str)
df_raw['CustomerID'] = df_raw['CustomerID'].astype('Int64')
df_raw['InvoiceDate'] = pd.to_datetime(df_raw['InvoiceDate'])

# 数据清洗
df_clean = df_raw[
    (df_raw['CustomerID'].notna()) &
    (~df_raw['InvoiceNo'].str.startswith('C')) &
    (df_raw['Quantity'] > 0) &
    (df_raw['UnitPrice'] > 0)
].copy()

print("清洗结果:")
print(f"  原始记录数: {len(df_raw):,}")
print(f"  清洗后记录数: {len(df_clean):,}")
print(f"  清洗掉记录数: {len(df_raw) - len(df_clean):,}")
print(f"  保留比例: {len(df_clean)/len(df_raw)*100:.2f}%")"""),

    create_code_cell("""# 清洗后关键指标
print("清洗后关键指标:")
print(f"  客户数量: {df_clean['CustomerID'].nunique():,}")
print(f"  订单数量: {df_clean['InvoiceNo'].nunique():,}")
print(f"  商品数量: {df_clean['StockCode'].nunique():,}")
print(f"  国家数量: {df_clean['Country'].nunique()}")"""),

    create_markdown_cell("## 4. 新增字段"),

    create_code_cell("""# 基础字段
df_clean['Amount'] = df_clean['Quantity'] * df_clean['UnitPrice']
df_clean['YearMonth'] = df_clean['InvoiceDate'].dt.to_period('M')
df_clean['Weekday'] = df_clean['InvoiceDate'].dt.day_name()
df_clean['Hour'] = df_clean['InvoiceDate'].dt.hour

print("基础字段创建完成:")
print("  - Amount (销售额)")
print("  - YearMonth (年月)")
print("  - Weekday (星期)")
print("  - Hour (小时)")"""),

    create_code_cell("""# 购物篮子字段
basket_stats = df_clean.groupby('InvoiceNo').agg({
    'Amount': 'sum',
    'Quantity': 'sum',
    'StockCode': 'nunique'
}).rename(columns={
    'Amount': 'BasketAmount',
    'Quantity': 'BasketQty',
    'StockCode': 'BasketSize'
})

df_clean = df_clean.merge(basket_stats, left_on='InvoiceNo', right_index=True, how='left')

print("购物篮子字段创建完成:")
print("  - BasketAmount (订单金额)")
print("  - BasketQty (订单件数)")
print("  - BasketSize (订单商品种类数)")"""),

    create_code_cell("# 查看清洗后数据\ndf_clean.head(10)"),

    create_code_cell("# 数据概况\ndf_clean.describe()"),

    create_markdown_cell("## 5. 保存清洗后数据"),

    create_code_cell("""# 保存清洗后的数据
output_dir = Path('../outputs')
output_dir.mkdir(parents=True, exist_ok=True)

# 保存为pickle格式（保留数据类型）
df_clean.to_pickle(output_dir / 'df_clean.pkl')

print(f"清洗后数据已保存: {output_dir / 'df_clean.pkl'}")
print(f"数据形状: {df_clean.shape}")"""),

    create_markdown_cell("## 6. 数据质量摘要"),

    create_code_cell("""# 创建数据质量摘要
quality_summary = pd.DataFrame({
    '指标': [
        '原始记录数', '清洗后记录数', '清洗掉记录数', '保留比例(%)',
        '清洗后客户数', '清洗后订单数', '清洗后商品数', '清洗后国家数',
        '总销售额(GBP)', '总销量',
        '取消订单数', '无客户ID记录数', '非正数量记录数', '非正单价记录数'
    ],
    '数值': [
        len(df_raw), len(df_clean), len(df_raw) - len(df_clean),
        round(len(df_clean)/len(df_raw)*100, 2),
        df_clean['CustomerID'].nunique(), df_clean['InvoiceNo'].nunique(),
        df_clean['StockCode'].nunique(), df_clean['Country'].nunique(),
        round(df_clean['Amount'].sum(), 2), df_clean['Quantity'].sum(),
        len(cancelled), len(null_customer), len(negative_qty), len(zero_price)
    ]
})

quality_summary.to_csv(output_dir / 'kpi_summary.csv', index=False)

print("数据质量摘要:")
print(quality_summary.to_string(index=False))"""),

    create_markdown_cell("""## 总结

本笔记本完成了以下工作：
1. 加载原始数据并进行基础检查
2. 分析缺失值、重复值和特殊记录
3. 按照规范清洗数据（保留73.42%记录）
4. 创建衍生字段（Amount、YearMonth、BasketAmount等）
5. 保存清洗后的数据供后续分析使用

**下一步**: 运行 `02_demand_structure_analysis.ipynb` 进行客户需求结构分析。""")
]

create_notebook(cells_01, notebooks_dir / '01_data_audit.ipynb')

print("\nNotebook 1 创建完成!")
