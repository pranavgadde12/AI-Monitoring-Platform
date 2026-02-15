from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from datetime import datetime, timedelta
from typing import List
from app.database import get_db
from app.models.models import Log, AIAnalysis, Incident
from app.schemas.schemas import LogCreate, LogResponse, AIAnalysisResponse
from app.services.ai_service import AIAnalysisService
from app.utils.observability import TracingContext
import logging

router = APIRouter(prefix="/api/logs", tags=["logs"])
logger = logging.getLogger(__name__)


@router.post("/ingest", response_model=LogResponse)
async def ingest_log(
    log: LogCreate,
    db: Session = Depends(get_db),
):
    """Ingest a new log"""
    
    tracing = TracingContext()
    
    # Create log entry
    db_log = Log(
        service_name=log.service_name,
        level=log.level,
        message=log.message,
        trace_id=log.trace_id or tracing.trace_id,
        span_id=log.span_id or tracing.span_id,
        extra_metadata=log.extra_metadata,
    )
    
    db.add(db_log)
    db.commit()
    db.refresh(db_log)
    
    # Trigger AI analysis for errors
    if log.level in ["ERROR", "CRITICAL"]:
        try:
            ai_service = AIAnalysisService()
            analysis = await ai_service.analyze_log(
                log_message=log.message,
                service_name=log.service_name,
                tracing=tracing,
            )
            
            # Store analysis
            db_analysis = AIAnalysis(
                log_id=db_log.id,
                summary=analysis.get("summary", ""),
                root_cause=analysis.get("root_cause", ""),
                suggested_fix=analysis.get("suggested_fix", ""),
                confidence_score=analysis.get("confidence_score", 0.5),
            )
            db.add(db_analysis)
            
            # Check for incidents
            severity = analysis.get("severity", "low")
            if severity in ["high", "critical"]:
                incident = Incident(
                    service_name=log.service_name,
                    incident_type="error",
                    severity=severity,
                    description=analysis.get("summary", log.message),
                )
                db.add(incident)
            
            db.commit()
        except Exception as e:
            logger.error(f"Error analyzing log: {e}")
    
    return db_log


@router.get("/", response_model=List[LogResponse])
async def get_logs(
    service_name: str = Query(None),
    level: str = Query(None),
    limit: int = Query(100, le=1000),
    offset: int = Query(0),
    db: Session = Depends(get_db),
):
    """Retrieve logs with optional filtering"""
    
    query = db.query(Log)
    
    if service_name:
        query = query.filter(Log.service_name == service_name)
    if level:
        query = query.filter(Log.level == level)
    
    logs = query.order_by(Log.timestamp.desc()).offset(offset).limit(limit).all()
    return logs


@router.get("/{log_id}", response_model=LogResponse)
async def get_log(log_id: int, db: Session = Depends(get_db)):
    """Get a single log with analysis"""
    
    log = db.query(Log).filter(Log.id == log_id).first()
    if not log:
        raise HTTPException(status_code=404, detail="Log not found")
    
    return log


@router.get("/{log_id}/analysis", response_model=AIAnalysisResponse)
async def get_log_analysis(log_id: int, db: Session = Depends(get_db)):
    """Get AI analysis for a log"""
    
    analysis = db.query(AIAnalysis).filter(AIAnalysis.log_id == log_id).first()
    if not analysis:
        raise HTTPException(status_code=404, detail="Analysis not found")
    
    return analysis


@router.get("/stats/summary")
async def get_log_stats(
    hours: int = Query(24),
    db: Session = Depends(get_db),
):
    """Get log statistics"""
    
    since = datetime.utcnow() - timedelta(hours=hours)
    
    total_logs = db.query(Log).filter(Log.timestamp >= since).count()
    error_logs = db.query(Log).filter(
        (Log.timestamp >= since) & (Log.level.in_(["ERROR", "CRITICAL"]))
    ).count()
    
    services = (
        db.query(Log.service_name)
        .filter(Log.timestamp >= since)
        .distinct()
        .count()
    )
    
    return {
        "total_logs": total_logs,
        "error_count": error_logs,
        "error_rate": error_logs / total_logs if total_logs > 0 else 0,
        "services": services,
        "time_range_hours": hours,
    }
