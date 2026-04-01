from sqlalchemy.orm import Session
from sqlalchemy import select, func
from datetime import datetime

from app.models import Product, Sale, Category, ZoneProduct

def zone_product_analysis(
    db: Session,
    store_id: int,
    zone_ids: list[int],
    date_start: datetime | None = None,
    date_end: datetime | None = None
) -> list[dict]:
    """
    Get product analysis table for products in the given zone IDs.
    Returns a list of products with classification, sales info, and traffic_zone_id(s).
    """
    if not zone_ids:
        return []

    # Get product IDs for these zones, along with the zone mapping
    zone_product_rows = db.query(ZoneProduct.product_id, ZoneProduct.traffic_zone_id).filter(
        ZoneProduct.traffic_zone_id.in_(zone_ids)
    ).all()

    if not zone_product_rows:
        return []

    # Build a mapping: product_id -> list of zone_ids
    product_to_zones = {}
    for pid, zid in zone_product_rows:
        if pid not in product_to_zones:
            product_to_zones[pid] = []
        product_to_zones[pid].append(zid)

    product_ids = list(product_to_zones.keys())

    # Query sales for only these products
    stmt = (
        select(
            Product.id,
            Product.sku,
            Product.name,
            Category.name.label("category"),
            func.sum(Sale.revenue).label("revenue"),
            func.sum(Sale.units_sold).label("sales_volume"),
        )
        .join(Sale, Sale.product_id == Product.id)
        .join(Category, Category.id == Product.category_id)
        .where(Sale.store_id == store_id)
        .where(Product.id.in_(product_ids))
    )

    if date_start:
        stmt = stmt.where(Sale.date >= date_start)
    if date_end:
        stmt = stmt.where(Sale.date <= date_end)

    stmt = stmt.group_by(Product.id, Category.id)
    rows = db.execute(stmt).all()

    total_revenue = sum(row.revenue or 0 for row in rows)
    if total_revenue == 0:
        # No sales data, just return product list with zero sales
        return [
            {
                "sku": row.sku,
                "product_name": row.name,
                "category": row.category,
                "sales_pct": 0,
                "classification": "tail",
                "sales_volume": 0,
                "traffic_zone_ids": product_to_zones.get(row.id, [])
            }
            for row in rows
        ]

    # Classification logic (core/average/tail)
    sorted_rows = sorted(rows, key=lambda r: r.revenue or 0, reverse=True)
    cumulative = 0.0
    table = []

    for row in sorted_rows:
        revenue = float(row.revenue or 0)
        sales_volume = int(row.sales_volume or 0)
        sales_pct = revenue / total_revenue
        cumulative += sales_pct

        if cumulative <= 0.7:
            classification = "core"
        elif cumulative <= 0.9:
            classification = "average"
        else:
            classification = "tail"

        table.append({
            "sku": row.sku,
            "product_name": row.name,
            "category": row.category,
            "sales_pct": round(sales_pct, 6),
            "classification": classification,
            "sales_volume": sales_volume,
            "traffic_zone_ids": product_to_zones.get(row.id, [])
        })

    return table