from __future__ import annotations

import csv
import json
import re
from pathlib import Path
from typing import Dict, List, Any

DATA_DIR = Path(__file__).resolve().parent


def load_orders(path: Path) -> List[Dict[str, Any]]:
    orders: List[Dict[str, Any]] = []
    with path.open("r", encoding="utf-8", newline="") as file:
        reader = csv.DictReader(file)
        for row in reader:
            orders.append(
                {
                    "order_id": int(row["order_id"]),
                    "user_id": int(row["user_id"]),
                    "restaurant_id": int(row["restaurant_id"]),
                    "order_date": row["order_date"].strip(),
                    "total_amount": float(row["total_amount"]),
                    "order_restaurant_name": row["restaurant_name"].strip(),
                }
            )
    return orders


def load_users(path: Path) -> Dict[int, Dict[str, Any]]:
    with path.open("r", encoding="utf-8") as file:
        users_raw = json.load(file)
    users: Dict[int, Dict[str, Any]] = {}
    for user in users_raw:
        users[int(user["user_id"])] = {
            "user_name": user.get("name", ""),
            "user_city": user.get("city", ""),
            "user_membership": user.get("membership", ""),
        }
    return users


def load_restaurants(path: Path) -> Dict[int, Dict[str, Any]]:
    pattern = re.compile(
        r"INSERT INTO restaurants VALUES \((\d+), '([^']*)', '([^']*)', ([0-9.]+)\);"
    )
    restaurants: Dict[int, Dict[str, Any]] = {}
    with path.open("r", encoding="utf-8") as file:
        for line in file:
            match = pattern.search(line)
            if not match:
                continue
            restaurant_id = int(match.group(1))
            restaurant_name = match.group(2)
            cuisine = match.group(3)
            rating = float(match.group(4))
            restaurants[restaurant_id] = {
                "restaurant_master_name": restaurant_name,
                "cuisine": cuisine,
                "rating": rating,
            }
    return restaurants


def build_dataset(
    orders: List[Dict[str, Any]],
    users: Dict[int, Dict[str, Any]],
    restaurants: Dict[int, Dict[str, Any]],
) -> List[Dict[str, Any]]:
    merged: List[Dict[str, Any]] = []
    for order in orders:
        user = users.get(order["user_id"], {})
        restaurant = restaurants.get(order["restaurant_id"], {})
        merged.append(
            {
                **order,
                "user_name": user.get("user_name", ""),
                "user_city": user.get("user_city", ""),
                "user_membership": user.get("user_membership", ""),
                "restaurant_master_name": restaurant.get("restaurant_master_name", ""),
                "cuisine": restaurant.get("cuisine", ""),
                "rating": restaurant.get("rating", ""),
            }
        )
    return merged


def write_dataset(path: Path, rows: List[Dict[str, Any]]) -> None:
    if not rows:
        raise ValueError("No rows to write.")

    fieldnames = [
        "order_id",
        "user_id",
        "restaurant_id",
        "order_date",
        "total_amount",
        "order_restaurant_name",
        "user_name",
        "user_city",
        "user_membership",
        "restaurant_master_name",
        "cuisine",
        "rating",
    ]

    with path.open("w", encoding="utf-8", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)


def main() -> None:
    orders_path = DATA_DIR / "orders.csv"
    users_path = DATA_DIR / "users.json"
    restaurants_path = DATA_DIR / "restaurants.sql"
    output_path = DATA_DIR / "final_food_delivery_dataset.csv"

    orders = load_orders(orders_path)
    users = load_users(users_path)
    restaurants = load_restaurants(restaurants_path)

    merged = build_dataset(orders, users, restaurants)
    write_dataset(output_path, merged)

    print(
        "Dataset created:",
        output_path.name,
        f"(rows={len(merged)}, users={len(users)}, restaurants={len(restaurants)})",
    )


if __name__ == "__main__":
    main()
