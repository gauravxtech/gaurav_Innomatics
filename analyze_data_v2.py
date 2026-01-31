import pandas as pd
import re
import json

def log(msg, file):
    print(msg)
    file.write(msg + "\n")

# Open results file
with open('results.txt', 'w', encoding='utf-8') as res_file:
    # 1. Load Orders
    log("Loading Orders...", res_file)
    orders = pd.read_csv('orders.csv')
    log(f"Orders shape: {orders.shape}", res_file)

    # 2. Load Users
    log("Loading Users...", res_file)
    users = pd.read_json('users.json')
    log(f"Users shape: {users.shape}", res_file)

    # 3. Load Restaurants from SQL
    log("Loading Restaurants...", res_file)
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
    log(f"Restaurants shape: {restaurants.shape}", res_file)

    # 4. Merge Data
    merged_df = orders.merge(users, on='user_id', how='left')
    merged_df = merged_df.merge(restaurants, on='restaurant_id', how='left', suffixes=('_order', '_restaurant'))

    log(f"Final Dataset shape: {merged_df.shape}", res_file)

    merged_df.to_csv('final_food_delivery_dataset.csv', index=False)
    log("Saved final_food_delivery_dataset.csv", res_file)

    # --- Analysis ---

    # Q1
    q1 = merged_df[merged_df['membership'] == 'Gold'].groupby('city')['total_amount'].sum().sort_values(ascending=False)
    log("\nQ1: City with highest revenue from Gold members:", res_file)
    log(q1.head().to_string(), res_file)

    # Q2
    q2 = merged_df.groupby('cuisine')['total_amount'].mean().sort_values(ascending=False)
    log("\nQ2: Cuisine with highest Average Order Value:", res_file)
    log(q2.head().to_string(), res_file)

    # Q3
    user_totals = merged_df.groupby('user_id')['total_amount'].sum()
    q3_count = (user_totals > 1000).sum()
    log(f"\nQ3: Distinct users with total orders > 1000: {q3_count}", res_file)

    # Q4
    def get_rating_range(rating):
        if 3.0 <= rating <= 3.5:
            return '3.0 - 3.5'
        elif 3.6 <= rating <= 4.0:
            return '3.6 - 4.0'
        elif 4.1 <= rating <= 4.5:
            return '4.1 - 4.5'
        elif 4.6 <= rating <= 5.0:
            return '4.6 - 5.0'
        else:
            return 'Other'

    merged_df['rating_range'] = merged_df['rating'].apply(get_rating_range)
    q4 = merged_df.groupby('rating_range')['total_amount'].sum().sort_values(ascending=False)
    log("\nQ4: Revenue by rating range:", res_file)
    log(q4.to_string(), res_file)

    # Q5
    q5 = merged_df[merged_df['membership'] == 'Gold'].groupby('city')['total_amount'].mean().sort_values(ascending=False)
    log("\nQ5: City with highest AOV (Gold members):", res_file)
    log(q5.head().to_string(), res_file)

    # Q6
    q6_counts = restaurants['cuisine'].value_counts()
    q6_revenue = merged_df.groupby('cuisine')['total_amount'].sum()
    log("\nQ6: Cuisine counts and revenue:", res_file)
    log(pd.concat([q6_counts, q6_revenue], axis=1, keys=['Distinct Restaurants', 'Total Revenue']).to_string(), res_file)

    # Q7
    total_orders = len(orders)
    gold_orders = len(merged_df[merged_df['membership'] == 'Gold'])
    q7_pct = (gold_orders / total_orders) * 100
    log(f"\nQ7: Percentage of orders by Gold members: {q7_pct:.1f}%", res_file)

    # Q8
    q8_stats = merged_df.groupby('restaurant_name_restaurant').agg(
        order_count=('order_id', 'count'),
        avg_order_value=('total_amount', 'mean')
    )
    q8_filtered = q8_stats[q8_stats['order_count'] < 20].sort_values(by='avg_order_value', ascending=False)
    log("\nQ8: Restaurant with highest AOV (< 20 orders):", res_file)
    log(q8_filtered.head().to_string(), res_file)

    # Q9
    combinations = [
        ('Gold', 'Indian'),
        ('Gold', 'Italian'),
        ('Regular', 'Indian'),
        ('Regular', 'Chinese')
    ]
    log("\nQ9: Revenue by combination:", res_file)
    for mem, cuis in combinations:
        rev = merged_df[(merged_df['membership'] == mem) & (merged_df['cuisine'] == cuis)]['total_amount'].sum()
        log(f"{mem} + {cuis}: {rev}", res_file)

    # Q10
    merged_df['order_date'] = pd.to_datetime(merged_df['order_date'], dayfirst=True)
    merged_df['quarter'] = merged_df['order_date'].dt.quarter
    q10 = merged_df.groupby('quarter')['total_amount'].sum().sort_values(ascending=False)
    log("\nQ10: Revenue by Quarter:", res_file)
    log(q10.to_string(), res_file)
