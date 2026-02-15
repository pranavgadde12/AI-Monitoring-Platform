from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List
from app.database import get_db
from app.models.models import ChatMessage, AIEvaluation
from app.schemas.schemas import ChatMessageCreate, ChatMessageResponse, AIEvaluationFeedback
from app.services.ai_service import AIAnalysisService
from app.utils.observability import TracingContext
import time
import logging

router = APIRouter(prefix="/api/chat", tags=["chat"])
logger = logging.getLogger(__name__)


@router.post("/message")
async def send_message(
    message: ChatMessageCreate,
    db: Session = Depends(get_db),
):
    """Send a chat message and get AI response"""
    
    tracing = TracingContext()
    start_time = time.time()
    
    # Store user message
    user_msg = ChatMessage(
        conversation_id=message.conversation_id,
        role="user",
        content=message.content,
    )
    db.add(user_msg)
    db.commit()
    db.refresh(user_msg)
    
    # Get relevant logs for context
    relevant_logs = []
    if message.context_logs:
        logs = db.query(ChatMessage).filter(
            ChatMessage.id.in_(message.context_logs)
        ).all()
        relevant_logs = [log.content for log in logs]
    
    # Get conversation history
    history = (
        db.query(ChatMessage)
        .filter(ChatMessage.conversation_id == message.conversation_id)
        .order_by(ChatMessage.timestamp)
        .all()
    )
    
    conversation = [
        {"role": msg.role, "content": msg.content}
        for msg in history[:-1]  # Exclude the message we just created
    ]
    
    # Get AI response
    ai_service = AIAnalysisService()
    try:
        response = await ai_service.chat_with_logs(
            user_message=message.content,
            relevant_logs=relevant_logs,
            conversation_history=conversation,
            tracing=tracing,
        )
        
        # Store assistant message
        assistant_msg = ChatMessage(
            conversation_id=message.conversation_id,
            role="assistant",
            content=response["response"],
            context_logs=message.context_logs,
        )
        
        # Store evaluation data
        response_time = time.time() - start_time
        evaluation = AIEvaluation(
            chat_message_id=assistant_msg.id,
            prompt_tokens=response.get("input_tokens", 0),
            completion_tokens=response.get("output_tokens", 0),
            total_tokens=response.get("input_tokens", 0) + response.get("output_tokens", 0),
            response_time_ms=response_time * 1000,
            model=response.get("model", "unknown"),
        )
        
        db.add(assistant_msg)
        db.add(evaluation)
        assistant_msg.ai_evaluation_id = evaluation.id
        db.commit()
        db.refresh(assistant_msg)
        
        return {
            "user_message_id": user_msg.id,
            "assistant_message_id": assistant_msg.id,
            "response": response["response"],
            "tokens": {
                "input": response.get("input_tokens", 0),
                "output": response.get("output_tokens", 0),
            },
            "response_time_ms": response_time * 1000,
        }
        
    except Exception as e:
        logger.error(f"Error processing chat: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/conversations/{conversation_id}", response_model=List[ChatMessageResponse])
async def get_conversation(
    conversation_id: str,
    db: Session = Depends(get_db),
):
    """Get all messages in a conversation"""
    
    messages = (
        db.query(ChatMessage)
        .filter(ChatMessage.conversation_id == conversation_id)
        .order_by(ChatMessage.timestamp)
        .all()
    )
    
    return messages


@router.post("/feedback/{message_id}")
async def submit_feedback(
    message_id: int,
    feedback: AIEvaluationFeedback,
    db: Session = Depends(get_db),
):
    """Submit feedback for an AI response"""
    
    msg = db.query(ChatMessage).filter(ChatMessage.id == message_id).first()
    if not msg or not msg.ai_evaluation_id:
        raise HTTPException(status_code=404, detail="Message or evaluation not found")
    
    evaluation = db.query(AIEvaluation).filter(
        AIEvaluation.id == msg.ai_evaluation_id
    ).first()
    
    if evaluation:
        evaluation.feedback = feedback.feedback
        evaluation.user_rating = feedback.user_rating
        db.commit()
    
    return {"status": "feedback recorded"}
