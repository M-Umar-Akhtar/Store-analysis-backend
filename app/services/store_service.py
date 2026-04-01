from sqlalchemy.orm import Session

from app.models.store import Store


def list_stores(db: Session) -> list[Store]:
    return db.query(Store).order_by(Store.name.asc()).all()

def get_store(db, store_id: int):
    return db.query(Store).filter(Store.id == store_id).first()

def create_store(
    db: Session,
    name: str,
    address: str | None = None,
    city: str | None = None,
    state: str | None = None,
    country: str | None = None,
    floor_plan_img: str | None = None,
    heatmap_img: str | None = None
) -> Store:
    store = Store(
        name=name,
        address=address,
        city=city,
        state=state,
        country=country,
        floor_plan_img=floor_plan_img,
        heatmap_img=heatmap_img
    )
    db.add(store)
    db.commit()
    db.refresh(store)
    return store
