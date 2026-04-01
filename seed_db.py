import random
from datetime import datetime, timedelta, timezone
import calendar
from passlib.context import CryptContext

from app.db.session import SessionLocal
from app import models

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

# -------------------------
# MOCK DATA
# -------------------------

mockCategories = [
    { 'id': 1, 'name': 'Groceries', 'currentSpace': 12.0, 'salesPercentage': 42.5, 'recommendedSpace': 15.3, 'variance': 3.3 },
    { 'id': 2, 'name': 'Household', 'currentSpace': 8.0, 'salesPercentage': 18.5, 'recommendedSpace': 6.7, 'variance': -1.3 },
    { 'id': 3, 'name': 'Personal Care', 'currentSpace': 6.0, 'salesPercentage': 16.2, 'recommendedSpace': 5.8, 'variance': -0.2 },
    { 'id': 4, 'name': 'Beverages', 'currentSpace': 9.0, 'salesPercentage': 12.8, 'recommendedSpace': 4.6, 'variance': -4.4 },
    { 'id': 5, 'name': 'Snacks', 'currentSpace': 7.0, 'salesPercentage': 10.0, 'recommendedSpace': 3.6, 'variance': -3.4 },
]

mockProducts = [
    # Core products (top 20%)
    { "id": 1, "sku": "GR-001", "name": "Premium Rice 5kg", "category": "Groceries", "price": 12.99, "currentShelfSpace": 2.5, "salesPercentage": 8.5, "isTail": False },
    { "id": 2, "sku": "GR-002", "name": "Wheat Flour 2kg", "category": "Groceries", "price": 5.99, "currentShelfSpace": 2.0, "salesPercentage": 7.2, "isTail": False },
    { "id": 3, "sku": "HH-001", "name": "Laundry Detergent 3L", "category": "Household", "price": 15.99, "currentShelfSpace": 1.8, "salesPercentage": 6.8, "isTail": False },
    { "id": 4, "sku": "PC-001", "name": "Shampoo 500ml", "category": "Personal Care", "price": 8.99, "currentShelfSpace": 1.5, "salesPercentage": 5.9, "isTail": False },
    { "id": 5, "sku": "GR-003", "name": "Cooking Oil 2L", "category": "Groceries", "price": 11.99, "currentShelfSpace": 2.2, "salesPercentage": 5.5, "isTail": False },
    { "id": 6, "sku": "GR-004", "name": "Sugar 1kg", "category": "Groceries", "price": 3.99, "currentShelfSpace": 1.8, "salesPercentage": 5.1, "isTail": False },
    { "id": 7, "sku": "BV-001", "name": "Milk 1L", "category": "Beverages", "price": 2.99, "currentShelfSpace": 3.0, "salesPercentage": 4.8, "isTail": False },
    { "id": 8, "sku": "GR-005", "name": "Tea Bags 100ct", "category": "Groceries", "price": 6.99, "currentShelfSpace": 1.2, "salesPercentage": 4.5, "isTail": False },
    { "id": 9, "sku": "HH-002", "name": "Dish Soap 750ml", "category": "Household", "price": 4.99, "currentShelfSpace": 1.4, "salesPercentage": 4.2, "isTail": False },
    { "id": 10, "sku": "SN-001", "name": "Potato Chips 200g", "category": "Snacks", "price": 3.49, "currentShelfSpace": 2.5, "salesPercentage": 3.9, "isTail": False },

    # Mid-tier products
    { "id": 11, "sku": "PC-002", "name": "Toothpaste 150g", "category": "Personal Care", "price": 4.99, "currentShelfSpace": 1.0, "salesPercentage": 3.6, "isTail": False },
    { "id": 12, "sku": "GR-006", "name": "Pasta 500g", "category": "Groceries", "price": 2.99, "currentShelfSpace": 1.5, "salesPercentage": 3.3, "isTail": False },
    { "id": 13, "sku": "BV-002", "name": "Orange Juice 1L", "category": "Beverages", "price": 4.99, "currentShelfSpace": 2.0, "salesPercentage": 3.0, "isTail": False },
    { "id": 14, "sku": "SN-002", "name": "Cookies 300g", "category": "Snacks", "price": 4.49, "currentShelfSpace": 1.8, "salesPercentage": 2.8, "isTail": False },
    { "id": 15, "sku": "HH-003", "name": "Toilet Paper 12-pack", "category": "Household", "price": 12.99, "currentShelfSpace": 2.5, "salesPercentage": 2.5, "isTail": False },

    # Tail products (bottom 80% contribution)
    { "id": 16, "sku": "PC-003", "name": "Hair Gel 200ml", "category": "Personal Care", "price": 7.99, "currentShelfSpace": 0.8, "salesPercentage": 1.2, "isTail": True },
    { "id": 17, "sku": "GR-007", "name": "Instant Noodles 5-pack", "category": "Groceries", "price": 5.99, "currentShelfSpace": 1.2, "salesPercentage": 1.0, "isTail": True },
    { "id": 18, "sku": "SN-003", "name": "Chocolate Bar 100g", "category": "Snacks", "price": 2.49, "currentShelfSpace": 1.5, "salesPercentage": 0.9, "isTail": True },
    { "id": 19, "sku": "BV-003", "name": "Energy Drink 250ml", "category": "Beverages", "price": 2.99, "currentShelfSpace": 1.8, "salesPercentage": 0.8, "isTail": True },
    { "id": 20, "sku": "HH-004", "name": "Air Freshener 300ml", "category": "Household", "price": 6.99, "currentShelfSpace": 0.6, "salesPercentage": 0.7, "isTail": True },
    { "id": 21, "sku": "PC-004", "name": "Body Lotion 250ml", "category": "Personal Care", "price": 9.99, "currentShelfSpace": 0.7, "salesPercentage": 0.6, "isTail": True },
    { "id": 22, "sku": "GR-008", "name": "Canned Beans 400g", "category": "Groceries", "price": 1.99, "currentShelfSpace": 1.0, "salesPercentage": 0.5, "isTail": True },
    { "id": 23, "sku": "SN-004", "name": "Protein Bar 60g", "category": "Snacks", "price": 3.99, "currentShelfSpace": 0.5, "salesPercentage": 0.4, "isTail": True },
    { "id": 24, "sku": "BV-004", "name": "Coconut Water 500ml", "category": "Beverages", "price": 3.49, "currentShelfSpace": 0.8, "salesPercentage": 0.3, "isTail": True },
    { "id": 25, "sku": "HH-005", "name": "Glass Cleaner 500ml", "category": "Household", "price": 5.49, "currentShelfSpace": 0.4, "salesPercentage": 0.2, "isTail": True },
]

FLOOR_PLAN_REGIONS = [
    {"name": "Refrigerator", "coords": [[15, 14], [795, 14], [795, 105], [15, 105]], },
    {"name": "Aisle1",      "coords": [[212, 438], [212, 183], [267, 183], [267, 438]]},
    {"name": "Aisle2",      "coords": [[362, 314], [362, 569], [417, 569], [417, 314]]},
    {"name": "Aisle3",      "coords": [[614, 309], [614, 567], [668, 567], [668, 309]]},
    {"name": "Aisle4",      "coords": [[365, 259], [365, 179], [668, 179], [668, 259]]},
    {"name": "Coffee",      "coords": [[11, 166], [132, 166], [132, 296], [11, 296]]},
    {"name": "ATM",         "coords": [[5, 365], [5, 600], [68, 600], [68, 365]]},
    {"name": "Cash",        "coords": [[179, 597], [328, 597], [328, 667], [179, 667]]},
]

admin_email = "admin@example.com"
admin_password = "admin123"

def hash_password(password: str) -> str:
    return pwd_context.hash(password)

# -------------------------
# SEED FUNCTION
# -------------------------
def seed():
    db = SessionLocal()
    now_dt = datetime.now(timezone.utc)

    try:
        # -------------------------
        # STORE
        # -------------------------
        store = models.Store(
            name="Default Store",
            address="123 Main St",
            city="City",
            state="State",
            country="Country",
            created_at=now_dt,
            updated_at=now_dt
        )
        db.add(store)
        db.flush()  # get store.id without commit

        # -------------------------
        # USER
        # -------------------------
        user = models.User(
            email=admin_email,
            password_hash=hash_password(admin_password),
            full_name="Admin User",
            role="admin",
            is_active=True,
            created_at=now_dt,
            updated_at=now_dt
        )
        db.add(user)

        db.commit()

        # -------------------------
        # CATEGORIES
        # -------------------------
        category_map = {}

        for cat in mockCategories:
            category = models.Category(
                name=cat["name"],
                description=f"{cat['name']} products",
                created_at=now_dt,
                updated_at=now_dt
            )
            db.add(category)
            db.flush()  # get category.id

            category_map[cat["name"]] = category.id

            shelf = models.ShelfSpace(
                store_id=store.id,
                category_id=category.id,
                current_meters=cat["currentSpace"],
                updated_at=now_dt
            )
            db.add(shelf)

        db.commit()

        # -------------------------
        # PRODUCTS
        # -------------------------
        product_ids = []

        for prod in mockProducts:
            product = models.Product(
                sku=prod["sku"],
                name=prod["name"],
                category_id=category_map.get(prod["category"], None),
                price=prod["price"],
                shelf_space_meters=prod["currentShelfSpace"],
                store_id=store.id,
                created_at=now_dt,
                updated_at=now_dt
            )
            db.add(product)
            db.flush()

            product_ids.append(product.id)

        db.commit()

        # -------------------------
        # MONTHS
        # -------------------------
        SEED_MONTHS = [
            (2025, 11),  # November 2025
            (2025, 12),  # December 2025
            (2026, 1),   # January 2026
            (2026, 2)    # February 2026
        ]

        # -------------------------
        # TRAFFIC ZONES
        # -------------------------
        zones = []

        for year, month in SEED_MONTHS:
            for region in FLOOR_PLAN_REGIONS:

                zone = models.TrafficZone(
                    store_id=store.id,
                    zone_name=region["name"],
                    coordinates=str(region["coords"]),
                    traffic_score=round(random.uniform(0, 20), 2),
                    year=year,
                    month=month,
                    created_at=now_dt
                )

                db.add(zone)
                db.flush()  # get zone.id

                zones.append(zone.id)

                # attach products
                for pid in random.sample(product_ids, 3):
                    db.add(models.ZoneProduct(
                        traffic_zone_id=zone.id,
                        product_id=pid
                    ))

        db.commit()

        # -------------------------
        # SALES
        # -------------------------
        products = db.query(models.Product).all()

        for year, month in SEED_MONTHS:

            days_in_month = calendar.monthrange(year, month)[1]

            for product in products:
                for _ in range(random.randint(8, 25)):

                    sale_date = datetime(
                        year,
                        month,
                        random.randint(1, days_in_month),
                        random.randint(0, 23),
                        random.randint(0, 59),
                        tzinfo=timezone.utc
                    )

                    units = random.randint(1, 12)
                    revenue = round(units * product.price, 2)

                    sale = models.Sale(
                        product_id=product.id,
                        store_id=store.id,
                        date=sale_date,
                        units_sold=units,
                        revenue=revenue,
                        created_at=now_dt
                    )

                    db.add(sale)

        db.commit()

        print("Supabase DB seeded successfully!")
        print(f"Admin login: {admin_email} / {admin_password}")

    except Exception as e:
        db.rollback()
        print("Error:", e)

    finally:
        db.close()

if __name__ == "__main__":
    seed()