from fastapi import FastAPI, HTTPException, Depends, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from pydantic import BaseModel, Field
from typing import Optional, Dict, List
from datetime import datetime
from loguru import logger
import sys

from backend.core.config import get_settings
from backend.agents.main_controller.agent import MainControllerAgent
from backend.agents.job_analysis.agent import JobAnalysisService
from backend.agents.experience_extraction.agent import ExperienceExtractionService
from backend.agents.capability_mapping.agent import CapabilityMappingService
from backend.agents.resume_optimization.agent import ResumeOptimizationService
from backend.agents.mock_interview.agent import MockInterviewService
from backend.agents.preparation_planning.agent import PreparationPlanningService


settings = get_settings()

app = FastAPI(
    title=settings.app_name,
    version=settings.app_version,
    description="大学生求职准备与岗位匹配优化平台 API"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

security = HTTPBearer()


class JobAnalysisRequest(BaseModel):
    jd_text: str
    company_info: Optional[str] = None
    source_url: Optional[str] = None


class ResumeExtractionRequest(BaseModel):
    resume_text: str
    education_info: Optional[str] = None


class CapabilityMappingRequest(BaseModel):
    job_analysis_result: Dict
    resume_extraction_result: Dict


class ResumeOptimizationRequest(BaseModel):
    resume_text: str
    target_position: Optional[Dict] = None
    capability_mapping: Optional[Dict] = None


class MockInterviewRequest(BaseModel):
    target_position: Dict
    resume_extraction: Dict
    capability_mapping: Optional[Dict] = None
    difficulty_preference: Optional[str] = "medium"


class PreparationPlanningRequest(BaseModel):
    capability_mapping: Dict
    target_positions: List[Dict]
    timeline: Optional[int] = 14
    daily_available_hours: Optional[int] = 4


class FullWorkflowRequest(BaseModel):
    jd_text: str
    resume_text: str
    company_info: Optional[str] = None


class MainControllerRequest(BaseModel):
    user_input: str
    jd_text: Optional[str] = None
    resume_text: Optional[str] = None
    company_info: Optional[str] = None
    context: Optional[Dict] = None


class BaseResponse(BaseModel):
    status: str
    message: Optional[str] = None
    data: Optional[Dict] = None
    timestamp: datetime = Field(default_factory=datetime.now)


class HealthCheckResponse(BaseModel):
    status: str
    version: str
    timestamp: datetime


agents = {}


class MockLLMClient:
    async def generate(self, system_prompt: str, user_prompt: str) -> str:
        logger.info("Mock LLM client called")
        return '{"result": "mock_response"}'


def initialize_agents():
    global agents
    logger.info("Initializing agents...")

    llm_client = MockLLMClient()

    agents = {
        "job_analysis": JobAnalysisService(llm_client),
        "experience_extraction": ExperienceExtractionService(llm_client),
        "capability_mapping": CapabilityMappingService(llm_client),
        "resume_optimization": ResumeOptimizationService(llm_client),
        "mock_interview": MockInterviewService(llm_client),
        "preparation_planning": PreparationPlanningService(llm_client),
        "main_controller": MainControllerAgent(agents)
    }

    logger.info("Agents initialized successfully")


@app.get("/", response_model=BaseResponse)
async def root():
    return BaseResponse(
        status="success",
        message=f"欢迎使用 {settings.app_name}",
        data={"version": settings.app_version}
    )


@app.get("/health", response_model=HealthCheckResponse)
async def health_check():
    return HealthCheckResponse(
        status="healthy",
        version=settings.app_version,
        timestamp=datetime.now()
    )


@app.post("/api/v1/job-analysis", response_model=BaseResponse)
async def analyze_job(request: JobAnalysisRequest):
    try:
        result = await agents["job_analysis"].analyze(request.jd_text, request.company_info)
        return BaseResponse(
            status="success",
            data=result
        )
    except Exception as e:
        logger.error(f"Job analysis error: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Job analysis failed: {str(e)}"
        )


@app.post("/api/v1/resume-extraction", response_model=BaseResponse)
async def extract_resume(request: ResumeExtractionRequest):
    try:
        result = await agents["experience_extraction"].extract(
            request.resume_text, request.education_info
        )
        return BaseResponse(
            status="success",
            data=result
        )
    except Exception as e:
        logger.error(f"Resume extraction error: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Resume extraction failed: {str(e)}"
        )


@app.post("/api/v1/capability-mapping", response_model=BaseResponse)
async def map_capabilities(request: CapabilityMappingRequest):
    try:
        result = await agents["capability_mapping"].map_capabilities(
            request.job_analysis_result,
            request.resume_extraction_result
        )
        return BaseResponse(
            status="success",
            data=result
        )
    except Exception as e:
        logger.error(f"Capability mapping error: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Capability mapping failed: {str(e)}"
        )


@app.post("/api/v1/resume-optimization", response_model=BaseResponse)
async def optimize_resume(request: ResumeOptimizationRequest):
    try:
        result = await agents["resume_optimization"].optimize(
            request.resume_text,
            request.target_position,
            request.capability_mapping
        )
        return BaseResponse(
            status="success",
            data=result
        )
    except Exception as e:
        logger.error(f"Resume optimization error: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Resume optimization failed: {str(e)}"
        )


@app.post("/api/v1/mock-interview", response_model=BaseResponse)
async def generate_mock_interview(request: MockInterviewRequest):
    try:
        result = await agents["mock_interview"].generate_questions(
            request.target_position,
            request.resume_extraction,
            request.capability_mapping,
            request.difficulty_preference
        )
        return BaseResponse(
            status="success",
            data=result
        )
    except Exception as e:
        logger.error(f"Mock interview generation error: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Mock interview generation failed: {str(e)}"
        )


@app.post("/api/v1/preparation-planning", response_model=BaseResponse)
async def create_preparation_plan(request: PreparationPlanningRequest):
    try:
        result = await agents["preparation_planning"].create_plan(
            request.capability_mapping,
            request.target_positions,
            request.timeline,
            request.daily_available_hours
        )
        return BaseResponse(
            status="success",
            data=result
        )
    except Exception as e:
        logger.error(f"Preparation planning error: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Preparation planning failed: {str(e)}"
        )


@app.post("/api/v1/full-workflow", response_model=BaseResponse)
async def execute_full_workflow(request: FullWorkflowRequest):
    try:
        if "main_controller" not in agents:
            raise Exception("Main controller not initialized")

        result = await agents["main_controller"].process_request(
            user_input="全面分析",
            jd_text=request.jd_text,
            resume_text=request.resume_text,
            company_info=request.company_info
        )
        return BaseResponse(
            status="success",
            data=result
        )
    except Exception as e:
        logger.error(f"Full workflow error: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Full workflow execution failed: {str(e)}"
        )


@app.post("/api/v1/main-controller", response_model=BaseResponse)
async def process_main_controller(request: MainControllerRequest):
    try:
        if "main_controller" not in agents:
            raise Exception("Main controller not initialized")

        result = await agents["main_controller"].process_request(
            user_input=request.user_input,
            jd_text=request.jd_text,
            resume_text=request.resume_text,
            company_info=request.company_info,
            context=request.context
        )
        return BaseResponse(
            status="success",
            data=result
        )
    except Exception as e:
        logger.error(f"Main controller error: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Main controller processing failed: {str(e)}"
        )


@app.on_event("startup")
async def startup_event():
    logger.add(sys.stderr, format="{time} {level} {message}", filter="my_module", level="INFO")
    initialize_agents()


@app.on_event("shutdown")
async def shutdown_event():
    logger.info("Application shutting down")


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
