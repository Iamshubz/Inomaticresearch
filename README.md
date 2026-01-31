
This workspace merges transactional orders with user and restaurant master data

## Files
- `orders.csv`: transactional orders
- `users.json`: user master data
- `restaurants.sql`: restaurant master data
- `final_food_delivery_dataset.csv`: merged output (generated)

## Run
1) Build the merged dataset
```bash
python build_dataset.py
```

## Output
- `final_food_delivery_dataset.csv` with order, user, and restaurant fields

