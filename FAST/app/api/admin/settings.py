from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.db.session import get_db
from app.models.settings import SystemConfig


router = APIRouter()
@router.get("/")
def get_all_settings(db: Session = Depends(get_db)):
    return db.query(SystemConfig).all()

@router.post("/{key}")
def update_setting(key: str, value: float, db: Session = Depends(get_db)):
    config = db.query(SystemConfig).filter(SystemConfig.key == key).first()
    if config:
        config.value = value
    else:
        config = SystemConfig(key=key, value=value)
        db.add(config)
    db.commit()
    return {"message": f"Setting {key} updated."}