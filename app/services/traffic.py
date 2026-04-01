from sqlalchemy.orm import Session
from app.models.traffic_zone import TrafficZone

def update_store_traffic_scores(
    db: Session,
    store_id: int,
    traffic_scores: dict,
    year: int | None = None,
    month: int | None = None
):
    """
    Update traffic zone scores for a store, optionally filtered by year and month.
    traffic_scores example:
    {
        "Aisle1": 3,
        "Cash": 10,
        ...
    }
    """
    query = db.query(TrafficZone).filter(TrafficZone.store_id == store_id)

    if year is not None:
        query = query.filter(TrafficZone.year == year)
    if month is not None:
        query = query.filter(TrafficZone.month == month)

    zones = query.all()
    zone_map = {z.zone_name: z for z in zones}

    for zone_name, score in traffic_scores.items():
        if zone_name in zone_map:
            zone_map[zone_name].traffic_score = score

    db.commit()