import pandas as pd
import re
import json

# 1. Load Orders
print("Loading Orders...")
orders = pd.read_csv('orders.csv')
print(f"Orders shape: {orders.shape}")

# 2. Load Users
print("Loading Users...")
users = pd.read_json('users.json')
print(f"Users shape: {users.shape}")

# 3. Load Restaurants from SQL
print("Loading Restaurants...")
restaurants_data = []
with open('restaurants.sql', 'r') as f:
    for line in f:
        # Regex to parse: INSERT INTO restaurants VALUES (1, 'Restaurant_1', 'Chinese', 4.8);
        match = re.search(r"VALUES\s*\((\d+),\s*'([^']+)',\s*'([^']+)',\s*([\d.]+)\)", line)
        if match:
            restaurants_data.append({
                'restaurant_id': int(match.group(1)),
                'restaurant_name': match.group(2),
                'cuisine': match.group(3),
                'rating': float(match.group(4))
            })

restaurants = pd.DataFrame(restaurants_data)
print(f"Restaurants shape: {restaurants.shape}")

# 4. Merge Data
# Merge orders with users
merged_df = orders.merge(users, on='user_id', how='left')

# Merge with restaurants
# Note: Orders has 'restaurant_id' but also 'restaurant_name'. The SQL file has 'restaurant_id' and 'restaurant_name'.
# We should join on restaurant_id as it is the primary key.
# However, let's check if there are column name conflicts. 
# Orders has 'restaurant_name', Restaurants has 'restaurant_name'. 
# The join will create restaurant_name_x and restaurant_name_y.
# We will use the one from restaurants table as source of truth for restaurant details? 
# Or as per instructions: "Join Type: Left Join (to retain all orders)"
merged_df = merged_df.merge(restaurants, on='restaurant_id', how='left', suffixes=('_order', '_restaurant'))

print(f"Final Dataset shape: {merged_df.shape}")

# Save Final Dataset
merged_df.to_csv('final_food_delivery_dataset.csv', index=False)
print("Saved final_food_delivery_dataset.csv")

# --- Analysis ---

# Q1: Which city has the highest total revenue (total_amount) from Gold members?
q1 = merged_df[merged_df['membership'] == 'Gold'].groupby('city')['total_amount'].sum().sort_values(ascending=False)
print("\nQ1: City with highest revenue from Gold members:")
print(q1.head())

# Q2: Which cuisine has the highest average order value across all orders?
q2 = merged_df.groupby('cuisine')['total_amount'].mean().sort_values(ascending=False)
print("\nQ2: Cuisine with highest Average Order Value:")
print(q2.head())

# Q3: How many distinct users placed orders worth more than ₹1000 in total (sum of all their orders)?
user_totals = merged_df.groupby('user_id')['total_amount'].sum()
q3_count = (user_totals > 1000).sum()
print(f"\nQ3: Distinct users with total orders > 1000: {q3_count}")

# Q4: Which restaurant rating range generated the highest total revenue?
# Ranges: 3.0 – 3.5, 3.6 – 4.0, 4.1 – 4.5, 4.6 – 5.0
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
print("\nQ4: Revenue by rating range:")
print(q4)

# Q5: Among Gold members, which city has the highest average order value?
q5 = merged_df[merged_df['membership'] == 'Gold'].groupby('city')['total_amount'].mean().sort_values(ascending=False)
print("\nQ5: City with highest AOV (Gold members):")
print(q5.head())

# Q6: Which cuisine has the lowest number of distinct restaurants but still contributes significant revenue?
q6_counts = restaurants['cuisine'].value_counts()
q6_revenue = merged_df.groupby('cuisine')['total_amount'].sum()
print("\nQ6: Cuisine counts and revenue:")
print(pd.concat([q6_counts, q6_revenue], axis=1, keys=['Distinct Restaurants', 'Total Revenue']))

# Q7: What percentage of total orders were placed by Gold members? (Rounded to nearest integer)
total_orders = len(orders)
gold_orders = len(merged_df[merged_df['membership'] == 'Gold'])
q7_pct = (gold_orders / total_orders) * 100
print(f"\nQ7: Percentage of orders by Gold members: {q7_pct:.1f}%")

# Q8: Which restaurant has the highest average order value but less than 20 total orders?
# Use restaurant_name from the restaurants table to be safe, or just group by restaurant_id and take name.
q8_stats = merged_df.groupby('restaurant_name_restaurant').agg(
    order_count=('order_id', 'count'),
    avg_order_value=('total_amount', 'mean')
)
q8_filtered = q8_stats[q8_stats['order_count'] < 20].sort_values(by='avg_order_value', ascending=False)
print("\nQ8: Restaurant with highest AOV (< 20 orders):")
print(q8_filtered.head())

# Q9: Which combination contributes the highest revenue?
# Options: Gold + Indian, Gold + Italian, Regular + Indian, Regular + Chinese
combinations = [
    ('Gold', 'Indian'),
    ('Gold', 'Italian'),
    ('Regular', 'Indian'),
    ('Regular', 'Chinese')
]
print("\nQ9: Revenue by combination:")
for mem, cuis in combinations:
    rev = merged_df[(merged_df['membership'] == mem) & (merged_df['cuisine'] == cuis)]['total_amount'].sum()
    print(f"{mem} + {cuis}: {rev}")

# Q10: During which quarter of the year is the total revenue highest?
merged_df['order_date'] = pd.to_datetime(merged_df['order_date'], dayfirst=True) # Assuming DD-MM-YYYY based on CSV view
merged_df['quarter'] = merged_df['order_date'].dt.quarter
q10 = merged_df.groupby('quarter')['total_amount'].sum().sort_values(ascending=False)
print("\nQ10: Revenue by Quarter:")
print(q10)
