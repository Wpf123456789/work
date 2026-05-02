from pydantic import BaseModel, Field
from typing import List, Optional, Dict
from datetime import datetime


class BaseResponse(BaseModel):
    agent: str
    status: str
    timestamp: datetime = Field(default_factory=datetime.now)
    error: Optional[str] = None


class Education(BaseModel):
    school: str
    degree: str
    major: str
    duration: str
    gpa: Optional[float] = None
    honors: List[str] = []


class Experience(BaseModel):
    type: str
    title: str
    organization: str
    duration: str
    role: Optional[str] = None
    description: str
    achievements: List[str] = []
    technologies: List[str] = []


class Project(BaseModel):
    title: str
    duration: str
    role: str
    description: str
    achievements: List[str] = []
    technologies: List[str] = []


class SkillSet(BaseModel):
    programming_languages: List[str] = []
    frameworks: List[str] = []
    databases: List[str] = []
    tools: List[str] = []
    other_skills: List[str] = []


class StructuredResume(BaseModel):
    summary: str
    experience: List[Experience] = []
    education: List[Education] = []
    skills: SkillSet
    projects: List[Project] = []


class CapabilityEvidence(BaseModel):
    technical_depth: List[str] = []
    problem_solving: List[str] = []
    project_management: List[str] = []
    communication: List[str] = []


class ExperienceExtractionInput(BaseModel):
    resume_text: str
    education_info: Optional[str] = None
    timeline_info: Optional[str] = None


class ExperienceExtractionOutput(BaseResponse):
    agent: str = "experience_extraction_agent"
    data: Optional[Dict] = None

    class Config:
        json_schema_extra = {
            "example": {
                "agent": "experience_extraction_agent",
                "status": "success",
                "data": {
                    "basic_info": {
                        "name": "张三",
                        "education": "XX大学 计算机科学 硕士 2022-2025",
                        "skills": ["Python", "Java", "MySQL", "Redis"]
                    },
                    "structured_experiences": [
                        {
                            "type": "project",
                            "title": "校园二手交易平台",
                            "duration": "3个月",
                            "role": "技术负责人",
                            "description": "独立完成平台后端开发",
                            "key_achievements": ["日均2000+订单", "性能提升40%"],
                            "technical_details": ["Spring Boot", "MySQL", "Redis"]
                        }
                    ],
                    "quantifiable_metrics": ["日均订单：2000+", "性能提升：40%"],
                    "skill_matrix": {
                        "programming_languages": ["Python:熟练", "Java:熟练"],
                        "frameworks": ["Spring Boot", "Django"],
                        "databases": ["MySQL", "Redis"]
                    }
                }
            }
        }
