from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from datetime import datetime, timedelta
from typing import List
from app.database import get_db
from app.models.models import Incident
from app.schemas.schemas import IncidentResponse

router = APIRouter(prefix="/api/incidents", tags=["incidents"])


@router.get("/", response_model=List[IncidentResponse])
async def get_incidents(
    resolved: bool = Query(False),
    severity: str = Query(None),
    hours: int = Query(24),
    db: Session = Depends(get_db),
):
    """Get incidents"""
    
    since = datetime.utcnow() - timedelta(hours=hours)
    query = db.query(Incident).filter(Incident.detected_at >= since)
    
    if not resolved:
        query = query.filter(Incident.resolved == False)
    
    if severity:
        query = query.filter(Incident.severity == severity)
    
    incidents = query.order_by(Incident.detected_at.desc()).all()
    return incidents


@router.get("/stats/count")
async def get_incident_count(
    hours: int = Query(24),
    db: Session = Depends(get_db),
):
    """Get incident statistics"""
    
    since = datetime.utcnow() - timedelta(hours=hours)
    
    total = db.query(Incident).filter(Incident.detected_at >= since).count()
    unresolved = db.query(Incident).filter(
        (Incident.detected_at >= since) & (Incident.resolved == False)
    ).count()
    critical = db.query(Incident).filter(
        (Incident.detected_at >= since) & (Incident.severity == "critical")
    ).count()
    
    return {
        "total_incidents": total,
        "unresolved": unresolved,
        "critical": critical,
        "resolved_rate": (total - unresolved) / total if total > 0 else 0,
    }
