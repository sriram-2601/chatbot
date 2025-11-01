"""
Project Samarth - Intelligent Q&A System for Government Data
Main FastAPI application
"""

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Dict, Any, Optional
import logging

from data_fetcher import DataGovFetcher
from query_processor import QueryProcessor
from answer_generator import AnswerGenerator

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(
    title="Project Samarth API",
    description="Intelligent Q&A System over data.gov.in datasets",
    version="1.0.0"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize components
data_fetcher = DataGovFetcher()
query_processor = QueryProcessor()
answer_generator = AnswerGenerator(data_fetcher)


class Question(BaseModel):
    question: str


class Answer(BaseModel):
    answer: str
    sources: List[Dict[str, str]]
    data_points: List[Dict[str, Any]]
    processing_steps: List[str]


@app.get("/")
async def root():
    return {
        "message": "Project Samarth API",
        "status": "active",
        "endpoints": {
            "/ask": "POST - Ask a question",
            "/datasets": "GET - List available datasets",
            "/health": "GET - Health check"
        }
    }


@app.get("/health")
async def health_check():
    return {"status": "healthy", "service": "Project Samarth"}


@app.get("/datasets")
async def list_datasets():
    """List available datasets from data.gov.in"""
    try:
        datasets = await data_fetcher.get_available_datasets()
        return {
            "count": len(datasets),
            "datasets": datasets
        }
    except Exception as e:
        logger.error(f"Error fetching datasets: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/ask", response_model=Answer)
async def ask_question(question: Question):
    """
    Process a natural language question and return an answer with sources
    """
    try:
        logger.info(f"Processing question: {question.question}")
        
        # Step 1: Parse and understand the question
        query_intent = query_processor.parse_question(question.question)
        logger.info(f"Query intent: {query_intent}")
        
        # Step 2: Identify required datasets
        required_datasets = query_processor.identify_datasets(query_intent)
        logger.info(f"Required datasets: {required_datasets}")
        
        # Step 3: Fetch and process data
        answer_data = await answer_generator.generate_answer(
            query_intent, 
            required_datasets
        )
        
        return Answer(**answer_data)
        
    except Exception as e:
        logger.error(f"Error processing question: {str(e)}")
        raise HTTPException(
            status_code=500, 
            detail=f"Error processing question: {str(e)}"
        )


@app.get("/sample-questions")
async def get_sample_questions():
    """Get sample questions that the system can answer"""
    return {
        "sample_questions": [
            "Compare the average annual rainfall in Maharashtra and Karnataka for the last 5 years. List the top 3 most produced crops in each state.",
            "Identify the district in Punjab with the highest production of wheat in the most recent year.",
            "Analyze the production trend of rice in Eastern India over the last decade and correlate with climate data.",
            "What are three data-backed arguments to promote drought-resistant crops over water-intensive crops in Maharashtra?"
        ]
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
