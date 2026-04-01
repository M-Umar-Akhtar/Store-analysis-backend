# app/api/zone_product.py
import calendar

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from datetime import datetime
from app.models import TrafficZone
from app.db.session import get_db
from app.services.zone_products_service import zone_product_analysis

router = APIRouter(prefix="/zone_products", tags=["zone_products"])
@router.get("", response_model=list[dict])
def get_zone_product_analysis(
    store_id: int,
    zone_ids: str,
    db: Session = Depends(get_db)
):
    """
    Get product analysis for products in the specified zones.
    Optional: filter by month (YYYY-MM)
    """
    print(zone_ids)
    zone_ids_list = [int(z) for z in zone_ids.split(",") if z.strip().isdigit()]

    date_start = date_end = None
    # Get month/year from the first zone
    first_zone = db.query(TrafficZone).filter(TrafficZone.id == zone_ids_list[0]).first()
    if not first_zone:
        return []
    year = first_zone.year
    mon = first_zone.month
    last_day = calendar.monthrange(year, mon)[1]
    date_start = datetime(year, mon, 1)
    date_end = datetime(year, mon, last_day)  # can use monthrange to get last day

    data = zone_product_analysis(
        db=db,
        store_id=store_id,
        zone_ids=zone_ids_list,
        date_start=date_start,
        date_end=date_end
    )

    return data