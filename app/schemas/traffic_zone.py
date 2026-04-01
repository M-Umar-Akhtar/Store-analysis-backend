from pydantic import BaseModel, ConfigDict
from typing import List


class TrafficZoneCreate(BaseModel):
    store_id: int
    zone_name: str
    coordinates: List[List[int]]
    traffic_score: float
    year: int
    month: int


class TrafficZoneRead(TrafficZoneCreate):
    model_config = ConfigDict(from_attributes=True)
    id: int