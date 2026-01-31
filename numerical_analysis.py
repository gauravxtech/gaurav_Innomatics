import pandas as pd
import re
import json

def log(msg):
    print(msg)

# 1. Load Orders
orders = pd.read_csv('orders.csv')

# 2. Load Users
users = pd.read_json('users.json')

# 3. Load Restaurants from SQL
restaurants_data = []
with open('restaurants.sql', 'r') as f:
    for line in f:
        match = re.search(r"VALUES\s*\((\d+),\s*'([^']+)',\s*'([^']+)',\s*([\d.]+)\)", line)
        if match:
            restaurants_data.append({
                'restaurant_id': int(match.group(1)),
                'restaurant_name': match.group(2),
                'cuisine': match.group(3),
                'rating': float(match.group(4))
            })

restaurants = pd.DataFrame(restaurants_data)

# 4. Merge Data
merged_df = orders.merge(users, on='user_id', how='left')
# Use suffixes to avoid collision if any, though we mostly care about rating/city/membership
merged_df = merged_df.merge(restaurants, on='restaurant_id', how='left', suffixes=('_order', '_restaurant'))

# --- Analysis for User Requests ---

# 1. How many total orders were placed by users with Gold membership?
gold_orders_count = len(merged_df[merged_df['membership'] == 'Gold'])
print(f"1. Total orders by Gold members: {gold_orders_count}")

# 2. What is the total revenue (rounded to nearest integer) generated from orders placed in Hyderabad city?
hyd_revenue = merged_df[merged_df['city'] == 'Hyderabad']['total_amount'].sum()
print(f"2. Total revenue from Hyderabad: {round(hyd_revenue)}")

# 3. How many distinct users placed at least one order?
# This comes from the orders table user_id column
distinct_users = merged_df['user_id'].nunique()
print(f"3. Distinct users who placed orders: {distinct_users}")

# 4. What is the average order value (rounded to 2 decimals) for Gold members?
gold_aov = merged_df[merged_df['membership'] == 'Gold']['total_amount'].mean()
print(f"4. AOV for Gold members: {round(gold_aov, 2)}")

# 5. How many orders were placed for restaurants with rating ≥ 4.5?
high_rating_orders = len(merged_df[merged_df['rating'] >= 4.5])
print(f"5. Orders for restaurants with rating >= 4.5: {high_rating_orders}")

# 6. How many orders were placed in the top revenue city among Gold members only?
# First find the top revenue city for Gold members
gold_df = merged_df[merged_df['membership'] == 'Gold']
city_revenue = gold_df.groupby('city')['total_amount'].sum().sort_values(ascending=False)
top_city = city_revenue.index[0]
print(f"   Top Gold Revenue City: {top_city}")

# Now count orders in that city for Gold members
top_city_orders = len(gold_df[gold_df['city'] == top_city])
print(f"6. Orders in {top_city} by Gold members: {top_city_orders}")
