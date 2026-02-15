from pydantic import BaseModel, EmailStr
from datetime import datetime
from typing import Optional, List, Dict, Any


# User schemas
class UserCreate(BaseModel):
    email: EmailStr
    username: str
    password: str


class UserResponse(BaseModel):
    id: int
    email: str
    username: str
    is_active: bool
    is_admin: bool
    created_at: datetime
    
    class Config:
        from_attributes = True


# Log schemas
class LogCreate(BaseModel):
    service_name: str
    level: str  # ERROR, WARN, INFO, DEBUG
    message: str
    trace_id: Optional[str] = None
    span_id: Optional[str] = None
    extra_metadata: Optional[Dict[str, Any]] = None


class LogResponse(BaseModel):
    id: int
    service_name: str
    level: str
    message: str
    trace_id: Optional[str]
    timestamp: datetime
    
    class Config:
        from_attributes = True


# Metric schemas
class MetricCreate(BaseModel):
    service_name: str
    metric_type: str  # latency, error_rate, throughput
    value: float
    unit: str


class MetricResponse(BaseModel):
    id: int
    service_name: str
    metric_type: str
    value: float
    unit: str
    timestamp: datetime
    
    class Config:
        from_attributes = True


# Chat schemas
class ChatMessageCreate(BaseModel):
    conversation_id: str
    content: str
    context_logs: Optional[List[int]] = None  # log IDs for context


class ChatMessageResponse(BaseModel):
    id: int
    conversation_id: str
    role: str
    content: str
    timestamp: datetime
    
    class Config:
        from_attributes = True


# AI Analysis schemas
class AIAnalysisResponse(BaseModel):
    id: int
    summary: str
    root_cause: str
    suggested_fix: str
    confidence_score: float
    
    class Config:
        from_attributes = True


# Incident schemas
class IncidentResponse(BaseModel):
    id: int
    service_name: str
    incident_type: str
    severity: str
    description: str
    detected_at: datetime
    resolved: bool
    
    class Config:
        from_attributes = True


# AI Evaluation feedback
class AIEvaluationFeedback(BaseModel):
    feedback: str  # good, bad, neutral
    user_rating: Optional[int] = None  # 1-5


class AIEvaluationResponse(BaseModel):
    id: int
    prompt_tokens: int
    completion_tokens: int
    total_tokens: int
    response_time_ms: float
    model: str
    feedback: Optional[str]
    user_rating: Optional[int]
    
    class Config:
        from_attributes = True


# Auth schemas
class TokenResponse(BaseModel):
    access_token: str
    token_type: str
    user: UserResponse


class TokenData(BaseModel):
    username: Optional[str] = None
