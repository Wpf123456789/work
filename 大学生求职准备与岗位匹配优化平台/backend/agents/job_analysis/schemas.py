from pydantic import BaseModel, Field
from typing import List, Optional, Dict
from datetime import datetime


class BaseResponse(BaseModel):
    agent: str
    status: str
    timestamp: datetime = Field(default_factory=datetime.now)
    error: Optional[str] = None


class Requirement(BaseModel):
    skill: str
    importance: str
    evidence: str


class AbilityWeights(BaseModel):
    technical_depth: float
    practical_experience: float
    communication: float
    leadership: float


class JobAnalysisInput(BaseModel):
    jd_text: str
    company_info: Optional[str] = None
    source_url: Optional[str] = None


class JobAnalysisOutput(BaseResponse):
    agent: str = "job_analysis_agent"
    data: Optional[Dict] = None

    class Config:
        json_schema_extra = {
            "example": {
                "agent": "job_analysis_agent",
                "status": "success",
                "data": {
                    "company": "字节跳动",
                    "position": "后端开发工程师",
                    "location": "北京",
                    "salary_range": "25k-45k",
                    "core_requirements": [
                        {
                            "skill": "分布式系统设计",
                            "importance": "high",
                            "evidence": "具备高并发系统设计与实现经验"
                        }
                    ],
                    "preferred_qualities": ["良好的代码风格", "团队协作能力"],
                    "ability_dimension": {
                        "technical_depth": 0.85,
                        "practical_experience": 0.7,
                        "communication": 0.4,
                        "leadership": 0.3
                    },
                    "interview_focus": ["项目经历中的技术难点", "系统设计能力"]
                }
            }
        }
