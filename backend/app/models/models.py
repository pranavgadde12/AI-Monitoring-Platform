from sqlalchemy import Column, Integer, String, Text, DateTime, Float, Boolean, ForeignKey, JSON
from sqlalchemy.orm import relationship
from datetime import datetime
from app.database import Base


class User(Base):
    """User model for authentication"""
    __tablename__ = "users"
    
    id = Column(Integer, primary_key=True, index=True)
    email = Column(String, unique=True, index=True)
    username = Column(String, unique=True, index=True)
    hashed_password = Column(String)
    is_active = Column(Boolean, default=True)
    is_admin = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    logs = relationship("Log", back_populates="user")
    chat_messages = relationship("ChatMessage", back_populates="user")


class Log(Base):
    """Log ingestion model"""
    __tablename__ = "logs"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    service_name = Column(String, index=True)
    level = Column(String)  # ERROR, WARN, INFO, DEBUG
    message = Column(Text)
    trace_id = Column(String, index=True, nullable=True)
    span_id = Column(String, nullable=True)
    extra_metadata = Column(JSON, nullable=True)
    timestamp = Column(DateTime, index=True, default=datetime.utcnow)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    user = relationship("User", back_populates="logs")
    ai_analysis = relationship("AIAnalysis", back_populates="log", uselist=False)


class Metric(Base):
    """Metrics data model"""
    __tablename__ = "metrics"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    service_name = Column(String, index=True)
    metric_type = Column(String)  # latency, error_rate, throughput
    value = Column(Float)
    unit = Column(String)  # ms, %, req/s
    timestamp = Column(DateTime, index=True, default=datetime.utcnow)
    created_at = Column(DateTime, default=datetime.utcnow)


class Incident(Base):
    """Detected incidents/anomalies"""
    __tablename__ = "incidents"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    service_name = Column(String)
    incident_type = Column(String)  # error_spike, latency_spike, anomaly
    severity = Column(String)  # low, medium, high, critical
    description = Column(Text)
    detected_at = Column(DateTime, default=datetime.utcnow)
    resolved = Column(Boolean, default=False)
    resolved_at = Column(DateTime, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)


class ChatMessage(Base):
    """Chat conversation history"""
    __tablename__ = "chat_messages"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    conversation_id = Column(String, index=True)
    role = Column(String)  # user, assistant
    content = Column(Text)
    context_logs = Column(JSON, nullable=True)  # relevant logs used for context
    ai_evaluation_id = Column(Integer, ForeignKey("ai_evaluations.id"), nullable=True)
    timestamp = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    user = relationship("User", back_populates="chat_messages")
    ai_evaluation = relationship("AIEvaluation", back_populates="chat_message")


class AIAnalysis(Base):
    """AI analysis results for logs"""
    __tablename__ = "ai_analyses"
    
    id = Column(Integer, primary_key=True, index=True)
    log_id = Column(Integer, ForeignKey("logs.id"))
    summary = Column(Text)
    root_cause = Column(Text)
    suggested_fix = Column(Text)
    confidence_score = Column(Float)  # 0.0 to 1.0
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    log = relationship("Log", back_populates="ai_analysis")


class AIEvaluation(Base):
    """Track LLM performance and quality"""
    __tablename__ = "ai_evaluations"
    
    id = Column(Integer, primary_key=True, index=True)
    chat_message_id = Column(Integer, ForeignKey("chat_messages.id"))
    prompt_tokens = Column(Integer)
    completion_tokens = Column(Integer)
    total_tokens = Column(Integer)
    response_time_ms = Column(Float)
    model = Column(String)
    feedback = Column(String, nullable=True)  # good, bad, neutral
    user_rating = Column(Integer, nullable=True)  # 1-5
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    chat_message = relationship("ChatMessage", back_populates="ai_evaluation")
