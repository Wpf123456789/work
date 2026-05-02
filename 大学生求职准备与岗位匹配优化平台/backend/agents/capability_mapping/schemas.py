from pydantic import BaseModel, Field
from typing import List, Optional, Dict
from datetime import datetime


class BaseResponse(BaseModel):
    agent: str
    status: str
    timestamp: datetime = Field(default_factory=datetime.now)
    error: Optional[str] = None


class CapabilityMatch(BaseModel):
    capability: str
    job_requirement: str
    user_evidence: str
    match_score: float


class CapabilityGap(BaseModel):
    capability: str
    job_requirement: str
    user_evidence: str
    match_score: float
    gap_type: str
    improvement_suggestion: Optional[str] = None


class CapabilityMappingInput(BaseModel):
    job_analysis_result: Dict
    resume_extraction_result: Dict


class CapabilityMappingOutput(BaseResponse):
    agent: str = "capability_mapping_agent"
    data: Optional[Dict] = None

    class Config:
        json_schema_extra = {
            "example": {
                "agent": "capability_mapping_agent",
                "status": "success",
                "data": {
                    "matching_analysis": {
                        "strong_match": [
                            {
                                "capability": "后端开发能力",
                                "job_requirement": "熟练掌握后端开发技术",
                                "user_evidence": "独立完成多个后端项目",
                                "match_score": 0.85
                            }
                        ],
                        "weak_match": [
                            {
                                "capability": "分布式系统",
                                "job_requirement": "有分布式系统开发经验",
                                "user_evidence": "仅在学校课程中接触过",
                                "match_score": 0.35,
                                "improvement_suggestion": "建议补充分布式相关项目经验"
                            }
                        ],
                        "missing": [
                            {
                                "capability": "消息队列",
                                "job_requirement": "熟悉RabbitMQ/Kafka",
                                "gap_type": "skill_gap",
                                "learning_path": "建议学习Kafka并在项目中应用"
                            }
                        ]
                    },
                    "overall_match_score": 0.68,
                    "top_strengths": ["扎实的编程基础", "独立项目经验"],
                    "top_improvements": ["补充分布式系统实战经验", "增加系统设计相关项目"]
                }
            }
        }
