from pydantic import BaseModel, Field
from typing import List, Optional, Dict
from datetime import datetime


class BaseResponse(BaseModel):
    agent: str
    status: str
    timestamp: datetime = Field(default_factory=datetime.now)
    error: Optional[str] = None


class OptimizedSection(BaseModel):
    original: str
    optimized: str
    changes: List[str]


class OptimizationReport(BaseModel):
    changes_count: int
    keyword_coverage: float
    ats_score: int
    improved_dimensions: List[str]


class ResumeVersions(BaseModel):
    ats_friendly: Optional[str] = None
    visual_optimized: Optional[str] = None
    short_version: Optional[str] = None


class OptimizedResume(BaseModel):
    summary: str
    experience: List[OptimizedSection] = []
    education: Optional[str] = None
    skills: Optional[str] = None


class ResumeOptimizationInput(BaseModel):
    resume_text: str
    target_position: Optional[Dict] = None
    capability_mapping: Optional[Dict] = None


class ResumeOptimizationOutput(BaseResponse):
    agent: str = "resume_optimization_agent"
    data: Optional[Dict] = None

    class Config:
        json_schema_extra = {
            "example": {
                "agent": "resume_optimization_agent",
                "status": "success",
                "data": {
                    "optimized_resume": {
                        "summary": "985硕士，C++/Go技术栈，3段大厂实习经历，主导过日活千万级系统开发",
                        "experience": [
                            {
                                "original": "负责后端系统开发",
                                "optimized": "主导设计并实现日处理2000万请求的高并发后端系统，通过微服务拆分和缓存优化，将响应时间降低60%",
                                "changes": [
                                    "增加量化指标（2000万请求）",
                                    "突出技术决策能力（微服务拆分）",
                                    "强调可衡量的成果（响应时间降低60%）"
                                ]
                            }
                        ]
                    },
                    "optimization_report": {
                        "changes_count": 12,
                        "keyword_coverage": 0.92,
                        "ats_score": 85,
                        "improved_dimensions": [
                            "价值导向表达",
                            "量化指标呈现",
                            "关键词匹配度"
                        ]
                    },
                    "versions": {
                        "ats_friendly": "resume_ats_v2.pdf",
                        "visual_optimized": "resume_visual_v2.pdf"
                    }
                }
            }
        }
