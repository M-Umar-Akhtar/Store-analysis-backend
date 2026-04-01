from fastapi import APIRouter, UploadFile, File, Depends, HTTPException
from sqlalchemy.orm import Session
import subprocess
from fastapi import BackgroundTasks

from app.db.session import get_db
from app.schemas.store import StoreCreate, StoreRead
from app.services.store_service import create_store, list_stores, get_store
from app.services.traffic import update_store_traffic_scores
#from analytics.main import run_video_analytics
from pathlib import Path

router = APIRouter(prefix="/stores", tags=["stores"])

@router.get("", response_model=list[StoreRead])
def get_stores(db: Session = Depends(get_db)) -> list[StoreRead]:
    stores = list_stores(db)
    return [StoreRead.model_validate(store) for store in stores]

@router.post("", response_model=StoreRead, status_code=201)
def add_store(payload: StoreCreate, db: Session = Depends(get_db)) -> StoreRead:
    store = create_store(
        db,
        name=payload.name,
        address=payload.address,
        city=payload.city,
        state=payload.state,
        country=payload.country,
    )
    return StoreRead.model_validate(store)

@router.post("/upload_video/{store_id}")
def upload_store_video(store_id: int, file: UploadFile = File(...), db: Session = Depends(get_db)):
    # store = get_store(db,store_id)
    # if not store:
    #     raise HTTPException(status_code=404, detail="Store not found")
    # BASE_DIR = Path(__file__).resolve().parent.parent.parent
    # DATA_DIR = BASE_DIR / "data" / "videos"
    # DATA_DIR.mkdir(parents=True, exist_ok=True)
    # video_path = DATA_DIR / f"store_{store_id}_{file.filename}"
    # video_path = str(video_path)
    # floor_path = BASE_DIR / "data" / "floor_plan" / "floor_plan_store_1.png"
    # floor_path = str(floor_path)
    # with open(video_path, "wb") as f:
    #     f.write(file.file.read())

    #heatmap_img_path, traffic_scores = run_video_analytics(video_path, floor_path, store_id)
    # store.heatmap_img = heatmap_img_path
    # db.commit()

    # update_store_traffic_scores(db, store_id, traffic_scores)

    return {"message": "Video analysis disabled"}
