from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from datetime import datetime, timedelta
from typing import List
from app.database import get_db
from app.models.models import Metric, Log
from app.schemas.schemas import MetricCreate, MetricResponse

router = APIRouter(prefix="/api/metrics", tags=["metrics"])


@router.post("/", response_model=MetricResponse)
async def create_metric(metric: MetricCreate, db: Session = Depends(get_db)):
    """Record a metric"""
    
    db_metric = Metric(
        service_name=metric.service_name,
        metric_type=metric.metric_type,
        value=metric.value,
        unit=metric.unit,
    )
    
    db.add(db_metric)
    db.commit()
    db.refresh(db_metric)
    
    return db_metric


@router.get("/", response_model=List[MetricResponse])
async def get_metrics(
    service_name: str = Query(None),
    metric_type: str = Query(None),
    hours: int = Query(24),
    db: Session = Depends(get_db),
):
    """Retrieve metrics"""
    
    since = datetime.utcnow() - timedelta(hours=hours)
    query = db.query(Metric).filter(Metric.timestamp >= since)
    
    if service_name:
        query = query.filter(Metric.service_name == service_name)
    if metric_type:
        query = query.filter(Metric.metric_type == metric_type)
    
    metrics = query.order_by(Metric.timestamp).all()
    return metrics


@router.get("/dashboard/overview")
async def get_dashboard_overview(db: Session = Depends(get_db)):
    """Get dashboard overview with key metrics"""
    
    since = datetime.utcnow() - timedelta(hours=24)
    
    # Error rate
    total_logs = db.query(Log).filter(Log.timestamp >= since).count()
    errors = db.query(Log).filter(
        (Log.timestamp >= since) & (Log.level.in_(["ERROR", "CRITICAL"]))
    ).count()
    
    # Get latest metrics by type
    latency = (
        db.query(Metric)
        .filter(
            (Metric.metric_type == "latency") & (Metric.timestamp >= since)
        )
        .order_by(Metric.timestamp.desc())
        .first()
    )
    
    throughput = (
        db.query(Metric)
        .filter(
            (Metric.metric_type == "throughput") & (Metric.timestamp >= since)
        )
        .order_by(Metric.timestamp.desc())
        .first()
    )
    
    # Services count
    services = (
        db.query(Log.service_name)
        .filter(Log.timestamp >= since)
        .distinct()
        .count()
    )
    
    return {
        "error_rate": (errors / total_logs * 100) if total_logs > 0 else 0,
        "total_logs": total_logs,
        "error_count": errors,
        "latency_ms": latency.value if latency else 0,
        "throughput_rps": throughput.value if throughput else 0,
        "active_services": services,
    }


@router.get("/timeseries")
async def get_timeseries(
    metric_type: str = Query(...),
    service_name: str = Query(None),
    hours: int = Query(24),
    db: Session = Depends(get_db),
):
    """Get timeseries data for charting"""
    
    since = datetime.utcnow() - timedelta(hours=hours)
    query = db.query(Metric).filter(
        (Metric.metric_type == metric_type) & (Metric.timestamp >= since)
    )
    
    if service_name:
        query = query.filter(Metric.service_name == service_name)
    
    metrics = query.order_by(Metric.timestamp).all()
    
    # Group by time intervals
    data = [
        {
            "timestamp": m.timestamp.isoformat(),
            "value": m.value,
            "service": m.service_name,
        }
        for m in metrics
    ]
    
    return {"metric_type": metric_type, "data": data}
