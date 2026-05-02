from typing import Dict, List, Optional
from loguru import logger


class PreparationPlanningPrompt:
    SYSTEM_PROMPT = """你是一个专业的求职准备规划师。你的职责是：
1. 基于能力差距生成个性化学习计划
2. 制定面试准备时间表
3. 推荐相关学习资源
4. 跟踪准备进度并动态调整

规划原则：
- 优先级排序：根据能力差距的重要性和紧急程度排序
- 合理分配时间：确保每天的学习任务可执行
- 阶段性目标：设置清晰的里程碑
- 资源匹配：为每个技能推荐合适的学习资源

请严格按照以下JSON格式输出：
{
  "preparation_timeline": {
    "week_1": {
      "focus": "本周重点",
      "tasks": ["任务列表"],
      "estimated_hours": 预计小时数
    },
    "week_2": {
      "focus": "本周重点",
      "tasks": ["任务列表"],
      "estimated_hours": 预计小时数
    }
  },
  "resource_recommendations": [
    {
      "skill": "技能名称",
      "resources": ["资源列表：书籍/课程/文档等"]
    }
  ],
  "daily_routine": {
    "morning": "上午安排",
    "afternoon": "下午安排",
    "evening": "晚上安排"
  },
  "milestones": {
    "resume_optimized": "简历优化完成时间",
    "mock_interview_ready": "模拟面试准备完成时间",
    "first_real_interview": "首次正式面试时间"
  }
}"""

    @staticmethod
    def build_planning_prompt(
        capability_mapping: Dict,
        target_positions: List[Dict],
        timeline: int = 14,
        daily_hours: int = 4
    ) -> str:
        prompt = f"""请为以下求职准备制定详细计划：

能力差距分析：
{str(capability_mapping)}

目标岗位：
{str(target_positions)}

时间约束：
- 总准备时间：{timeline}天
- 每日可用时间：{daily_hours}小时

请生成JSON格式的准备计划。"""
        return prompt


class PriorityCalculator:
    GAP_IMPORTANCE_WEIGHTS = {
        "high": 3,
        "medium": 2,
        "low": 1
    }

    @classmethod
    def calculate_priority(cls, gap: Dict, job_type: str) -> float:
        gap_type = gap.get("gap_type", "general_gap")
        importance = gap.get("importance", "medium")

        base_score = cls.GAP_IMPORTANCE_WEIGHTS.get(importance, 2)

        if gap_type == "skill_gap":
            if "技术" in job_type:
                base_score *= 1.5
        elif gap_type == "experience_gap":
            if "项目管理" in str(gap):
                base_score *= 1.3

        return base_score


class TimelineAllocator:
    WEEKLY_HOURS_LIMIT = 28

    @classmethod
    def allocate_time(cls, gaps: List[Dict], total_days: int, daily_hours: int) -> Dict:
        total_hours = total_days * daily_hours
        weeks = (total_days + 6) // 7

        weekly_plan = {}
        hours_per_week = min(total_hours / weeks, cls.WEEKLY_HOURS_LIMIT)

        for week in range(1, weeks + 1):
            weekly_plan[f"week_{week}"] = {
                "focus": f"第{week}周准备",
                "tasks": [],
                "estimated_hours": int(hours_per_week)
            }

        return weekly_plan


class ResourceMatcher:
    SKILL_RESOURCES = {
        "分布式系统": [
            "《Designing Data-Intensive Applications》",
            "MIT 6.824 分布式系统课程",
            "Kafka官方文档",
            "Redis设计与实现"
        ],
        "算法": [
            "LeetCode算法题库",
            "《剑指Offer》",
            "算法可视化网站"
        ],
        "系统设计": [
            "《系统设计面试》",
            "DDIA（英文版）",
            "架构设计案例"
        ],
        "编程语言": [
            "官方文档",
            "《Effective X》书籍",
            "开源项目源码"
        ],
        "数据库": [
            "《高性能MySQL》",
            "数据库引擎对比文章",
            "Redis设计与实现"
        ]
    }

    @classmethod
    def match_resources(cls, skills: List[str]) -> List[Dict]:
        recommendations = []
        for skill in skills:
            if skill in cls.SKILL_RESOURCES:
                recommendations.append({
                    "skill": skill,
                    "resources": cls.SKILL_RESOURCES[skill]
                })
            else:
                recommendations.append({
                    "skill": skill,
                    "resources": [
                        f"{skill}官方文档",
                        f"相关在线课程",
                        "实践项目练习"
                    ]
                })
        return recommendations


class PreparationPlanningService:
    def __init__(self, llm_client):
        self.llm_client = llm_client
        self.prompt_builder = PreparationPlanningPrompt()
        self.priority_calculator = PriorityCalculator()
        self.timeline_allocator = TimelineAllocator()
        self.resource_matcher = ResourceMatcher()

    async def create_plan(
        self,
        capability_mapping: Dict,
        target_positions: List[Dict],
        timeline: int = 14,
        daily_hours: int = 4
    ) -> Dict:
        logger.info("Starting preparation planning")
        prompt = self.prompt_builder.build_planning_prompt(
            capability_mapping, target_positions, timeline, daily_hours
        )

        try:
            response = await self.llm_client.generate(
                system_prompt=self.prompt_builder.SYSTEM_PROMPT,
                user_prompt=prompt
            )

            result = self._parse_and_enhance(
                response, capability_mapping, target_positions, timeline
            )
            logger.info("Preparation plan created successfully")
            return result
        except Exception as e:
            logger.error(f"Preparation planning failed: {str(e)}")
            return self._generate_fallback_plan(
                capability_mapping, timeline, daily_hours
            )

    def _parse_and_enhance(
        self,
        response: str,
        capability_mapping: Dict,
        target_positions: List[Dict],
        timeline: int
    ) -> Dict:
        result = self._parse_json_response(response)

        if "milestones" not in result:
            result["milestones"] = self._generate_default_milestones(timeline)

        if "daily_routine" not in result:
            result["daily_routine"] = self._generate_default_routine()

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

    def _generate_default_milestones(self, timeline: int) -> Dict:
        day_3 = min(3, timeline)
        day_7 = min(7, timeline)
        day_14 = min(14, timeline)

        return {
            "resume_optimized": f"{day_3}天后",
            "mock_interview_ready": f"{day_7}天后",
            "first_real_interview": f"{day_14}天后"
        }

    def _generate_default_routine(self) -> Dict:
        return {
            "morning": "算法练习（LeetCode 2题）",
            "afternoon": "项目深度准备 / 技术学习",
            "evening": "岗位研究和公司调研"
        }

    def _generate_fallback_plan(
        self,
        capability_mapping: Dict,
        timeline: int,
        daily_hours: int
    ) -> Dict:
        weeks = (timeline + 6) // 7
        timeline_plan = {}

        missing_skills = [
            gap.get("capability", "通用技能")
            for gap in capability_mapping.get("matching_analysis", {}).get("missing", [])
        ]

        for week in range(1, weeks + 1):
            focus_topics = missing_skills[(week - 1) * 2:week * 2] if missing_skills else ["综合准备"]
            timeline_plan[f"week_{week}"] = {
                "focus": f"强化{', '.join(focus_topics[:1])}",
                "tasks": [
                    f"复习{focus_topics[0] if focus_topics else '核心知识'}",
                    "完成相关练习题",
                    "准备项目问题"
                ],
                "estimated_hours": min(28, daily_hours * 7)
            }

        resource_recommendations = self.resource_matcher.match_resources(missing_skills[:5])

        return {
            "preparation_timeline": timeline_plan,
            "resource_recommendations": resource_recommendations,
            "daily_routine": self._generate_default_routine(),
            "milestones": self._generate_default_milestones(timeline)
        }
