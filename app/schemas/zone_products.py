from pydantic import BaseModel, ConfigDict

class ZoneProductCreate(BaseModel):
    traffic_zone_id: int
    product_id: int

class ZoneProductRead(ZoneProductCreate):
    model_config = ConfigDict(from_attributes=True)
    id: int