from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
import json
from app.db.session import get_db
from app.models.traffic_zone import TrafficZone
from app.schemas.traffic_zone import TrafficZoneCreate, TrafficZoneRead

router = APIRouter(prefix="/traffic", tags=["traffic"])


@router.get("", response_model=list[TrafficZoneRead])
def get_traffic_zones(
    store_id: int | None = Query(default=None),
    year: int | None = Query(default=None, ge=2000, le=2100),
    month: int | None = Query(default=None, ge=1, le=12),
    db: Session = Depends(get_db)
) -> list[TrafficZoneRead]:
    """
    Get traffic zones optionally filtered by store, year, and month.
    """
    query = db.query(TrafficZone)

    if store_id is not None:
        query = query.filter(TrafficZone.store_id == store_id)
    if year is not None:
        query = query.filter(TrafficZone.year == year)
    if month is not None:
        query = query.filter(TrafficZone.month == month)

    zones = query.all()
    def safe_zone(zone):
        if isinstance(zone.coordinates, str):
            zone.coordinates = json.loads(zone.coordinates)
        return zone

    return [TrafficZoneRead.model_validate(safe_zone(zone)) for zone in zones]


@router.post("", response_model=TrafficZoneRead, status_code=201)
def add_traffic_zone(payload: TrafficZoneCreate, db: Session = Depends(get_db)) -> TrafficZoneRead:
    """
    Add a new traffic zone.
    """
    zone = TrafficZone(
        store_id=payload.store_id,
        zone_name=payload.zone_name,
        coordinates=payload.coordinates,
        traffic_score=payload.traffic_score,
        year=getattr(payload, "year", None),
        month=getattr(payload, "month", None)
    )
    db.add(zone)
    db.commit()
    db.refresh(zone)
    return TrafficZoneRead.model_validate(zone)
