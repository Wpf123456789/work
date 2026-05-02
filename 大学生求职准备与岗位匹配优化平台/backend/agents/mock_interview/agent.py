from typing import Dict, List, Optional
from loguru import logger


class MockInterviewPrompt:
    SYSTEM_PROMPT = """你是一个专业的面试问题设计师。你的职责是：
1. 基于岗位特点生成个性化面试题库
2. 生成STAR格式的参考答案框架
3. 模拟追问场景
4. 确保题目难度与用户经验水平匹配

题目类型：
- 技术问题：基于简历中的技术亮点和岗位核心技术栈
- 行为问题：基于岗位描述中的软技能要求
- 系统设计问题：基于职位级别和业务场景

请严格按照以下JSON格式输出：
{
  "question_bank": {
    "technical": [
      {
        "question": "技术问题",
        "difficulty": "easy/medium/hard",
        "follow_ups": ["追问1", "追问2"],
        "good_answer_framework": "答案框架说明"
      }
    ],
    "behavioral": [
      {
        "question": "行为问题",
        "related_skill": "相关技能",
        "answer_guidance": "回答指导"
      }
    ],
    "system_design": [
      {
        "question": "系统设计问题",
        "difficulty": "easy/medium/hard",
        "hints": ["提示1", "提示2"]
      }
    ]
  },
  "interview_simulation": {
    "estimated_duration": "面试时长",
    "question_count": 题目总数,
    "coverage": ["覆盖领域列表"]
  }
}"""

    @staticmethod
    def build_question_generation_prompt(
        target_position: Dict,
        resume_extraction: Dict,
        capability_mapping: Optional[Dict] = None
    ) -> str:
        prompt = f"""请为以下岗位生成个性化面试题库：

目标岗位：
{str(target_position)}

用户简历：
{str(resume_extraction)}"""

        if capability_mapping:
            prompt += f"\n\n能力匹配分析：\n{str(capability_mapping)}"

        prompt += "\n\n请生成JSON格式的面试题库。"
        return prompt


class QuestionDifficultyAdjuster:
    DIFFICULTY_KEYWORDS = {
        "junior": ["基础", "初级", "入门", "掌握", "了解"],
        "mid": ["熟练", "精通", "有经验", "参与"],
        "senior": ["资深", "专家", "主导", "负责", "架构"]
    }

    @classmethod
    def adjust_difficulty(cls, position: str, user_experience: List[Dict]) -> str:
        position_lower = position.lower()
        for difficulty, keywords in cls.DIFFICULTY_KEYWORDS.items():
            if any(kw in position_lower for kw in keywords):
                return difficulty
        return "mid"


class QuestionBankGenerator:
    TECHNICAL_QUESTION_TEMPLATES = [
        "请描述一下{project}项目的技术架构",
        "在{project}中，你遇到了哪些技术难点？是如何解决的？",
        "{technology}的原理是什么？在项目中如何使用？",
        "如何优化{performance_metric}性能？",
        "请解释一下{concept}的概念"
    ]

    BEHAVIORAL_QUESTION_TEMPLATES = {
        "problem_solving": [
            "描述一次你在项目中遇到的技术挑战",
            "当你遇到难以解决的问题时，会如何处理？"
        ],
        "teamwork": [
            "描述一次你与团队成员合作的经历",
            "如何在团队中推动项目进展？"
        ],
        "leadership": [
            "描述一次你主导完成的项目",
            "如何协调团队资源和解决冲突？"
        ],
        "communication": [
            "如何向非技术人员解释技术问题？",
            "描述一次跨部门协作的经历"
        ]
    }

    SYSTEM_DESIGN_TEMPLATES = [
        "设计一个{magnitude}规模的{system_type}系统",
        "如果需要支持{feature}功能，你会如何设计？",
        "请设计一个{scenario}的解决方案"
    ]

    @classmethod
    def generate_from_templates(
        cls,
        resume_data: Dict,
        job_type: str
    ) -> Dict:
        technical_questions = []
        experiences = resume_data.get("structured_experiences", [])
        skills = resume_data.get("skill_matrix", {})

        if experiences:
            for exp in experiences[:2]:
                question = f"请描述{exp.get('title', '项目')}的技术架构和你的贡献"
                technical_questions.append({
                    "question": question,
                    "difficulty": "medium",
                    "follow_ups": ["追问技术细节", "追问优化方案"],
                    "good_answer_framework": "使用STAR法则，侧重技术和结果"
                })

        return {
            "technical": technical_questions,
            "behavioral": cls._generate_behavioral_questions(job_type),
            "system_design": cls._generate_system_design_questions(job_type)
        }

    @classmethod
    def _generate_behavioral_questions(cls, job_type: str) -> List[Dict]:
        questions = []
        for skill_type, question_list in cls.BEHAVIORAL_QUESTION_TEMPLATES.items():
            if len(questions) < 3:
                questions.append({
                    "question": question_list[0],
                    "related_skill": skill_type,
                    "answer_guidance": "选择具体案例，使用STAR格式"
                })
        return questions

    @classmethod
    def _generate_system_design_questions(cls, job_type: str) -> List[Dict]:
        questions = []
        if "技术" in job_type or "开发" in job_type:
            questions.append({
                "question": "设计一个日活千万级的用户系统",
                "difficulty": "hard",
                "hints": ["考虑扩展性、可用性、数据一致性"]
            })
        return questions


class MockInterviewService:
    def __init__(self, llm_client):
        self.llm_client = llm_client
        self.prompt_builder = MockInterviewPrompt()
        self.difficulty_adjuster = QuestionDifficultyAdjuster()
        self.question_generator = QuestionBankGenerator()

    async def generate_questions(
        self,
        target_position: Dict,
        resume_extraction: Dict,
        capability_mapping: Optional[Dict] = None,
        difficulty_preference: str = "medium"
    ) -> Dict:
        logger.info("Starting mock interview question generation")
        prompt = self.prompt_builder.build_question_generation_prompt(
            target_position, resume_extraction, capability_mapping
        )

        try:
            response = await self.llm_client.generate(
                system_prompt=self.prompt_builder.SYSTEM_PROMPT,
                user_prompt=prompt
            )

            result = self._parse_and_enhance(
                response, target_position, resume_extraction
            )
            logger.info("Mock interview questions generated successfully")
            return result
        except Exception as e:
            logger.error(f"Mock interview generation failed: {str(e)}")
            return self._generate_fallback_questions(target_position, resume_extraction)

    def _parse_and_enhance(
        self,
        response: str,
        target_position: Dict,
        resume_extraction: Dict
    ) -> Dict:
        result = self._parse_json_response(response)

        if "interview_simulation" not in result:
            result["interview_simulation"] = self._generate_simulation_info(
                result.get("question_bank", {})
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

    def _generate_simulation_info(self, question_bank: Dict) -> Dict:
        total_questions = (
            len(question_bank.get("technical", [])) +
            len(question_bank.get("behavioral", [])) +
            len(question_bank.get("system_design", []))
        )

        coverage = ["项目经历"]
        if question_bank.get("technical"):
            coverage.append("技术深度")
        if question_bank.get("system_design"):
            coverage.append("系统设计")
        if question_bank.get("behavioral"):
            coverage.append("行为面试")

        return {
            "estimated_duration": f"{total_questions * 5}分钟",
            "question_count": total_questions,
            "coverage": coverage
        }

    def _generate_fallback_questions(
        self,
        target_position: Dict,
        resume_extraction: Dict
    ) -> Dict:
        job_type = target_position.get("job_type", "技术类")

        template_questions = self.question_generator.generate_from_templates(
            resume_extraction, job_type
        )

        return {
            "question_bank": template_questions,
            "interview_simulation": self._generate_simulation_info(template_questions)
        }
