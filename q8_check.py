import pandas as pd

# Load Orders
orders = pd.read_csv('orders.csv')

# Q8: Which restaurant has the highest average order value but less than 20 total orders?
# Use 'restaurant_name' from orders.csv
q8_stats = orders.groupby('restaurant_name').agg(
    order_count=('order_id', 'count'),
    avg_order_value=('total_amount', 'mean')
)
q8_filtered = q8_stats[q8_stats['order_count'] < 20].sort_values(by='avg_order_value', ascending=False)
print("\nQ8: Restaurant with highest AOV (< 20 orders):")
print(q8_filtered.head())
