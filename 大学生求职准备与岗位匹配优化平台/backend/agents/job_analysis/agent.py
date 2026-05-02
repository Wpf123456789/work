from typing import Dict, List, Optional
from pydantic import BaseModel
from loguru import logger
import re


class JobAnalysisPrompt:
    SYSTEM_PROMPT = """你是一个专业的HR岗位分析师。你的职责是：
1. 深度解析岗位JD，提取关键信息
2. 识别岗位核心能力要求及其重要性权重
3. 分析岗位所属类型（技术/运营/产品/市场等）
4. 生成岗位能力画像

请严格按照以下JSON格式输出：
{
  "company": "公司名称",
  "position": "岗位名称",
  "location": "工作地点",
  "salary_range": "薪资范围（如无可用'面议'）",
  "job_type": "岗位类型",
  "core_requirements": [
    {
      "skill": "技能名称",
      "importance": "high/medium/low",
      "evidence": "从JD中提取的具体证据"
    }
  ],
  "preferred_qualities": ["优先特质列表"],
  "responsibilities": ["主要职责列表"],
  "ability_dimension": {
    "technical_depth": 0.0-1.0,
    "practical_experience": 0.0-1.0,
    "communication": 0.0-1.0,
    "leadership": 0.0-1.0
  },
  "interview_focus": ["面试重点列表"],
  "summary": "一句话总结岗位核心要求"
}"""

    @staticmethod
    def build_analysis_prompt(jd_text: str, company_info: Optional[str] = None) -> str:
        prompt = f"请分析以下岗位JD：\n\n{jd_text}"
        if company_info:
            prompt += f"\n\n附加公司信息：{company_info}"
        prompt += "\n\n请提取以上信息并生成JSON格式的分析结果。"
        return prompt


class JobClassifier:
    JOB_TYPE_PATTERNS = {
        "技术类": ["开发", "工程师", "算法", "架构", "技术", "SRE", "DBA"],
        "运营类": ["运营", "策划", "执行", "增长", "用户运营", "内容运营"],
        "产品类": ["产品经理", "产品助理", "产品设计", "需求"],
        "市场类": ["市场", "营销", "品牌", "推广", "销售"],
        "职能类": ["HR", "行政", "财务", "法务", "HRBP"],
    }

    @classmethod
    def classify(cls, position: str, requirements: List[str]) -> str:
        position_lower = position.lower()
        for job_type, keywords in cls.JOB_TYPE_PATTERNS.items():
            if any(kw in position_lower for kw in keywords):
                return job_type
        if any(kw in " ".join(requirements).lower() for kw in ["python", "java", "go", "系统", "架构"]):
            return "技术类"
        return "技术类"


class AbilityAnalyzer:
    TECHNICAL_INDICATORS = ["开发", "架构", "算法", "系统", "代码", "编程", "数据库"]
    EXPERIENCE_INDICATORS = ["经验", "经历", "项目", "实践", "参与"]
    COMMUNICATION_INDICATORS = ["沟通", "协作", "团队", "协调", "表达"]
    LEADERSHIP_INDICATORS = ["管理", "领导", "带领", "主导", "负责"]

    @classmethod
    def analyze_weights(cls, requirements: List[str], responsibilities: List[str]) -> Dict[str, float]:
        text = " ".join(requirements + responsibilities).lower()

        technical = cls._count_keywords(text, cls.TECHNICAL_INDICATORS)
        experience = cls._count_keywords(text, cls.EXPERIENCE_INDICATORS)
        communication = cls._count_keywords(text, cls.COMMUNICATION_INDICATORS)
        leadership = cls._count_keywords(text, cls.LEADERSHIP_INDICATORS)

        total = max(technical + experience + communication + leadership, 1)

        return {
            "technical_depth": technical / total,
            "practical_experience": experience / total,
            "communication": communication / total,
            "leadership": leadership / total
        }

    @classmethod
    def _count_keywords(cls, text: str, keywords: List[str]) -> int:
        return sum(1 for kw in keywords if kw in text)


class JobAnalysisService:
    def __init__(self, llm_client):
        self.llm_client = llm_client
        self.prompt_builder = JobAnalysisPrompt()
        self.classifier = JobClassifier()
        self.analyzer = AbilityAnalyzer()

    async def analyze(self, jd_text: str, company_info: Optional[str] = None) -> Dict:
        logger.info("Starting job analysis")
        prompt = self.prompt_builder.build_analysis_prompt(jd_text, company_info)

        try:
            response = await self.llm_client.generate(
                system_prompt=self.prompt_builder.SYSTEM_PROMPT,
                user_prompt=prompt
            )

            result = self._parse_and_enhance(response, jd_text)
            logger.info("Job analysis completed successfully")
            return result
        except Exception as e:
            logger.error(f"Job analysis failed: {str(e)}")
            return self._generate_fallback_analysis(jd_text)

    def _parse_and_enhance(self, response: str, jd_text: str) -> Dict:
        result = self._parse_json_response(response)

        if "job_type" not in result:
            result["job_type"] = self.classifier.classify(
                result.get("position", ""),
                result.get("core_requirements", [])
            )

        if "ability_dimension" not in result:
            result["ability_dimension"] = self.analyzer.analyze_weights(
                [r.get("skill", "") for r in result.get("core_requirements", [])],
                result.get("responsibilities", [])
            )

        return result

    def _parse_json_response(self, response: str) -> Dict:
        import json
        json_match = re.search(r'\{[\s\S]*\}', response)
        if json_match:
            try:
                return json.loads(json_match.group())
            except json.JSONDecodeError:
                logger.warning("Failed to parse JSON from response")
        return {}

    def _generate_fallback_analysis(self, jd_text: str) -> Dict:
        return {
            "company": "未知",
            "position": "岗位",
            "location": "未知",
            "salary_range": "面议",
            "job_type": "技术类",
            "core_requirements": [],
            "preferred_qualities": [],
            "responsibilities": [],
            "ability_dimension": {
                "technical_depth": 0.5,
                "practical_experience": 0.5,
                "communication": 0.5,
                "leadership": 0.5
            },
            "interview_focus": [],
            "summary": "从JD中提取的岗位信息"
        }
