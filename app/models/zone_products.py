from sqlalchemy import Column,ForeignKey, Integer

from app.db.base import Base

class ZoneProduct(Base):
    __tablename__ = "zone_products"

    id = Column(Integer, primary_key=True)

    traffic_zone_id = Column(
        Integer,
        ForeignKey("traffic_zones.id", ondelete="CASCADE"),
        nullable=False
    )

    product_id = Column(
        Integer,
        ForeignKey("products.id", ondelete="CASCADE"),
        nullable=False
    )