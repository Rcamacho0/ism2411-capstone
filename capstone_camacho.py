"""
ISM2411 Capstone - Retail Sales Analysis
Author: Rocco Camacho
Date: December 4, 2026

Business Questions:
1. Which product category generates the most total revenue?

2.How does revenue fluctuate throughout the year?

3. Which customer segment generates the highest average revenue per order line?


AI Disclosure: ChatGPT was used to assist with
Python syntax and understanding programming concepts.
"""

import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns


# ----- 1. LOAD -----

print("---Section 1: Load and Inspect---")

DATA_FILE = "data/capstone_retail.csv"

df = pd.read_csv(DATA_FILE)

print("Raw shape:", df.shape)
print(df.head())
df.info()
print(df.isnull().sum())
print(df.describe())

#Observation 1 there are 17 missing order dates which affects us anaylizing sales over time.

#observation 2  there are also 134 missing region values which affects rregional revenue analysis.


#Observation 3 there are 107 missing quantity values

#Observation 4# The order date and unit price are strings and need to be converted to better data types

#observation 5 the max quantity sold is 9,999 which is very unusual when the median is 2. There could be. a misinput artifically inflating revenue.


# ---- 2. CLEAN -----

print("---Section 2: Clean---")

# Standardize column names to make them consistent and easy to read.
df.columns = df.columns.str.lower().str.replace(' ', '_')

# remove rows missing dates because nobody can determine when those sales happened.
df = df.dropna(subset=['order_date'])

# Convert dates from string to datetime format for better analysis.
df['order_date'] = pd.to_datetime(df['order_date'], errors='coerce')

#remove symobls and commas so that the prices cna be used in calculations.
df["unit_price"] = df['unit_price'].str.replace("$", "", regex=False)
df["unit_price"] = df['unit_price'].str.replace(",", "", regex=False).astype(float)

# Exclude returns because this analysis is focused on striaght up sales and revenue
df = df[df["unit_price"] >= 0]

#remove quantites of 9999 because they are erros and stat buff the sales revnue.
df = df[df['quantity_sold'] != 9999]

#Fill missing quantities with median quantity because its less affected
df['quantity_sold'] = df["quantity_sold"].fillna(df["quantity_sold"].median())

# Fix category names so that they are consistent and not counted as different groups
df["product_category"] = df["product_category"].str.strip().str.title()

df['product_category'] = df["product_category"].replace(
    {"Electronix": "Electronics", "Furnitu Re": "Furniture"}
)

#REmoving duplicates son it dosent count sale more than once and mess up revenue analysis.
print('Duplicates:', df.duplicated().sum())

df = df.drop_duplicates()

print("Clean shape:", df.shape)


print(df.isnull().sum())
print(df.dtypes)
print(df["product_category"].value_counts())
print(df.describe())

#Cleaning results 
#The dataset went from 5000 to 4792 rows after cleaning. 
# 40 duplicate rows were removed.
#missing quantityt values were filled with median.
# MAximum quantiy sold of 9,999 was removed down to 60.
# the average quantity decreased from 9.56 to 3.47.

# while I cleaned there aere still 72 dates and 130 regions missing.
# they stayed because they still contain useful salers information.


# ----- 3. Derived Columns -----
print("---Section 3: Derived Columns---")

#calculate revenue to measure the value fo each sale
df['revenue'] = df['unit_price'] * df['quantity_sold']

#extract the month to anylaze monthly trends
df['month'] = df['order_date'].dt.month

#Extract the quarter to compare buisness performance across the year
df['quarter'] = df['order_date'].dt.quarter

print(df.head())
print(df.shape)

# Revenue was created to meausre the value of each sale
# Month was created to analyze monthly trends
# quarter was created to compare quarterly performance across the year

#--- 4. Desriptive Summary ---
print("---Section 4: Descriptive Summary---")

#examine the statistics of the cleaned dataset
print('\nDescriptive stats (clean):')
print(df.describe())

#Group revenue by region to compare regional sales preformance.

print('\nRevenue by region:')
print(df.groupby('region')['revenue'].sum().sort_values(ascending=False))

print(df["revenue"].describe())

# Grouping revenue by region allows us to compare geographical sales preformance.

# problem records with mssing regions are excluded from regional calculation.

# ---- 5. Buisness Question 1 ----
# Which product category generates the most revenue?
print("---Section 5: Business Question 1---")

category_revenue = df.groupby('product_category')['revenue'].sum().sort_values(ascending=False)

print(category_revenue)

#Create a horizontal bar chart to  make comapring product categories easier

plt.figure(figsize=(10, 6))

plt.barh(category_revenue.index, category_revenue.values, color='steelblue')

plt.title('Total Revenue by Product Category')
plt.xlabel('TotalRevenue ($)')
plt.ylabel('Product Category')


plt.gca().invert_yaxis()
plt.tight_layout()
plt.savefig('charts/q1_category_revenue.png')
#plt.show()
plt.close()

total_revenue = category_revenue.sum()

revenue_share = (category_revenue / total_revenue) * 100

print("Revenue share by category:")
print(revenue_share.round(2))

#Electronics generated the highest total revenue.
#A horizontal bar chart was used because it makes it easier to compare revenue across categories.
#Electronicxs covered 41.04 percent of total revenue


# --- --- 6. Buisness Question 2 ---

# How does revenue fluctuate throughout the year? Are there any seasonal trends?
print("---Section 6: Business Question 2---")


monthly_revenue = df.groupby('month')['revenue'].sum()
print(monthly_revenue)

# A line charet allows us to identify trends over time
plt.figure(figsize=(10, 6))

plt.plot(monthly_revenue.index, monthly_revenue.values, marker='o', color='steelblue')

plt.title('Monthly Revenue Trend')
plt.xlabel('Month')
plt.ylabel('Total Revenue ($)')
plt.xticks(range(1, 13))

plt.tight_layout()
plt.savefig('charts/q2_monthly_revenue.png')
#plt.show() 
plt.close()

peak_month = monthly_revenue.idxmax()
peak_revenue = monthly_revenue.max()
average_monthly = monthly_revenue.mean()

percent_above = ((peak_revenue - average_monthly) / average_monthly) * 100

print("Highest revenue month:", peak_month)
print("Highest monthly revenue:", round(peak_revenue, 2))
print("Average monthly revenue:", round(average_monthly))
print('Percentage above average:', round(percent_above, 2))

#Monthly revenue was calculated to identify seasonal patterns and help manager for their buisest months.

#A line chart was chosen because it displays changes in revenue over time

#72 records with missing dates are excluded from the line graph

# After running novemeber generated the highest revenue at $214346.35
# January generated the least revenue with $122282.72
# Revenue increased throught the year
# line chart makes changes over time eaiser to identify


# ---- 7. Buisness Question 3 ----

# Which customer segement generates the highest average revneue over time

print('----Section 7: Buisness Quesstion3----')

segment_revenue = df.groupby('customer_segment')['revenue'].mean().sort_values(ascending=False)

print(segment_revenue)

#A bar chart makes it easier to compare avergae revenue across customer segements.

plt.figure(figsize=(10, 6))

plt.bar(segment_revenue.index, segment_revenue.values, color="steelblue")

plt.title("Average Revenue by Customer Segment")
plt.xlabel("Customer Segment")
plt.ylabel("Average Revenue ($)")

plt.tight_layout()
plt.savefig("charts/q3_customer_segment.png")
#plt.show()
plt.close()

# Additional anaylsis Distribution of sales revenue

print("---Revenue Distribution---")

print('Mean:', df["revenue"].mean())
print('Median:', df["revenue"].median())

plt.figure(figsize=(10, 6))

plt.hist(df["revenue"], bins=30, color="steelblue", edgecolor="black")
plt.title("Distibution of Sales Revenue")
plt.xlabel('Revenue ($)')
plt.ylabel("Number of Sales Records")

plt.tight_layout()
plt.savefig("charts/q4_revenue_distribution.png")
plt.show()
plt.close
# The mean revenue is $424.77, while the median is $155.98.
# The higher mean suggests that large purchasdes are pulling the avergae upward.

# The meidan may better represent a typical sale because it is less affected by extreme values

# --- 8. Save Clean Data
print("----Section8: Save Clean Data---")

#Export the cleaned dataset while preserving the orginisal csv for future reference

df.to_csv("data/clean_data.csv", index=False)

print('Final shape:', df.shape)
print('Cleaned data saved successfully.')