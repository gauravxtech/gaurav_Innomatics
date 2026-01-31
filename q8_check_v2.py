import pandas as pd
import sys

# Load Orders
orders = pd.read_csv('orders.csv')

options = [
    "Grand Cafe Punjabi",
    "Grand Restaurant South Indian",
    "Ruchi Mess Multicuisine",
    "Ruchi Foods Chinese"
]

# Q8: Which restaurant has the highest average order value but less than 20 total orders?
stats = orders.groupby('restaurant_name').agg(
    order_count=('order_id', 'count'),
    total_revenue=('total_amount', 'sum'),
    avg_order_value=('total_amount', 'mean')
)

print("Q8 Stats for Options:")
filtered_stats = stats.loc[stats.index.isin(options)]
print(filtered_stats)

# Explicitly ensure stdout is flushed
sys.stdout.flush()

# Also write to a clean ascii file
with open('q8_clean_results.txt', 'w', encoding='utf-8') as f:
    f.write(filtered_stats.to_string())
