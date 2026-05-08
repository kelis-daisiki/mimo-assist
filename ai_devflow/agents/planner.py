"""Planner Agent - 需求规划"""

from typing import Dict, Any, List
from dataclasses import dataclass, field

from loguru import logger

from .base import BaseAgent, AgentResult
from ..config import AgentConfig


@dataclass
class TaskPlan:
    """任务计划"""
    title: str
    description: str
    tech_stack: str
    tasks: List[Dict[str, str]] = field(default_factory=list)
    file_structure: List[str] = field(default_factory=list)
    metadata: Dict[str, Any] = field(default_factory=dict)


class PlannerAgent(BaseAgent):
    """需求规划 Agent

    负责将自然语言需求拆解为可执行的技术任务，
    生成技术选型建议和项目结构规划。
    """

    def __init__(self, client, config: AgentConfig):
        super().__init__(client, config, name="planner")

        self.system_prompt = """你是一个经验丰富的全栈架构师。你的职责是：
1. 分析用户需求，拆解为可执行的技术任务
2. 推荐合适的技术栈和框架
3. 设计项目结构和模块划分
4. 生成详细的开发计划

输出格式要求：
- 项目概述
- 技术选型
- 任务列表（编号列出）
- 文件结构"""

    def execute(self, prompt: str, **kwargs) -> AgentResult:
        """执行规划任务"""
        logger.info("Planner 开始执行任务")

        messages = self._build_messages(self.system_prompt, prompt)

        try:
            response = self._call_api(messages)

            # 解析规划结果
            plan = self._parse_plan(response)

            return AgentResult(
                success=True,
                content=response,
                metadata={"plan": plan},
            )

        except Exception as e:
            logger.error(f"Planner 执行失败: {e}")
            return AgentResult(
                success=False,
                content="",
                error=str(e),
            )

    def _parse_plan(self, response: str) -> TaskPlan:
        """解析规划响应"""
        lines = response.split("\n")

        plan = TaskPlan(
            title="项目规划",
            description="",
            tech_stack="",
        )

        current_section = None
        for line in lines:
            line = line.strip()
            if not line:
                continue

            # 简单解析逻辑
            if line.startswith("#") or line.endswith(":"):
                current_section = line.rstrip(":")
            elif current_section and line.startswith("-"):
                plan.tasks.append({"title": line[1:].strip()})
            elif "/" in line and "." in line:
                plan.file_structure.append(line)

        return plan

    def plan_from_requirement(
        self,
        requirement: str,
        tech_stack: str = "",
    ) -> TaskPlan:
        """从需求生成规划"""
        prompt = f"""需求描述: {requirement}
{f'指定技术栈: {tech_stack}' if tech_stack else '请推荐合适的技术栈'}

请生成完整的开发计划。"""

        result = self.execute(prompt)

        if result.success and "plan" in result.metadata:
            return result.metadata["plan"]

        # 降级处理
        return TaskPlan(
            title="项目规划",
            description=requirement,
            tech_stack=tech_stack or "未指定",
            tasks=[{"title": requirement}],
        )