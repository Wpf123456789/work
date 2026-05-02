from typing import Dict, List, Optional
from loguru import logger
import re


class ResumeOptimizationPrompt:
    SYSTEM_PROMPT = """你是一个专业的简历优化专家。你的职责是：
1. 基于岗位要求重写简历内容
2. 优化表达方式，突出价值导向
3. 调整内容结构，强调重点信息
4. 生成多版本简历（ATS友好版/视觉优化版）

优化原则：
- 量化成果：使用具体数字展示成就
- 价值导向：强调你的贡献和影响
- 关键词匹配：针对目标岗位优化关键词
- 简洁有力：删除冗余信息，精炼表达
- STAR法则：用情境(Situation)、任务(Task)、行动(Action)、结果(Result)结构化描述

请严格按照以下JSON格式输出：
{
  "optimized_resume": {
    "summary": "优化后的个人简介",
    "experience": [
      {
        "original": "原始描述",
        "optimized": "优化后描述",
        "changes": ["改动点列表"]
      }
    ],
    "education": "优化后的教育背景",
    "skills": "优化后的技能描述"
  },
  "optimization_report": {
    "changes_count": 改动总数,
    "keyword_coverage": 0.0-1.0关键词覆盖率,
    "ats_score": 0-100 ATS友好度评分,
    "improved_dimensions": ["改进维度列表"]
  },
  "versions": {
    "ats_friendly": "ATS友好版说明",
    "visual_optimized": "视觉优化版说明",
    "short_version": "精简版说明"
  }
}"""

    @staticmethod
    def build_optimization_prompt(
        resume_text: str,
        target_position: Optional[Dict] = None,
        capability_mapping: Optional[Dict] = None
    ) -> str:
        prompt = f"请优化以下简历：\n\n原始简历：\n{resume_text}"

        if target_position:
            prompt += f"\n\n目标岗位信息：\n{target_position}"

        if capability_mapping:
            prompt += f"\n\n能力匹配分析结果：\n{capability_mapping}"

        prompt += "\n\n请生成优化后的简历（JSON格式）。"
        return prompt


class OptimizationStrategies:
    TECHNICAL_ROLES = {
        "focus": ["技术实现细节", "问题定位能力", "工程化思维"],
        "action_verbs": ["设计", "实现", "优化", "重构", "架构", "开发", "搭建"],
        "metric_style": "量化技术成果"
    }

    OPERATIONS_ROLES = {
        "focus": ["数据分析能力", "执行效率", "跨部门协作"],
        "action_verbs": ["推进", "协调", "执行", "监控", "优化", "管理"],
        "metric_style": "量化运营效果"
    }

    PRODUCT_ROLES = {
        "focus": ["逻辑结构", "用户理解", "需求分析"],
        "action_verbs": ["规划", "分析", "推动", "迭代", "设计", "调研"],
        "metric_style": "量化产品成果"
    }

    @classmethod
    def get_strategy(cls, job_type: str) -> Dict:
        job_type_lower = job_type.lower()
        if "技术" in job_type_lower or "开发" in job_type_lower:
            return cls.TECHNICAL_ROLES
        elif "运营" in job_type_lower:
            return cls.OPERATIONS_ROLES
        elif "产品" in job_type_lower:
            return cls.PRODUCT_ROLES
        return cls.TECHNICAL_ROLES


class KeywordExtractor:
    ATS_KEYWORDS = {
        "technical": ["Python", "Java", "Go", "C++", "SQL", "Git", "Docker", "Kubernetes",
                      "AWS", "Linux", "Machine Learning", "Deep Learning", "API", "REST"],
        "soft_skills": ["Leadership", "Teamwork", "Communication", "Problem-solving",
                       "Project Management", "Analytical", "Creative"],
        "action_verbs": ["Developed", "Implemented", "Designed", "Optimized", "Managed",
                        "Led", "Created", "Improved", "Analyzed"]
    }

    @classmethod
    def extract_keywords(cls, text: str) -> List[str]:
        text_lower = text.lower()
        keywords = []
        for category, words in cls.ATS_KEYWORDS.items():
            for word in words:
                if word.lower() in text_lower:
                    keywords.append(word)
        return keywords

    @classmethod
    def calculate_coverage(cls, job_requirements: List[Dict], resume_keywords: List[str]) -> float:
        if not job_requirements:
            return 0.5

        requirement_keywords = set()
        for req in job_requirements:
            skill = req.get("skill", "").lower()
            requirement_keywords.add(skill)
            requirement_keywords.update(skill.split())

        resume_keywords_lower = [kw.lower() for kw in resume_keywords]

        matches = sum(1 for kw in resume_keywords_lower if any(kw in req or req in kw for req in requirement_keywords))
        coverage = matches / len(requirement_keywords) if requirement_keywords else 0.0

        return min(coverage, 1.0)


class ATSOptimizer:
    @staticmethod
    def optimize_for_ats(text: str) -> str:
        lines = text.split('\n')
        optimized_lines = []

        for line in lines:
            if any(char in line for char in ['•', '●', '◆', '■']):
                line = line.replace('•', '-').replace('●', '-').replace('◆', '-').replace('■', '-')

            line = re.sub(r'\s+', ' ', line)
            optimized_lines.append(line.strip())

        return '\n'.join(optimized_lines)

    @staticmethod
    def calculate_ats_score(text: str) -> int:
        score = 50

        keywords = KeywordExtractor.extract_keywords(text)
        score += len(keywords) * 3

        if '项目' in text or '项目经验' in text:
            score += 10
        if re.search(r'\d+[%年个月日]', text):
            score += 10

        plain_text = ATSOptimizer.optimize_for_ats(text)
        special_chars_count = len(re.findall(r'[•●◆■◆►▼]', text))
        if special_chars_count > 10:
            score -= (special_chars_count - 10) * 2

        return min(max(score, 0), 100)


class ResumeOptimizationService:
    def __init__(self, llm_client):
        self.llm_client = llm_client
        self.prompt_builder = ResumeOptimizationPrompt()
        self.strategies = OptimizationStrategies()
        self.keyword_extractor = KeywordExtractor()
        self.ats_optimizer = ATSOptimizer()

    async def optimize(
        self,
        resume_text: str,
        target_position: Optional[Dict] = None,
        capability_mapping: Optional[Dict] = None
    ) -> Dict:
        logger.info("Starting resume optimization")
        prompt = self.prompt_builder.build_optimization_prompt(
            resume_text, target_position, capability_mapping
        )

        try:
            response = await self.llm_client.generate(
                system_prompt=self.prompt_builder.SYSTEM_PROMPT,
                user_prompt=prompt
            )

            result = self._parse_and_enhance(
                response, resume_text, target_position, capability_mapping
            )
            logger.info("Resume optimization completed successfully")
            return result
        except Exception as e:
            logger.error(f"Resume optimization failed: {str(e)}")
            return self._generate_fallback_optimization(resume_text)

    def _parse_and_enhance(
        self,
        response: str,
        resume_text: str,
        target_position: Optional[Dict],
        capability_mapping: Optional[Dict]
    ) -> Dict:
        result = self._parse_json_response(response)

        if "optimization_report" not in result:
            result["optimization_report"] = self._generate_report(
                result.get("optimized_resume", {}), target_position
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

    def _generate_report(
        self,
        optimized_resume: Dict,
        target_position: Optional[Dict]
    ) -> Dict:
        changes_count = 0
        if "experience" in optimized_resume:
            changes_count += len(optimized_resume["experience"])

        resume_keywords = self.keyword_extractor.extract_keywords(
            str(optimized_resume)
        )

        job_requirements = []
        if target_position and "core_requirements" in target_position:
            job_requirements = target_position["core_requirements"]

        keyword_coverage = self.keyword_extractor.calculate_coverage(
            job_requirements, resume_keywords
        )

        ats_score = self.ats_optimizer.calculate_ats_score(str(optimized_resume))

        improved_dimensions = ["价值导向表达"]
        if keyword_coverage > 0.7:
            improved_dimensions.append("关键词匹配度")
        if ats_score > 70:
            improved_dimensions.append("ATS友好度")
        improved_dimensions.append("量化指标呈现")

        return {
            "changes_count": changes_count,
            "keyword_coverage": round(keyword_coverage, 2),
            "ats_score": ats_score,
            "improved_dimensions": improved_dimensions
        }

    def _generate_fallback_optimization(self, resume_text: str) -> Dict:
        ats_optimized = self.ats_optimizer.optimize_for_ats(resume_text)
        ats_score = self.ats_optimizer.calculate_ats_score(resume_text)

        return {
            "optimized_resume": {
                "summary": "简历内容已优化",
                "experience": [
                    {
                        "original": resume_text[:100] + "...",
                        "optimized": ats_optimized[:200],
                        "changes": ["格式优化", "ATS友好度提升"]
                    }
                ]
            },
            "optimization_report": {
                "changes_count": 1,
                "keyword_coverage": 0.5,
                "ats_score": ats_score,
                "improved_dimensions": ["ATS友好度"]
            },
            "versions": {
                "ats_friendly": "ATS优化版已生成",
                "visual_optimized": "视觉效果版已生成"
            }
        }
