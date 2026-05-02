from pydantic import BaseModel, Field
from typing import List, Optional, Dict
from datetime import datetime


class BaseResponse(BaseModel):
    agent: str
    status: str
    timestamp: datetime = Field(default_factory=datetime.now)
    error: Optional[str] = None


class TechnicalQuestion(BaseModel):
    question: str
    difficulty: str
    follow_ups: List[str] = []
    good_answer_framework: str


class BehavioralQuestion(BaseModel):
    question: str
    related_skill: str
    answer_guidance: str


class SystemDesignQuestion(BaseModel):
    question: str
    difficulty: str
    hints: List[str] = []


class QuestionBank(BaseModel):
    technical: List[TechnicalQuestion] = []
    behavioral: List[BehavioralQuestion] = []
    system_design: List[SystemDesignQuestion] = []


class InterviewSimulation(BaseModel):
    estimated_duration: str
    question_count: int
    coverage: List[str]


class MockInterviewInput(BaseModel):
    target_position: Dict
    resume_extraction: Dict
    capability_mapping: Optional[Dict] = None
    difficulty_preference: Optional[str] = "medium"


class MockInterviewOutput(BaseResponse):
    agent: str = "mock_interview_agent"
    data: Optional[Dict] = None

    class Config:
        json_schema_extra = {
            "example": {
                "agent": "mock_interview_agent",
                "status": "success",
                "data": {
                    "question_bank": {
                        "technical": [
                            {
                                "question": "在你的二手交易平台项目中，如何解决高并发下的库存超卖问题？",
                                "difficulty": "medium",
                                "follow_ups": [
                                    "除了你提到的方案，还有哪些可能的解决方案？",
                                    "如何测试你的解决方案的正确性？"
                                ],
                                "good_answer_framework": "STAR格式"
                            }
                        ],
                        "behavioral": [
                            {
                                "question": "描述一次你在项目中遇到的技术难点",
                                "related_skill": "problem_solving",
                                "answer_guidance": "选择有挑战性的案例"
                            }
                        ],
                        "system_design": [
                            {
                                "question": "如果要设计一个支持10万并发用户的即时通讯系统",
                                "difficulty": "hard",
                                "hints": ["消息存储", "实时推送"]
                            }
                        ]
                    },
                    "interview_simulation": {
                        "estimated_duration": "45分钟",
                        "question_count": 8,
                        "coverage": ["项目经历", "技术深度", "系统设计"]
                    }
                }
            }
        }
