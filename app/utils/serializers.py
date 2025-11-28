from typing import Any, Dict, List
from datetime import datetime

def serialize_datetime(dt: datetime) -> str:
    """Serialize datetime to ISO format string"""
    if dt is None:
        return None
    return dt.isoformat()

def serialize_model(model: Any) -> Dict:
    """Serialize SQLAlchemy model to dictionary"""
    if hasattr(model, 'to_dict'):
        return model.to_dict()
    
    # Fallback serialization
    result = {}
    for column in model.__table__.columns:
        value = getattr(model, column.name)
        if isinstance(value, datetime):
            value = serialize_datetime(value)
        result[column.name] = value
    return result

def serialize_list(models: List[Any]) -> List[Dict]:
    """Serialize list of models"""
    return [serialize_model(model) for model in models]

