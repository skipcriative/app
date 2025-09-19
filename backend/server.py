from fastapi import FastAPI, APIRouter, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from dotenv import load_dotenv
from motor.motor_asyncio import AsyncIOMotorClient
import os
import logging
from pathlib import Path
from typing import Optional

from models.situation import SituationRequest, SituationResponse, HistoryResponse
from services.situation_service import SituationService

ROOT_DIR = Path(__file__).parent
load_dotenv(ROOT_DIR / '.env')

# MongoDB connection
mongo_url = os.environ['MONGO_URL']
client = AsyncIOMotorClient(mongo_url)
db = client[os.environ['DB_NAME']]

# Create the main app
app = FastAPI(title="Poliglota das Corporações API")

# Create a router with the /api prefix
api_router = APIRouter(prefix="/api")

# Initialize services
situation_service = SituationService(db)

# Add your routes to the router
@api_router.get("/")
async def root():
    return {"message": "Poliglota das Corporações API is running"}

@api_router.post("/situations/generate", response_model=SituationResponse)
async def generate_responses(request: SituationRequest):
    """Generate corporate responses for a workplace situation"""
    try:
        if not request.situation or len(request.situation.strip()) < 5:
            raise HTTPException(
                status_code=400, 
                detail="Situação deve ter pelo menos 5 caracteres"
            )
        
        response = await situation_service.generate_responses(request)
        return response
        
    except HTTPException:
        raise
    except Exception as e:
        logging.error(f"Error in generate_responses: {str(e)}")
        raise HTTPException(
            status_code=500, 
            detail="Erro interno do servidor"
        )

@api_router.get("/situations/history", response_model=HistoryResponse)
async def get_history(
    user_id: Optional[str] = Query(None, description="ID do usuário para filtrar histórico"),
    limit: int = Query(20, ge=1, le=100, description="Número máximo de situações a retornar")
):
    """Get situation history"""
    try:
        history = await situation_service.get_history(user_id=user_id, limit=limit)
        return history
        
    except Exception as e:
        logging.error(f"Error in get_history: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail="Erro ao recuperar histórico"
        )

@api_router.get("/health")
async def health_check():
    """Health check endpoint"""
    try:
        # Test database connection
        await db.command("ping")
        return {
            "status": "healthy",
            "database": "connected",
            "timestamp": "2024-01-01T00:00:00"
        }
    except Exception as e:
        logging.error(f"Health check failed: {str(e)}")
        raise HTTPException(
            status_code=503,
            detail="Service unavailable"
        )

# Include the router in the main app
app.include_router(api_router)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_credentials=True,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

@app.on_event("startup")
async def startup_event():
    logger.info("Starting Poliglota das Corporações API")
    
    # Create indexes for better performance
    try:
        await db.situations.create_index("created_at")
        await db.situations.create_index("user_id")
        logger.info("Database indexes created successfully")
    except Exception as e:
        logger.error(f"Error creating indexes: {str(e)}")

@app.on_event("shutdown")
async def shutdown_event():
    logger.info("Shutting down Poliglota das Corporações API")
    client.close()