import pandas as pd
import re
import json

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
merged_df = merged_df.merge(restaurants, on='restaurant_id', how='left', suffixes=('_order', '_restaurant'))

# --- Analysis for User Requests ---
with open('clean_num_results.txt', 'w') as res:
    # 1. Total orders by Gold members
    gold_orders_count = len(merged_df[merged_df['membership'] == 'Gold'])
    res.write(f"1. Total orders by Gold members: {gold_orders_count}\n")

    # 2. Total revenue from Hyderabad
    hyd_revenue = merged_df[merged_df['city'] == 'Hyderabad']['total_amount'].sum()
    res.write(f"2. Total revenue from Hyderabad: {round(hyd_revenue)}\n")

    # 3. Distinct users who placed orders
    distinct_users = merged_df['user_id'].nunique()
    res.write(f"3. Distinct users who placed orders: {distinct_users}\n")

    # 4. AOV for Gold members
    gold_aov = merged_df[merged_df['membership'] == 'Gold']['total_amount'].mean()
    res.write(f"4. AOV for Gold members: {round(gold_aov, 2)}\n")

    # 5. Orders for restaurants with rating >= 4.5
    high_rating_orders = len(merged_df[merged_df['rating'] >= 4.5])
    res.write(f"5. Orders for restaurants with rating >= 4.5: {high_rating_orders}\n")

    # 6. Orders in top Gold revenue city
    gold_df = merged_df[merged_df['membership'] == 'Gold']
    city_revenue = gold_df.groupby('city')['total_amount'].sum().sort_values(ascending=False)
    top_city = city_revenue.index[0]
    
    top_city_orders = len(gold_df[gold_df['city'] == top_city])
    res.write(f"6. Orders in {top_city} by Gold members: {top_city_orders}\n")
