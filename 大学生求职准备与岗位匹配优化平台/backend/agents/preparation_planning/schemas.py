from pydantic import BaseModel, Field
from typing import List, Optional, Dict
from datetime import datetime


class BaseResponse(BaseModel):
    agent: str
    status: str
    timestamp: datetime = Field(default_factory=datetime.now)
    error: Optional[str] = None


class WeekPlan(BaseModel):
    focus: str
    tasks: List[str]
    estimated_hours: int


class ResourceRecommendation(BaseModel):
    skill: str
    resources: List[str]


class DailyRoutine(BaseModel):
    morning: str
    afternoon: str
    evening: str


class Milestones(BaseModel):
    resume_optimized: str
    mock_interview_ready: str
    first_real_interview: str


class PreparationTimeline(BaseModel):
    week_1: Optional[WeekPlan] = None
    week_2: Optional[WeekPlan] = None
    week_3: Optional[WeekPlan] = None
    week_4: Optional[WeekPlan] = None


class PreparationPlanningInput(BaseModel):
    capability_mapping: Dict
    target_positions: List[Dict]
    timeline: Optional[int] = 14
    daily_available_hours: Optional[int] = 4


class PreparationPlanningOutput(BaseResponse):
    agent: str = "preparation_planning_agent"
    data: Optional[Dict] = None

    class Config:
        json_schema_extra = {
            "example": {
                "agent": "preparation_planning_agent",
                "status": "success",
                "data": {
                    "preparation_timeline": {
                        "week_1": {
                            "focus": "技术基础巩固",
                            "tasks": [
                                "复习操作系统和网络基础",
                                "完成2道系统设计练习",
                                "优化简历项目描述"
                            ],
                            "estimated_hours": 15
                        },
                        "week_2": {
                            "focus": "项目深度准备",
                            "tasks": [
                                "准备项目高频问题清单",
                                "练习STAR法则回答",
                                "补充分布式系统知识"
                            ],
                            "estimated_hours": 12
                        }
                    },
                    "resource_recommendations": [
                        {
                            "skill": "分布式系统",
                            "resources": [
                                "《Designing Data-Intensive Applications》",
                                "MIT 6.824 分布式系统课程",
                                "Kafka官方文档"
                            ]
                        }
                    ],
                    "daily_routine": {
                        "morning": "算法练习（LeetCode 2题）",
                        "afternoon": "项目深度准备",
                        "evening": "岗位研究和公司调研"
                    },
                    "milestones": {
                        "resume_optimized": "3天后",
                        "mock_interview_ready": "7天后",
                        "first_real_interview": "14天后"
                    }
                }
            }
        }
