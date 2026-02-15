import json
import logging
from typing import Dict, Any, List, Optional
from anthropic import Anthropic
from app.config import get_settings
from app.utils.observability import TracingContext

settings = get_settings()
logger = logging.getLogger(__name__)


class AIAnalysisService:
    """Service for AI-powered log analysis using Claude"""
    
    def __init__(self):
        self.client = Anthropic()
        self.model = settings.CLAUDE_MODEL
    
    async def analyze_log(
        self,
        log_message: str,
        service_name: str,
        context_logs: Optional[List[str]] = None,
        tracing: Optional[TracingContext] = None,
    ) -> Dict[str, Any]:
        """Analyze a single log using Claude"""
        
        if tracing:
            span = tracing.create_span("ai_analyze_log", {"service": service_name})
        
        try:
            # Build context from related logs
            context_str = ""
            if context_logs:
                context_str = "Recent related logs:\n" + "\n".join(context_logs) + "\n\n"
            
            prompt = f"""You are an expert DevOps engineer and system reliability engineer. 
Analyze the following log message and provide insights.

{context_str}
Current log: {log_message}

Service: {service_name}

Please provide your analysis in JSON format with the following fields:
1. summary: A brief 1-2 line summary of what happened
2. root_cause: The likely root cause (be specific)
3. suggested_fix: Specific actionable steps to resolve
4. severity: low, medium, high, or critical
5. confidence_score: Your confidence in this analysis (0.0 to 1.0)

Return ONLY valid JSON, no markdown formatting."""

            message = self.client.messages.create(
                model=self.model,
                max_tokens=1024,
                messages=[
                    {"role": "user", "content": prompt}
                ]
            )
            
            # Parse response
            response_text = message.content[0].text
            analysis = json.loads(response_text)
            
            if tracing:
                analysis_span = tracing.create_span("parse_analysis")
                tracing.end_span("parse_analysis")
                analysis["trace_id"] = tracing.trace_id
            
            return analysis
            
        except Exception as e:
            logger.error(f"Error analyzing log: {e}")
            if tracing:
                tracing.end_span("ai_analyze_log")
            raise
        finally:
            if tracing:
                tracing.end_span("ai_analyze_log")
    
    async def chat_with_logs(
        self,
        user_message: str,
        relevant_logs: List[str],
        conversation_history: Optional[List[Dict]] = None,
        tracing: Optional[TracingContext] = None,
    ) -> Dict[str, Any]:
        """Chat with user about logs using Claude"""
        
        if tracing:
            span = tracing.create_span("ai_chat")
        
        try:
            logs_context = "\n".join(relevant_logs) if relevant_logs else "No logs available"
            
            system_prompt = """You are an expert DevOps and site reliability engineer assistant. 
You help developers debug production issues by analyzing logs, metrics, and error messages.

Your approach:
1. Ask clarifying questions if needed
2. Analyze provided logs for patterns
3. Suggest root causes and debugging steps
4. Be concise and actionable

Current available logs:
{logs_context}""".format(logs_context=logs_context)
            
            # Build conversation messages
            messages = conversation_history or []
            messages.append({"role": "user", "content": user_message})
            
            response = self.client.messages.create(
                model=self.model,
                max_tokens=2048,
                system=system_prompt,
                messages=messages
            )
            
            assistant_message = response.content[0].text
            
            result = {
                "response": assistant_message,
                "input_tokens": response.usage.input_tokens,
                "output_tokens": response.usage.output_tokens,
                "model": self.model,
            }
            
            if tracing:
                tracing.end_span("ai_chat")
                result["trace_id"] = tracing.trace_id
            
            return result
            
        except Exception as e:
            logger.error(f"Error in chat: {e}")
            if tracing:
                tracing.end_span("ai_chat")
            raise


async def get_ai_service() -> AIAnalysisService:
    """Dependency to get AI service"""
    return AIAnalysisService()
