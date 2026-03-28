import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from datetime import timedelta
import warnings
import os
from pathlib import Path
warnings.filterwarnings('ignore')


SCRIPT_DIR = Path(__file__).parent
PROJECT_DIR = SCRIPT_DIR.parent
os.chdir(PROJECT_DIR)


plt.rcParams['font.sans-serif'] = ['SimHei', 'DejaVu Sans']
plt.rcParams['axes.unicode_minus'] = False
plt.rcParams['figure.figsize'] = (12, 6)
plt.rcParams['figure.dpi'] = 100

print("=" * 80)
print("Online Retail 客户需求结构分析 + RFM 价值分层")
print("=" * 80)

# ============================================================================
# 第一部分：数据加载与审计
# ============================================================================
print("\n" + "=" * 80)
print("第一部分：数据审计与清洗")
print("=" * 80)

print("\n>>> 加载数据...")
df_raw = pd.read_excel('Online Retail.xlsx', sheet_name='Online Retail')

print("\n>>> 基础检查:")
print(f"  - 原始数据行数: {len(df_raw):,}")
print(f"  - 原始数据列数: {len(df_raw.columns)}")
print(f"\n字段列表:")
for i, col in enumerate(df_raw.columns, 1):
    print(f"  {i}. {col} ({df_raw[col].dtype})")

print("\n>>> 字段类型:")
print(df_raw.dtypes)

print("\n>>> 缺失值统计:")
missing = df_raw.isnull().sum()
missing_pct = (missing / len(df_raw) * 100).round(2)
missing_df = pd.DataFrame({
    '缺失数量': missing,
    '缺失比例(%)': missing_pct
})
print(missing_df[missing_df['缺失数量'] > 0])

print("\n>>> 重复值统计:")
duplicates = df_raw.duplicated().sum()
print(f"  - 重复行数: {duplicates:,} ({duplicates/len(df_raw)*100:.2f}%)")

print("\n>>> 业务关键字段统计:")
print(f"  - 日期范围: {df_raw['InvoiceDate'].min()} 至 {df_raw['InvoiceDate'].max()}")
print(f"  - 国家数量: {df_raw['Country'].nunique()}")
print(f"  - 客户数量(含空): {df_raw['CustomerID'].nunique()}")
print(f"  - 订单数量: {df_raw['InvoiceNo'].nunique()}")


print("\n>>> 特殊记录检查:")
df_raw['InvoiceNo_str'] = df_raw['InvoiceNo'].astype(str)
cancelled = df_raw[df_raw['InvoiceNo_str'].str.startswith('C', na=False)]
print(f"  - 取消订单数(C开头): {len(cancelled):,} ({len(cancelled)/len(df_raw)*100:.2f}%)")

negative_qty = df_raw[df_raw['Quantity'] <= 0]
print(f"  - 非正数量记录: {len(negative_qty):,} ({len(negative_qty)/len(df_raw)*100:.2f}%)")

zero_price = df_raw[df_raw['UnitPrice'] <= 0]
print(f"  - 非正单价记录: {len(zero_price):,} ({len(zero_price)/len(df_raw)*100:.2f}%)")

null_customer = df_raw[df_raw['CustomerID'].isnull()]
print(f"  - 无客户ID记录: {len(null_customer):,} ({len(null_customer)/len(df_raw)*100:.2f}%)")

# ============================================================================
# 第二部分：数据清洗
# ============================================================================
print("\n" + "=" * 80)
print("数据清洗")
print("=" * 80)

print("\n>>> 清洗规则:")
print("  1. CustomerID 非空")
print("  2. InvoiceNo 不以 C 开头")
print("  3. Quantity > 0")
print("  4. UnitPrice > 0")


df_raw['InvoiceNo'] = df_raw['InvoiceNo'].astype(str)
df_raw['CustomerID'] = df_raw['CustomerID'].astype('Int64')
df_raw['InvoiceDate'] = pd.to_datetime(df_raw['InvoiceDate'])


df_clean = df_raw[
    (df_raw['CustomerID'].notna()) &
    (~df_raw['InvoiceNo'].str.startswith('C')) &
    (df_raw['Quantity'] > 0) &
    (df_raw['UnitPrice'] > 0)
].copy()

print("\n>>> 清洗结果:")
print(f"  - 原始记录数: {len(df_raw):,}")
print(f"  - 清洗后记录数: {len(df_clean):,}")
print(f"  - 清洗掉记录数: {len(df_raw) - len(df_clean):,}")
print(f"  - 保留比例: {len(df_clean)/len(df_raw)*100:.2f}%")

print("\n>>> 清洗后关键指标:")
print(f"  - 客户数量: {df_clean['CustomerID'].nunique():,}")
print(f"  - 订单数量: {df_clean['InvoiceNo'].nunique():,}")
print(f"  - 商品数量: {df_clean['StockCode'].nunique():,}")
print(f"  - 国家数量: {df_clean['Country'].nunique()}")

# ============================================================================
# 第三部分：新增字段
# ============================================================================
print("\n" + "=" * 80)
print("新增字段")
print("=" * 80)


df_clean['Amount'] = df_clean['Quantity'] * df_clean['UnitPrice']
df_clean['YearMonth'] = df_clean['InvoiceDate'].dt.to_period('M')
df_clean['Weekday'] = df_clean['InvoiceDate'].dt.day_name()
df_clean['Hour'] = df_clean['InvoiceDate'].dt.hour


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

print("\n>>> 新增字段创建完成:")
print("  - Amount (销售额)")
print("  - YearMonth (年月)")
print("  - Weekday (星期)")
print("  - Hour (小时)")
print("  - BasketAmount (订单金额)")
print("  - BasketQty (订单件数)")
print("  - BasketSize (订单商品种类数)")

print("\n>>> 清洗后数据预览:")
print(df_clean.head(10))

# ============================================================================
# 第四部分：客户需求结构分析
# ============================================================================
print("\n" + "=" * 80)
print("第四部分：客户需求结构分析")
print("=" * 80)


print("\n" + "-" * 80)
print("4.1 时间需求结构分析")
print("-" * 80)


monthly_stats = df_clean.groupby('YearMonth').agg({
    'InvoiceNo': 'nunique',
    'CustomerID': 'nunique',
    'Amount': 'sum',
    'Quantity': 'sum'
}).reset_index()
monthly_stats.columns = ['YearMonth', 'Orders', 'Customers', 'Revenue', 'Qty']
monthly_stats['AOV'] = monthly_stats['Revenue'] / monthly_stats['Orders']
monthly_stats['ItemsPerOrder'] = monthly_stats['Qty'] / monthly_stats['Orders']

print("\n>>> 月度统计:")
print(monthly_stats.to_string())


weekday_stats = df_clean.groupby('Weekday').agg({
    'InvoiceNo': 'nunique',
    'Amount': 'sum'
}).reset_index()
weekday_stats.columns = ['Weekday', 'Orders', 'Revenue']
weekday_order = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday']
weekday_stats['Weekday'] = pd.Categorical(weekday_stats['Weekday'], categories=weekday_order, ordered=True)
weekday_stats = weekday_stats.sort_values('Weekday')

print("\n>>> 周内订单分布:")
print(weekday_stats.to_string())


hourly_stats = df_clean.groupby('Hour').agg({
    'InvoiceNo': 'nunique',
    'Amount': 'sum'
}).reset_index()
hourly_stats.columns = ['Hour', 'Orders', 'Revenue']

print("\n>>> 小时分布 (前10行):")
print(hourly_stats.head(10).to_string())


print("\n>>> 时间需求结构结论:")
peak_month = monthly_stats.loc[monthly_stats['Revenue'].idxmax()]
print(f"  1. 销售旺季: {peak_month['YearMonth']} (销售额: {peak_month['Revenue']:,.2f} GBP)")
peak_weekday = weekday_stats.loc[weekday_stats['Revenue'].idxmax()]
print(f"  2. 周内最活跃日: {peak_weekday['Weekday']} (销售额: {peak_weekday['Revenue']:,.2f} GBP)")
peak_hour = hourly_stats.loc[hourly_stats['Orders'].idxmax()]
print(f"  3. 下单高峰时段: {peak_hour['Hour']}:00 (订单数: {peak_hour['Orders']:,})")


fig, axes = plt.subplots(2, 2, figsize=(16, 12))


monthly_stats['YearMonth_str'] = monthly_stats['YearMonth'].astype(str)
axes[0, 0].plot(monthly_stats['YearMonth_str'], monthly_stats['Revenue'], marker='o', linewidth=2)
axes[0, 0].set_title('Monthly Revenue Trend', fontsize=14, fontweight='bold')
axes[0, 0].set_xlabel('Year-Month')
axes[0, 0].set_ylabel('Revenue (GBP )')
axes[0, 0].tick_params(axis='x', rotation=45)
axes[0, 0].grid(True, alpha=0.3)


axes[0, 1].bar(weekday_stats['Weekday'], weekday_stats['Revenue'], color='steelblue')
axes[0, 1].set_title('Weekly Revenue Distribution', fontsize=14, fontweight='bold')
axes[0, 1].set_xlabel('Weekday')
axes[0, 1].set_ylabel('Revenue (GBP )')
axes[0, 1].tick_params(axis='x', rotation=45)
axes[0, 1].grid(True, alpha=0.3, axis='y')


axes[1, 0].bar(hourly_stats['Hour'], hourly_stats['Orders'], color='coral')
axes[1, 0].set_title('Hourly Order Distribution', fontsize=14, fontweight='bold')
axes[1, 0].set_xlabel('Hour')
axes[1, 0].set_ylabel('Number of Orders')
axes[1, 0].grid(True, alpha=0.3, axis='y')


axes[1, 1].plot(monthly_stats['YearMonth_str'], monthly_stats['AOV'], marker='s', color='green', linewidth=2)
axes[1, 1].set_title('Monthly Average Order Value (AOV)', fontsize=14, fontweight='bold')
axes[1, 1].set_xlabel('Year-Month')
axes[1, 1].set_ylabel('AOV (GBP )')
axes[1, 1].tick_params(axis='x', rotation=45)
axes[1, 1].grid(True, alpha=0.3)

plt.tight_layout()
plt.savefig('outputs/figures/time_demand_structure.png', dpi=150, bbox_inches='tight')
print("\n  图表已保存: outputs/figures/time_demand_structure.png")
plt.close()


print("\n" + "-" * 80)
print("4.2 地域需求结构分析")
print("-" * 80)

country_stats = df_clean.groupby('Country').agg({
    'InvoiceNo': 'nunique',
    'CustomerID': 'nunique',
    'Amount': 'sum',
    'Quantity': 'sum'
}).reset_index()
country_stats.columns = ['Country', 'Orders', 'Customers', 'Revenue', 'Qty']
country_stats['AOV'] = country_stats['Revenue'] / country_stats['Orders']
country_stats = country_stats.sort_values('Revenue', ascending=False)

print("\n>>> 国家销售排名 (Top 10):")
print(country_stats.head(10).to_string())

print("\n>>> 地域集中度:")
total_revenue = country_stats['Revenue'].sum()
top5_revenue = country_stats.head(5)['Revenue'].sum()
uk_revenue = country_stats[country_stats['Country'] == 'United Kingdom']['Revenue'].sum()
print(f"  - Top 5 国家销售占比: {top5_revenue/total_revenue*100:.2f}%")
print(f"  - 英国销售占比: {uk_revenue/total_revenue*100:.2f}%")

print("\n>>> 客单价最高国家 (Top 5):")
high_aov = country_stats[country_stats['Orders'] >= 10].sort_values('AOV', ascending=False).head(5)
print(high_aov[['Country', 'AOV', 'Orders']].to_string())


print("\n>>> 地域需求结构结论:")
print(f"  1. 核心市场: 英国 (销售额占比 {uk_revenue/total_revenue*100:.2f}%)")
print(f"  2. 市场集中度极高: Top 5 国家贡献 {top5_revenue/total_revenue*100:.2f}% 销售额")
print(f"  3. 高客单价市场: {', '.join(high_aov['Country'].head(3).tolist())}")


fig, axes = plt.subplots(1, 2, figsize=(16, 6))

top10_countries = country_stats.head(10)
axes[0].barh(top10_countries['Country'], top10_countries['Revenue'], color='steelblue')
axes[0].set_title('Top 10 Countries by Revenue', fontsize=14, fontweight='bold')
axes[0].set_xlabel('Revenue (GBP )')
axes[0].invert_yaxis()
axes[0].grid(True, alpha=0.3, axis='x')


top_countries = country_stats.head(15)
axes[1].scatter(top_countries['Customers'], top_countries['Revenue'],
                s=top_countries['AOV']*2, alpha=0.6, c='coral', edgecolors='black')
for i, row in top_countries.iterrows():
    axes[1].annotate(row['Country'], (row['Customers'], row['Revenue']),
                     fontsize=8, alpha=0.7)
axes[1].set_title('Country Analysis: Customers vs Revenue (size=AOV)', fontsize=14, fontweight='bold')
axes[1].set_xlabel('Number of Customers')
axes[1].set_ylabel('Revenue (GBP )')
axes[1].grid(True, alpha=0.3)

plt.tight_layout()
plt.savefig('outputs/figures/geographic_demand_structure.png', dpi=150, bbox_inches='tight')
print("\n  图表已保存: outputs/figures/geographic_demand_structure.png")
plt.close()


print("\n" + "-" * 80)
print("4.3 商品需求结构分析")
print("-" * 80)

product_stats = df_clean.groupby(['StockCode', 'Description']).agg({
    'InvoiceNo': 'nunique',
    'CustomerID': 'nunique',
    'Amount': 'sum',
    'Quantity': 'sum'
}).reset_index()
product_stats.columns = ['StockCode', 'Description', 'Orders', 'Customers', 'Revenue', 'Qty']


non_product_codes = ['POST', 'DOT', 'M', 'B', 'BANK CHARGES', 'C2', 'S']
product_stats_clean = product_stats[~product_stats['StockCode'].isin(non_product_codes)]

print("\n>>> Top 20 商品 (按销售额):")
top_revenue = product_stats_clean.sort_values('Revenue', ascending=False).head(20)
print(top_revenue[['StockCode', 'Description', 'Revenue', 'Qty']].to_string())

print("\n>>> Top 20 商品 (按销量):")
top_qty = product_stats_clean.sort_values('Qty', ascending=False).head(20)
print(top_qty[['StockCode', 'Description', 'Qty', 'Revenue']].to_string())


total_products = len(product_stats_clean)
revenue_sorted = product_stats_clean.sort_values('Revenue', ascending=False)
revenue_sorted['cumulative_revenue'] = revenue_sorted['Revenue'].cumsum()
revenue_sorted['cumulative_pct'] = revenue_sorted['cumulative_revenue'] / total_revenue * 100

products_80pct = (revenue_sorted['cumulative_pct'] <= 80).sum() + 1
products_50pct = (revenue_sorted['cumulative_pct'] <= 50).sum() + 1

print(f"\n>>> 长尾商品分析:")
print(f"  - 总商品数: {total_products:,}")
print(f"  - 贡献50%销售额的商品数: {products_50pct} ({products_50pct/total_products*100:.2f}%)")
print(f"  - 贡献80%销售额的商品数: {products_80pct} ({products_80pct/total_products*100:.2f}%)")

print("\n>>> 商品需求结构结论:")
print(f"  1. 走量商品: {top_qty.iloc[0]['Description']} (销量: {top_qty.iloc[0]['Qty']:,})")
print(f"  2. 赚钱商品: {top_revenue.iloc[0]['Description']} (销售额: GBP {top_revenue.iloc[0]['Revenue']:,.2f})")
print(f"  3. 明显长尾结构: {products_80pct/total_products*100:.1f}% 商品贡献80%销售额")


fig, axes = plt.subplots(1, 2, figsize=(16, 6))


top20_rev = top_revenue.head(20)
axes[0].barh(range(len(top20_rev)), top20_rev['Revenue'], color='steelblue')
axes[0].set_yticks(range(len(top20_rev)))
axes[0].set_yticklabels([f"{d[:30]}..." if len(d) > 30 else d for d in top20_rev['Description']], fontsize=8)
axes[0].set_title('Top 20 Products by Revenue', fontsize=14, fontweight='bold')
axes[0].set_xlabel('Revenue (GBP )')
axes[0].invert_yaxis()
axes[0].grid(True, alpha=0.3, axis='x')


axes[1].plot(range(len(revenue_sorted.head(100))), revenue_sorted.head(100)['cumulative_pct'],
             marker='o', linewidth=2, color='coral')
axes[1].axhline(y=80, color='red', linestyle='--', label='80% threshold')
axes[1].set_title('Pareto Analysis (Product Revenue Concentration)', fontsize=14, fontweight='bold')
axes[1].set_xlabel('Product Rank')
axes[1].set_ylabel('Cumulative Revenue (%)')
axes[1].legend()
axes[1].grid(True, alpha=0.3)

plt.tight_layout()
plt.savefig('outputs/figures/product_demand_structure.png', dpi=150, bbox_inches='tight')
print("\n  图表已保存: outputs/figures/product_demand_structure.png")
plt.close()


print("\n" + "-" * 80)
print("4.4 购物篮子结构分析")
print("-" * 80)


basket_summary = df_clean.groupby('InvoiceNo').agg({
    'BasketAmount': 'first',
    'BasketQty': 'first',
    'BasketSize': 'first'
}).reset_index()

print("\n>>> 购物篮子统计:")
print(f"  - 总订单数: {len(basket_summary):,}")
print(f"  - 平均订单金额: GBP {basket_summary['BasketAmount'].mean():.2f}")
print(f"  - 平均订单件数: {basket_summary['BasketQty'].mean():.2f}")
print(f"  - 平均商品种类: {basket_summary['BasketSize'].mean():.2f}")


basket_summary['AmountBin'] = pd.cut(basket_summary['BasketAmount'],
                                      bins=[0, 50, 100, 200, 500, float('inf')],
                                      labels=['0-50', '50-100', '100-200', '200-500', '500+'])
basket_summary['QtyBin'] = pd.cut(basket_summary['BasketQty'],
                                   bins=[0, 1, 5, 10, 20, float('inf')],
                                   labels=['1', '2-5', '6-10', '11-20', '20+'])

print("\n>>> 订单金额分布:")
amount_dist = basket_summary['AmountBin'].value_counts().sort_index()
print(amount_dist)

print("\n>>> 订单件数分布:")
qty_dist = basket_summary['QtyBin'].value_counts().sort_index()
print(qty_dist)


single_item_orders = (basket_summary['BasketSize'] == 1).sum()
print(f"\n>>> 单件订单占比: {single_item_orders/len(basket_summary)*100:.2f}%")

print("\n>>> 购物篮子结构结论:")
median_amount = basket_summary['BasketAmount'].median()
median_qty = basket_summary['BasketQty'].median()
print(f"  1. 客户购买模式: {'大额囤货' if median_qty > 10 else '小额多次'} (中位数件数: {median_qty})")
print(f"  2. 订单金额中位数: GBP {median_amount:.2f}")
print(f"  3. 多件订单占比: {(1 - single_item_orders/len(basket_summary))*100:.2f}%")


fig, axes = plt.subplots(1, 3, figsize=(18, 5))


axes[0].hist(basket_summary['BasketAmount'], bins=100, color='steelblue', edgecolor='black', alpha=0.7)
axes[0].axvline(basket_summary['BasketAmount'].median(), color='red', linestyle='--', label='Median')
axes[0].set_title('Basket Amount Distribution', fontsize=14, fontweight='bold')
axes[0].set_xlabel('Basket Amount (GBP )')
axes[0].set_ylabel('Frequency')
axes[0].legend()
axes[0].grid(True, alpha=0.3)
axes[0].set_xlim(0, 2000)


axes[1].hist(basket_summary['BasketQty'], bins=50, color='coral', edgecolor='black', alpha=0.7)
axes[1].axvline(basket_summary['BasketQty'].median(), color='red', linestyle='--', label='Median')
axes[1].set_title('Basket Quantity Distribution', fontsize=14, fontweight='bold')
axes[1].set_xlabel('Quantity per Order')
axes[1].set_ylabel('Frequency')
axes[1].legend()
axes[1].grid(True, alpha=0.3)
axes[1].set_xlim(0, 200)


amount_dist.plot(kind='bar', ax=axes[2], color='lightgreen', edgecolor='black')
axes[2].set_title('Basket Amount Distribution by Range', fontsize=14, fontweight='bold')
axes[2].set_xlabel('Amount Range (GBP )')
axes[2].set_ylabel('Number of Orders')
axes[2].tick_params(axis='x', rotation=45)
axes[2].grid(True, alpha=0.3, axis='y')

plt.tight_layout()
plt.savefig('outputs/figures/basket_structure.png', dpi=150, bbox_inches='tight')
print("\n  图表已保存: outputs/figures/basket_structure.png")
plt.close()


print("\n" + "-" * 80)
print("4.5 客户购买行为结构分析")
print("-" * 80)

customer_behavior = df_clean.groupby('CustomerID').agg({
    'InvoiceNo': 'nunique',
    'Amount': 'sum',
    'Quantity': 'sum',
    'StockCode': 'nunique',
    'Country': 'first'
}).reset_index()
customer_behavior.columns = ['CustomerID', 'Orders', 'TotalRevenue', 'TotalQty', 'ProductVariety', 'Country']

print("\n>>> 客户行为统计:")
print(f"  - 客户总数: {len(customer_behavior):,}")
print(f"  - 平均订单数: {customer_behavior['Orders'].mean():.2f}")
print(f"  - 平均消费金额: GBP {customer_behavior['TotalRevenue'].mean():.2f}")
print(f"  - 平均购买件数: {customer_behavior['TotalQty'].mean():.2f}")
print(f"  - 平均商品种类: {customer_behavior['ProductVariety'].mean():.2f}")


customer_behavior['RevenueDecile'] = pd.qcut(customer_behavior['TotalRevenue'], 10, labels=False, duplicates='drop')
revenue_by_decile = customer_behavior.groupby('RevenueDecile')['TotalRevenue'].sum()
print("\n>>> 客户消费分层 (按十分位):")
for i, revenue in revenue_by_decile.items():
    pct = revenue / customer_behavior['TotalRevenue'].sum() * 100
    print(f"  - 第{i+1}层: GBP {revenue:,.2f} ({pct:.2f}%)")


top_10pct_customers = int(len(customer_behavior) * 0.1)
top_customers = customer_behavior.nlargest(top_10pct_customers, 'TotalRevenue')
top_customers_revenue = top_customers['TotalRevenue'].sum()
print(f"\n>>> Top 10% 客户贡献:")
print(f"  - 客户数: {len(top_customers):,}")
print(f"  - 销售额: GBP {top_customers_revenue:,.2f} ({top_customers_revenue/customer_behavior['TotalRevenue'].sum()*100:.2f}%)")

print("\n>>> 客户购买行为结论:")
print(f"  1. 客户消费高度分层: Top 10% 客户贡献 {top_customers_revenue/customer_behavior['TotalRevenue'].sum()*100:.1f}% 销售额")
print(f"  2. 客户订单数分布: 中位数 {customer_behavior['Orders'].median()} 单")
print(f"  3. 客户消费金额分布: 中位数 GBP {customer_behavior['TotalRevenue'].median():.2f}")


fig, axes = plt.subplots(1, 3, figsize=(18, 5))


axes[0].hist(customer_behavior['TotalRevenue'], bins=100, color='steelblue', edgecolor='black', alpha=0.7)
axes[0].axvline(customer_behavior['TotalRevenue'].median(), color='red', linestyle='--', label='Median')
axes[0].set_title('Customer Revenue Distribution', fontsize=14, fontweight='bold')
axes[0].set_xlabel('Total Revenue (GBP )')
axes[0].set_ylabel('Number of Customers')
axes[0].legend()
axes[0].grid(True, alpha=0.3)
axes[0].set_xlim(0, 20000)


axes[1].hist(customer_behavior['Orders'], bins=50, color='coral', edgecolor='black', alpha=0.7)
axes[1].axvline(customer_behavior['Orders'].median(), color='red', linestyle='--', label='Median')
axes[1].set_title('Customer Order Distribution', fontsize=14, fontweight='bold')
axes[1].set_xlabel('Number of Orders')
axes[1].set_ylabel('Number of Customers')
axes[1].legend()
axes[1].grid(True, alpha=0.3)


axes[2].hist(customer_behavior['ProductVariety'], bins=50, color='lightgreen', edgecolor='black', alpha=0.7)
axes[2].axvline(customer_behavior['ProductVariety'].median(), color='red', linestyle='--', label='Median')
axes[2].set_title('Customer Product Variety Distribution', fontsize=14, fontweight='bold')
axes[2].set_xlabel('Number of Unique Products')
axes[2].set_ylabel('Number of Customers')
axes[2].legend()
axes[2].grid(True, alpha=0.3)

plt.tight_layout()
plt.savefig('outputs/figures/customer_behavior.png', dpi=150, bbox_inches='tight')
print("\n  图表已保存: outputs/figures/customer_behavior.png")
plt.close()

# ============================================================================
# 第五部分：RFM 价值分层
# ============================================================================
print("\n" + "=" * 80)
print("第五部分：RFM 价值分层")
print("=" * 80)


snapshot_date = df_clean['InvoiceDate'].max() + timedelta(days=1)
print(f"\n>>> 分析基准日: {snapshot_date}")


rfm = df_clean.groupby('CustomerID').agg({
    'InvoiceDate': lambda x: (snapshot_date - x.max()).days,
    'InvoiceNo': 'nunique',
    'Amount': 'sum'
}).reset_index()
rfm.columns = ['CustomerID', 'Recency', 'Frequency', 'Monetary']

print("\n>>> RFM 原始指标统计:")
print(rfm.describe())


print("\n>>> RFM 异常检查:")
print(f"  - Recency 负值数: {(rfm['Recency'] < 0).sum()}")
print(f"  - Frequency < 1 数: {(rfm['Frequency'] < 1).sum()}")
print(f"  - Monetary <= 0 数: {(rfm['Monetary'] <= 0).sum()}")


print("\n>>> RFM 打分 (五分制):")


rfm['R_score'] = pd.qcut(rfm['Recency'].rank(method='first'), 5, labels=[5, 4, 3, 2, 1]).astype(int)


rfm['F_score'] = pd.qcut(rfm['Frequency'].rank(method='first'), 5, labels=[1, 2, 3, 4, 5]).astype(int)


rfm['M_score'] = pd.qcut(rfm['Monetary'].rank(method='first'), 5, labels=[1, 2, 3, 4, 5]).astype(int)


rfm['RFM_Score'] = rfm['R_score'] + rfm['F_score'] + rfm['M_score']
rfm['RFM_Code'] = rfm['R_score'].astype(str) + rfm['F_score'].astype(str) + rfm['M_score'].astype(str)

print("\n>>> RFM 打分分布:")
print(f"  - R_score 分布:\n{rfm['R_score'].value_counts().sort_index()}")
print(f"\n  - F_score 分布:\n{rfm['F_score'].value_counts().sort_index()}")
print(f"\n  - M_score 分布:\n{rfm['M_score'].value_counts().sort_index()}")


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

print("\n>>> 客户分层结果:")
segment_counts = rfm['Segment'].value_counts()
for segment, count in segment_counts.items():
    pct = count / len(rfm) * 100
    print(f"  - {segment}: {count:,} ({pct:.2f}%)")


print("\n>>> 客户分层画像:")


rfm_full = rfm.merge(customer_behavior, on='CustomerID', how='left')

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


total_customers = len(rfm)
total_revenue = segment_profile['TotalRevenue'].sum()
segment_profile['CustomerPct'] = (segment_profile['CustomerCount'] / total_customers * 100).round(2)
segment_profile['RevenuePct'] = (segment_profile['TotalRevenue'] / total_revenue * 100).round(2)


segment_profile['AvgBasketAmount'] = (segment_profile['TotalRevenue'] / segment_profile['TotalMonetary']).round(2)

print("\n" + segment_profile.to_string())


print("\n>>> 分层策略建议:")
strategies = {
    'Champions': '会员维护、专属新品、交叉销售、VIP服务',
    'Loyal Customers': '提升复购频次、推荐高毛利商品、会员积分奖励',
    'Potential Loyalists': '首单后培育、优惠刺激第二单、个性化推荐',
    'New Customers': '欢迎流程、首次复购激励、引导探索更多品类',
    'Promising': '定期触达、促销激活、培养购买习惯',
    'Need Attention': '分析流失原因、定向优惠、重新激活',
    'At Risk': '召回活动、定向折扣、特别关怀',
    'Lost': '低成本触达、沉睡唤醒、调研原因'
}

for segment, strategy in strategies.items():
    if segment in segment_profile['Segment'].values:
        print(f"  - {segment}: {strategy}")


fig, axes = plt.subplots(2, 2, figsize=(16, 12))


axes[0, 0].hist(rfm['Recency'], bins=30, color='steelblue', edgecolor='black', alpha=0.7)
axes[0, 0].set_title('Recency Distribution', fontsize=12, fontweight='bold')
axes[0, 0].set_xlabel('Days')
axes[0, 0].set_ylabel('Frequency')
axes[0, 0].grid(True, alpha=0.3)

axes[0, 1].hist(rfm['Frequency'], bins=30, color='coral', edgecolor='black', alpha=0.7)
axes[0, 1].set_title('Frequency Distribution', fontsize=12, fontweight='bold')
axes[0, 1].set_xlabel('Orders')
axes[0, 1].set_ylabel('Frequency')
axes[0, 1].grid(True, alpha=0.3)
axes[0, 1].set_xlim(0, 50)


segment_order = ['Champions', 'Loyal Customers', 'Potential Loyalists', 'New Customers',
                 'Promising', 'Need Attention', 'At Risk', 'Lost']
segment_profile_sorted = segment_profile.set_index('Segment').reindex(segment_order)
axes[1, 0].pie(segment_profile_sorted['CustomerCount'], labels=segment_profile_sorted.index,
               autopct='%1.1f%%', startangle=90, colors=plt.cm.Set3.colors)
axes[1, 0].set_title('Customer Segment Distribution', fontsize=14, fontweight='bold')


axes[1, 1].barh(segment_profile_sorted.index, segment_profile_sorted['TotalRevenue'], color='coral')
axes[1, 1].set_title('Revenue Contribution by Segment', fontsize=14, fontweight='bold')
axes[1, 1].set_xlabel('Revenue (GBP )')
axes[1, 1].grid(True, alpha=0.3, axis='x')

plt.tight_layout()
plt.savefig('outputs/figures/rfm_segmentation.png', dpi=150, bbox_inches='tight')
print("\n  图表已保存: outputs/figures/rfm_segmentation.png")
plt.close()

# ============================================================================
# 第六部分：输出
# ============================================================================
print("\n" + "=" * 80)
print("第六部分：输出文件")
print("=" * 80)


kpi_summary = pd.DataFrame({
    'Metric': [
        '原始记录数',
        '清洗后记录数',
        '清洗掉记录数',
        '保留比例(%)',
        '清洗后客户数',
        '清洗后订单数',
        '清洗后商品数',
        '清洗后国家数',
        '总销售额(GBP )',
        '总销量',
        '平均客单价(GBP )',
        '平均件单量',
        '取消订单数',
        '无客户ID记录数',
        '非正数量记录数',
        '非正单价记录数'
    ],
    'Value': [
        len(df_raw),
        len(df_clean),
        len(df_raw) - len(df_clean),
        round(len(df_clean)/len(df_raw)*100, 2),
        df_clean['CustomerID'].nunique(),
        df_clean['InvoiceNo'].nunique(),
        df_clean['StockCode'].nunique(),
        df_clean['Country'].nunique(),
        round(df_clean['Amount'].sum(), 2),
        df_clean['Quantity'].sum(),
        round(df_clean.groupby('InvoiceNo')['Amount'].first().mean(), 2),
        round(df_clean.groupby('InvoiceNo')['Quantity'].sum().mean(), 2),
        len(cancelled),
        len(null_customer),
        len(negative_qty),
        len(zero_price)
    ]
})
kpi_summary.to_csv('outputs/kpi_summary.csv', index=False)
print("\n  KPI Summary 已保存: outputs/kpi_summary.csv")


customer_profile = customer_behavior.merge(rfm[['CustomerID', 'Recency', 'Frequency',
                                                 'Monetary', 'R_score', 'F_score',
                                                 'M_score', 'RFM_Score', 'RFM_Code',
                                                 'Segment', 'Tier']],
                                            on='CustomerID', how='left')
customer_profile.to_csv('outputs/customer_profile.csv', index=False)
print("  Customer Profile 已保存: outputs/customer_profile.csv")


rfm.to_csv('outputs/rfm_segments.csv', index=False)
print("  RFM Segments 已保存: outputs/rfm_segments.csv")


product_stats_clean.to_csv('outputs/product_demand_summary.csv', index=False)
print("  Product Demand Summary 已保存: outputs/product_demand_summary.csv")


country_stats.to_csv('outputs/country_demand_summary.csv', index=False)
print("  Country Demand Summary 已保存: outputs/country_demand_summary.csv")


monthly_stats.to_csv('outputs/time_demand_summary.csv', index=False)
print("  Time Demand Summary 已保存: outputs/time_demand_summary.csv")


segment_profile.to_csv('outputs/segment_profile.csv', index=False)
print("  Segment Profile 已保存: outputs/segment_profile.csv")

print("\n" + "=" * 80)
print("分析完成!")
print("=" * 80)
