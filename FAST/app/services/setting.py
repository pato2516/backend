from app.models.settings import SystemConfig
from app.db.session import Session


def get_system_value(db: Session, key: str):
    setting = db.query(SystemConfig).filter(SystemConfig.key == key).first()
    return setting.value if setting else 0.0 # Default fallback