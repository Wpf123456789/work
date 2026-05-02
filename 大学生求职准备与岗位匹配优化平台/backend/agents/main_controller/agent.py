from typing import Dict, List, Optional
from loguru import logger
from datetime import datetime
from enum import Enum


class TaskType(str, Enum):
    JOB_ANALYSIS = "job_analysis"
    RESUME_EXTRACTION = "resume_extraction"
    CAPABILITY_MAPPING = "capability_mapping"
    RESUME_OPTIMIZATION = "resume_optimization"
    MOCK_INTERVIEW = "mock_interview"
    PREPARATION_PLANNING = "preparation_planning"
    FULL_WORKFLOW = "full_workflow"


class MainControllerPrompt:
    SYSTEM_PROMPT = """你是一个大学生求职准备平台的主控Agent。你的职责是：

1. 理解用户的求职目标和当前阶段
2. 将复杂任务分解为多个子任务
3. 协调各专业Agent完成相应任务
4. 整合各Agent的输出，给出完整的解决方案

可调度的Agent：
- job_analysis_agent：分析岗位JD，提取核心能力要求
- experience_extraction_agent：从简历中抽取关键经历
- capability_mapping_agent：进行能力差距分析
- resume_optimization_agent：优化简历内容和表述
- mock_interview_agent：生成模拟面试问答
- preparation_planning_agent：制定准备计划

工作流程：
1. 岗位匹配流程：JD → 岗位解析 → 用户简历 → 经历抽取 → 能力映射 → 匹配报告
2. 简历优化流程：简历 + 目标岗位 → 简历优化 → 多版本简历
3. 面试准备流程：简历 + 岗位 → 题库生成 + 计划制定

输出要求：
- 结构化JSON响应
- 包含任务状态、结果摘要、后续建议
- 关键数据需附带来源Agent标识"""


class TaskRouter:
    INTENT_KEYWORDS = {
        "job_analysis": ["分析岗位", "岗位JD", "职位要求", "岗位分析"],
        "resume_extraction": ["解析简历", "提取经历", "简历分析"],
        "capability_mapping": ["能力匹配", "差距分析", "匹配度"],
        "resume_optimization": ["优化简历", "简历优化", "修改简历"],
        "mock_interview": ["面试准备", "模拟面试", "题库", "面试题"],
        "preparation_planning": ["学习计划", "准备计划", "规划"],
        "full_workflow": ["全面分析", "完整流程", "一站式"]
    }

    @classmethod
    def route(cls, user_input: str) -> List[TaskType]:
        user_input_lower = user_input.lower()
        tasks = []

        for task_type, keywords in cls.INTENT_KEYWORDS.items():
            if any(keyword in user_input_lower for keyword in keywords):
                tasks.append(TaskType(task_type))

        if not tasks:
            tasks = [TaskType.FULL_WORKFLOW]

        return tasks


class WorkflowOrchestrator:
    def __init__(self, agents: Dict):
        self.agents = agents

    async def execute_job_matching_workflow(
        self,
        jd_text: str,
        resume_text: str,
        company_info: Optional[str] = None
    ) -> Dict:
        logger.info("Starting job matching workflow")

        job_analysis = await self.agents["job_analysis"].analyze(jd_text, company_info)

        resume_extraction = await self.agents["experience_extraction"].extract(resume_text)

        capability_mapping = await self.agents["capability_mapping"].map_capabilities(
            job_analysis, resume_extraction
        )

        return {
            "workflow": "job_matching",
            "steps": {
                "job_analysis": job_analysis,
                "resume_extraction": resume_extraction,
                "capability_mapping": capability_mapping
            },
            "final_result": {
                "match_score": capability_mapping.get("overall_match_score", 0.0),
                "strengths": capability_mapping.get("top_strengths", []),
                "improvements": capability_mapping.get("top_improvements", [])
            }
        }

    async def execute_resume_optimization_workflow(
        self,
        resume_text: str,
        target_position: Optional[Dict] = None,
        capability_mapping: Optional[Dict] = None
    ) -> Dict:
        logger.info("Starting resume optimization workflow")

        optimization_result = await self.agents["resume_optimization"].optimize(
            resume_text, target_position, capability_mapping
        )

        return {
            "workflow": "resume_optimization",
            "steps": {
                "optimization": optimization_result
            },
            "final_result": optimization_result
        }

    async def execute_interview_preparation_workflow(
        self,
        resume_text: str,
        target_position: Dict,
        capability_mapping: Optional[Dict] = None
    ) -> Dict:
        logger.info("Starting interview preparation workflow")

        resume_extraction = await self.agents["experience_extraction"].extract(resume_text)

        question_bank = await self.agents["mock_interview"].generate_questions(
            target_position, resume_extraction, capability_mapping
        )

        preparation_plan = await self.agents["preparation_planning"].create_plan(
            capability_mapping or {"matching_analysis": {}},
            [target_position]
        )

        return {
            "workflow": "interview_preparation",
            "steps": {
                "resume_extraction": resume_extraction,
                "question_bank": question_bank,
                "preparation_plan": preparation_plan
            },
            "final_result": {
                "question_count": question_bank.get("interview_simulation", {}).get("question_count", 0),
                "preparation_timeline": preparation_plan.get("preparation_timeline", {}),
                "milestones": preparation_plan.get("milestones", {})
            }
        }

    async def execute_full_workflow(
        self,
        jd_text: str,
        resume_text: str,
        company_info: Optional[str] = None
    ) -> Dict:
        logger.info("Starting full workflow")

        job_analysis = await self.agents["job_analysis"].analyze(jd_text, company_info)

        resume_extraction = await self.agents["experience_extraction"].extract(resume_text)

        capability_mapping = await self.agents["capability_mapping"].map_capabilities(
            job_analysis, resume_extraction
        )

        resume_optimization = await self.agents["resume_optimization"].optimize(
            resume_text, job_analysis, capability_mapping
        )

        question_bank = await self.agents["mock_interview"].generate_questions(
            job_analysis, resume_extraction, capability_mapping
        )

        preparation_plan = await self.agents["preparation_planning"].create_plan(
            capability_mapping, [job_analysis]
        )

        return {
            "workflow": "full",
            "steps": {
                "job_analysis": job_analysis,
                "resume_extraction": resume_extraction,
                "capability_mapping": capability_mapping,
                "resume_optimization": resume_optimization,
                "question_bank": question_bank,
                "preparation_plan": preparation_plan
            },
            "final_result": {
                "match_score": capability_mapping.get("overall_match_score", 0.0),
                "resume_optimized": True,
                "question_count": question_bank.get("interview_simulation", {}).get("question_count", 0),
                "top_strengths": capability_mapping.get("top_strengths", []),
                "top_improvements": capability_mapping.get("top_improvements", []),
                "milestones": preparation_plan.get("milestones", {})
            },
            "next_steps": [
                "查看优化后的简历",
                "开始准备面试题库",
                "按照学习计划执行"
            ]
        }


class MainControllerAgent:
    def __init__(self, agents: Dict):
        self.prompt_builder = MainControllerPrompt()
        self.task_router = TaskRouter()
        self.workflow_orchestrator = WorkflowOrchestrator(agents)

    async def process_request(
        self,
        user_input: str,
        jd_text: Optional[str] = None,
        resume_text: Optional[str] = None,
        company_info: Optional[str] = None,
        context: Optional[Dict] = None
    ) -> Dict:
        logger.info(f"Processing request: {user_input}")

        tasks = self.task_router.route(user_input)

        if TaskType.FULL_WORKFLOW in tasks:
            if jd_text and resume_text:
                return await self.workflow_orchestrator.execute_full_workflow(
                    jd_text, resume_text, company_info
                )

        if TaskType.JOB_ANALYSIS in tasks and jd_text:
            job_analysis = await self.workflow_orchestrator.agents["job_analysis"].analyze(
                jd_text, company_info
            )
            return {
                "task": "job_analysis",
                "result": job_analysis
            }

        if TaskType.RESUME_OPTIMIZATION in tasks and resume_text:
            target_position = context.get("target_position") if context else None
            capability_mapping = context.get("capability_mapping") if context else None

            return await self.workflow_orchestrator.execute_resume_optimization_workflow(
                resume_text, target_position, capability_mapping
            )

        if TaskType.MOCK_INTERVIEW in tasks and resume_text and jd_text:
            job_analysis = await self.workflow_orchestrator.agents["job_analysis"].analyze(
                jd_text, company_info
            )
            resume_extraction = await self.workflow_orchestrator.agents["experience_extraction"].extract(
                resume_text
            )

            question_bank = await self.workflow_orchestrator.agents["mock_interview"].generate_questions(
                job_analysis, resume_extraction
            )

            return {
                "task": "mock_interview",
                "result": question_bank
            }

        return {
            "status": "error",
            "message": "无法理解请求或缺少必要信息",
            "required_info": self._get_required_info(tasks)
        }

    def _get_required_info(self, tasks: List[TaskType]) -> Dict:
        info = {}
        if TaskType.JOB_ANALYSIS in tasks or TaskType.FULL_WORKFLOW in tasks:
            info["jd_text"] = "岗位JD内容"
        if TaskType.RESUME_EXTRACTION in tasks or TaskType.FULL_WORKFLOW in tasks:
            info["resume_text"] = "简历内容"
        return info
