from typing import Dict, List, Optional
from loguru import logger
import re


class ExperienceExtractionPrompt:
    SYSTEM_PROMPT = """你是一个专业的简历解析专家。你的职责是：
1. 从简历文本中提取结构化信息
2. 识别关键经历（项目、实习、竞赛、科研等）
3. 提取可量化的成果指标
4. 发现潜在能力证据
5. 构建完整的技能矩阵

请严格按照以下JSON格式输出：
{
  "basic_info": {
    "name": "姓名",
    "education": "教育背景简述",
    "skills": ["核心技能列表"]
  },
  "structured_experiences": [
    {
      "type": "project/internship/competition/research",
      "title": "经历标题",
      "organization": "组织/公司",
      "duration": "时间",
      "role": "角色",
      "description": "描述",
      "key_achievements": ["关键成果"],
      "technical_details": ["技术细节"]
    }
  ],
  "quantifiable_metrics": ["可量化指标"],
  "skill_matrix": {
    "programming_languages": ["语言:熟练度"],
    "frameworks": ["框架"],
    "databases": ["数据库"],
    "tools": ["工具"],
    "other_skills": ["其他技能"]
  },
  "capability_evidence": {
    "technical_depth": ["技术深度证据"],
    "problem_solving": ["问题解决证据"],
    "project_management": ["项目管理证据"],
    "communication": ["沟通协作证据"]
  }
}"""

    @staticmethod
    def build_extraction_prompt(resume_text: str, education_info: Optional[str] = None) -> str:
        prompt = f"请解析以下简历内容：\n\n{resume_text}"
        if education_info:
            prompt += f"\n\n附加教育背景信息：{education_info}"
        prompt += "\n\n请提取以上信息并生成JSON格式的解析结果。"
        return prompt


class MetricExtractor:
    METRIC_PATTERNS = {
        "percentage": [r'(\d+)%', r'增长(\d+)%', r'提升(\d+)%', r'降低(\d+)%'],
        "number": [r'(\d+)[\+千万万]?(?:用户|订单|请求|人)', r'(\d+)个', r'(\d+)次'],
        "scale": [r'(?:日均|日|月|年)[\s]*(\d+)', r'(\d+)[\+千万万]规模'],
    }

    @classmethod
    def extract_metrics(cls, text: str) -> List[str]:
        metrics = []
        for category, patterns in cls.METRIC_PATTERNS.items():
            for pattern in patterns:
                matches = re.findall(pattern, text)
                for match in matches:
                    if category == "percentage":
                        metrics.append(f"{match}%")
                    else:
                        metrics.append(f"{match}")
        return list(set(metrics))


class ExperienceClassifier:
    TYPE_KEYWORDS = {
        "project": ["项目", "开发", "设计", "实现", "构建", "搭建"],
        "internship": ["实习", "工作", "任职", "全职", "兼职"],
        "competition": ["竞赛", "比赛", "挑战", "创新大赛", "编程竞赛"],
        "research": ["科研", "研究", "论文", "课题", "实验室", "论文发表"]
    }

    @classmethod
    def classify_experience(cls, text: str) -> str:
        text_lower = text.lower()
        scores = {}
        for exp_type, keywords in cls.TYPE_KEYWORDS.items():
            scores[exp_type] = sum(1 for kw in keywords if kw in text_lower)
        return max(scores, key=scores.get) if scores else "project"


class SkillMatrixBuilder:
    SKILL_CATEGORIES = {
        "programming_languages": ["python", "java", "c++", "go", "javascript", "typescript", "rust", "php", "ruby"],
        "frameworks": ["react", "vue", "spring", "django", "flask", "fastapi", "nodejs", "angular"],
        "databases": ["mysql", "redis", "mongodb", "postgresql", "elasticsearch", "kafka"],
        "tools": ["git", "docker", "kubernetes", "linux", "aws", "jenkins", "jira"]
    }

    @classmethod
    def build_skill_matrix(cls, resume_text: str) -> Dict[str, List[str]]:
        skill_matrix = {category: [] for category in cls.SKILL_CATEGORIES}
        text_lower = resume_text.lower()

        for category, skills in cls.SKILL_CATEGORIES.items():
            for skill in skills:
                if skill in text_lower:
                    skill_matrix[category].append(skill.title())

        return skill_matrix


class ExperienceExtractionService:
    def __init__(self, llm_client):
        self.llm_client = llm_client
        self.prompt_builder = ExperienceExtractionPrompt()
        self.metric_extractor = MetricExtractor()
        self.experience_classifier = ExperienceClassifier()
        self.skill_matrix_builder = SkillMatrixBuilder()

    async def extract(self, resume_text: str, education_info: Optional[str] = None) -> Dict:
        logger.info("Starting experience extraction")
        prompt = self.prompt_builder.build_extraction_prompt(resume_text, education_info)

        try:
            response = await self.llm_client.generate(
                system_prompt=self.prompt_builder.SYSTEM_PROMPT,
                user_prompt=prompt
            )

            result = self._parse_and_enhance(response, resume_text)
            logger.info("Experience extraction completed successfully")
            return result
        except Exception as e:
            logger.error(f"Experience extraction failed: {str(e)}")
            return self._generate_fallback_extraction(resume_text)

    def _parse_and_enhance(self, response: str, resume_text: str) -> Dict:
        result = self._parse_json_response(response)

        if "quantifiable_metrics" not in result or not result["quantifiable_metrics"]:
            result["quantifiable_metrics"] = self.metric_extractor.extract_metrics(resume_text)

        if "skill_matrix" not in result:
            result["skill_matrix"] = self.skill_matrix_builder.build_skill_matrix(resume_text)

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

    def _generate_fallback_extraction(self, resume_text: str) -> Dict:
        return {
            "basic_info": {
                "name": "未知",
                "education": "未识别",
                "skills": []
            },
            "structured_experiences": [],
            "quantifiable_metrics": self.metric_extractor.extract_metrics(resume_text),
            "skill_matrix": self.skill_matrix_builder.build_skill_matrix(resume_text),
            "capability_evidence": {
                "technical_depth": [],
                "problem_solving": [],
                "project_management": [],
                "communication": []
            }
        }
