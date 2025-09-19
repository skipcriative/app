import logging
from typing import List, Optional
from datetime import datetime
from motor.motor_asyncio import AsyncIOMotorDatabase
from models.situation import SituationRequest, SituationResponse, ResponseOption, HistoryResponse
from services.llm_service import LLMService

logger = logging.getLogger(__name__)

class SituationService:
    def __init__(self, db: AsyncIOMotorDatabase):
        self.db = db
        self.llm_service = LLMService()
        
    async def generate_responses(self, request: SituationRequest) -> SituationResponse:
        """Generate corporate responses for a workplace situation"""
        try:
            # Always start with standard responses
            responses = self.llm_service.get_standard_responses()
            
            # Add AI-enhanced responses if requested
            if request.generate_ai_responses:
                ai_responses = await self.llm_service.generate_enhanced_responses(request.situation)
                responses.extend(ai_responses)
            
            # Create situation response
            situation_response = SituationResponse(
                situation=request.situation,
                responses=responses,
                user_id=request.user_id
            )
            
            # Save to database
            await self._save_situation(situation_response)
            
            return situation_response
            
        except Exception as e:
            logger.error(f"Error generating responses: {str(e)}")
            # Fallback to standard responses only
            responses = self.llm_service.get_standard_responses()
            situation_response = SituationResponse(
                situation=request.situation,
                responses=responses,
                user_id=request.user_id
            )
            await self._save_situation(situation_response)
            return situation_response
    
    async def _save_situation(self, situation_response: SituationResponse):
        """Save situation to database"""
        try:
            situation_dict = situation_response.dict()
            await self.db.situations.insert_one(situation_dict)
            logger.info(f"Saved situation {situation_response.situation_id}")
        except Exception as e:
            logger.error(f"Error saving situation: {str(e)}")
    
    async def get_history(self, user_id: Optional[str] = None, limit: int = 20) -> HistoryResponse:
        """Get situation history"""
        try:
            # Build query
            query = {}
            if user_id:
                query["user_id"] = user_id
            
            # Get total count
            total = await self.db.situations.count_documents(query)
            
            # Get situations
            cursor = self.db.situations.find(query).sort("created_at", -1).limit(limit)
            situations_data = await cursor.to_list(length=limit)
            
            # Convert to response objects
            situations = [SituationResponse(**situation) for situation in situations_data]
            
            return HistoryResponse(history=situations, total=total)
            
        except Exception as e:
            logger.error(f"Error getting history: {str(e)}")
            return HistoryResponse(history=[], total=0)