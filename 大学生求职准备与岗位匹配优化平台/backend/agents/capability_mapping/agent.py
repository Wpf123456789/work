from typing import Dict, List, Tuple
from loguru import logger


class CapabilityMappingPrompt:
    SYSTEM_PROMPT = """你是一个专业的职业能力分析师。你的职责是：
1. 将用户经历与岗位要求进行精准匹配
2. 识别能力差距（强匹配/弱匹配/缺失）
3. 生成能力差距报告
4. 提供针对性的能力提升建议

分析维度：
- 强匹配（match_score >= 0.7）：用户能力和岗位要求高度吻合
- 弱匹配（0.3 <= match_score < 0.7）：用户具备部分能力，但证据不够充分
- 缺失（match_score < 0.3）：用户缺乏该能力或没有相关证据

请严格按照以下JSON格式输出：
{
  "matching_analysis": {
    "strong_match": [
      {
        "capability": "能力名称",
        "job_requirement": "岗位要求",
        "user_evidence": "用户证据",
        "match_score": 0.0-1.0
      }
    ],
    "weak_match": [
      {
        "capability": "能力名称",
        "job_requirement": "岗位要求",
        "user_evidence": "用户证据",
        "match_score": 0.0-1.0,
        "improvement_suggestion": "改进建议"
      }
    ],
    "missing": [
      {
        "capability": "能力名称",
        "job_requirement": "岗位要求",
        "gap_type": "skill_gap/experience_gap",
        "learning_path": "学习路径建议"
      }
    ]
  },
  "overall_match_score": 0.0-1.0,
  "top_strengths": ["优势列表"],
  "top_improvements": ["提升建议列表"]
}"""

    @staticmethod
    def build_mapping_prompt(job_analysis: Dict, resume_extraction: Dict) -> str:
        prompt = f"""请分析以下用户简历与目标岗位的能力匹配情况：

目标岗位信息：
{job_analysis}

用户简历信息：
{resume_extraction}

请生成JSON格式的能力匹配分析报告。"""
        return prompt


class SimilarityCalculator:
    SKILL_SYNONYMS = {
        "python": ["Python", "python编程"],
        "java": ["Java", "Java开发"],
        "后端": ["后端开发", "服务端开发", "Backend"],
        "前端": ["前端开发", "Frontend", "Web开发"],
        "数据库": ["数据库设计", "DB", "DataBase"],
        "分布式": ["分布式系统", "微服务", "Distributed"],
        "算法": ["算法设计", "数据结构", "Algorithm"],
        "项目管理": ["项目协调", "团队管理", "Project Management"]
    }

    @classmethod
    def calculate_similarity(cls, skill1: str, skill2: str) -> float:
        skill1_lower = skill1.lower()
        skill2_lower = skill2.lower()

        if skill1_lower == skill2_lower:
            return 1.0

        if skill1_lower in skill2_lower or skill2_lower in skill1_lower:
            return 0.8

        for canonical_skill, synonyms in cls.SKILL_SYNONYMS.items():
            if any(syn in skill1_lower for syn in [canonical_skill] + synonyms):
                if any(syn in skill2_lower for syn in [canonical_skill] + synonyms):
                    return 0.7

        return 0.0


class GapAnalyzer:
    @staticmethod
    def analyze_gap_type(requirement: str, user_evidence: str) -> Tuple[str, str]:
        requirement_lower = requirement.lower()
        evidence_lower = user_evidence.lower()

        if not user_evidence or user_evidence == "无" or user_evidence == "未知":
            if any(keyword in requirement_lower for keyword in ["熟悉", "掌握", "具备", "经验"]):
                return "skill_gap", "建议系统学习该技能"
            return "experience_gap", "建议补充相关项目经验"

        skill_keywords = ["语言", "框架", "工具", "技术", "库"]
        if any(keyword in requirement_lower for keyword in skill_keywords):
            return "skill_gap", "建议深入学习并在项目中实践"

        experience_keywords = ["经验", "经历", "项目", "实践"]
        if any(keyword in requirement_lower for keyword in experience_keywords):
            return "experience_gap", "建议积累相关实际经验"

        return "general_gap", "建议全面提升该能力"


class CapabilityMappingService:
    def __init__(self, llm_client):
        self.llm_client = llm_client
        self.prompt_builder = CapabilityMappingPrompt()
        self.similarity_calculator = SimilarityCalculator()
        self.gap_analyzer = GapAnalyzer()

    async def map_capabilities(self, job_analysis: Dict, resume_extraction: Dict) -> Dict:
        logger.info("Starting capability mapping")
        prompt = self.prompt_builder.build_mapping_prompt(job_analysis, resume_extraction)

        try:
            response = await self.llm_client.generate(
                system_prompt=self.prompt_builder.SYSTEM_PROMPT,
                user_prompt=prompt
            )

            result = self._parse_and_enhance(response, job_analysis, resume_extraction)
            logger.info("Capability mapping completed successfully")
            return result
        except Exception as e:
            logger.error(f"Capability mapping failed: {str(e)}")
            return self._generate_fallback_mapping(job_analysis, resume_extraction)

    def _parse_and_enhance(self, response: str, job_analysis: Dict, resume_extraction: Dict) -> Dict:
        result = self._parse_json_response(response)

        if "overall_match_score" not in result:
            result["overall_match_score"] = self._calculate_overall_score(
                result.get("matching_analysis", {})
            )

        return result

    def _parse_json_response(self, response: str) -> Dict:
        import json
        json_match = response
        try:
            if "```json" in response:
                json_match = response.split("```json")[1].split("```")[0]
            elif "```" in response:
                json_match = response.split("```")[1].split("```")[0]
            else:
                json_match = response

            return json.loads(json_match.strip())
        except (json.JSONDecodeError, IndexError) as e:
            logger.warning(f"Failed to parse JSON from response: {e}")
            return {}

    def _calculate_overall_score(self, matching_analysis: Dict) -> float:
        strong_matches = matching_analysis.get("strong_match", [])
        weak_matches = matching_analysis.get("weak_match", [])

        if not strong_matches and not weak_matches:
            return 0.0

        total_score = 0.0
        count = 0

        for match in strong_matches:
            total_score += match.get("match_score", 0.0)
            count += 1

        for match in weak_matches:
            total_score += match.get("match_score", 0.0)
            count += 1

        return round(total_score / count, 2) if count > 0 else 0.0

    def _generate_fallback_mapping(self, job_analysis: Dict, resume_extraction: Dict) -> Dict:
        job_requirements = job_analysis.get("core_requirements", [])
        user_skills = resume_extraction.get("skill_matrix", {})
        user_experiences = resume_extraction.get("structured_experiences", [])

        strong_match = []
        weak_match = []
        missing = []

        for req in job_requirements:
            skill = req.get("skill", "")
            max_similarity = 0.0
            best_evidence = ""

            for category, skills in user_skills.items():
                for user_skill in skills:
                    similarity = self.similarity_calculator.calculate_similarity(skill, user_skill)
                    if similarity > max_similarity:
                        max_similarity = similarity
                        best_evidence = user_skill

            if max_similarity >= 0.7:
                strong_match.append({
                    "capability": skill,
                    "job_requirement": req.get("evidence", ""),
                    "user_evidence": best_evidence,
                    "match_score": max_similarity
                })
            elif max_similarity >= 0.3:
                gap_type, suggestion = self.gap_analyzer.analyze_gap_type(
                    req.get("evidence", ""), best_evidence
                )
                weak_match.append({
                    "capability": skill,
                    "job_requirement": req.get("evidence", ""),
                    "user_evidence": best_evidence,
                    "match_score": max_similarity,
                    "improvement_suggestion": suggestion
                })
            else:
                gap_type, learning_path = self.gap_analyzer.analyze_gap_type(
                    req.get("evidence", ""), ""
                )
                missing.append({
                    "capability": skill,
                    "job_requirement": req.get("evidence", ""),
                    "gap_type": gap_type,
                    "learning_path": learning_path
                })

        return {
            "matching_analysis": {
                "strong_match": strong_match,
                "weak_match": weak_match,
                "missing": missing
            },
            "overall_match_score": self._calculate_overall_score({
                "strong_match": strong_match,
                "weak_match": weak_match
            }),
            "top_strengths": ["具备一定的技术基础"],
            "top_improvements": ["建议针对岗位要求强化特定技能"]
        }
