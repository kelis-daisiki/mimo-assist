"""AI-DevFlow 主入口"""

from pathlib import Path
from typing import Optional, List
from dataclasses import dataclass, field

from loguru import logger

from .config import Config
from .core.mimo_client import MimoClient
from .core.code_generator import CodeGenerator, GeneratedFile
from .agents.planner import PlannerAgent, TaskPlan
from .agents.coder import CoderAgent, CodeResult
from .agents.tester import TesterAgent, TestResult


@dataclass
class GenerationResult:
    """生成结果"""
    success: bool
    project_path: str
    files: List[GeneratedFile] = field(default_factory=list)
    plan: Optional[TaskPlan] = None
    token_usage: dict = field(default_factory=dict)
    errors: List[str] = field(default_factory=list)


class DevFlow:
    """AI-DevFlow 主类

    多 Agent 协同的开发工作流：
    1. Planner 分析需求，生成开发计划
    2. Coder 根据计划生成代码
    3. Tester 验证代码质量
    """

    def __init__(
        self,
        config_path: Optional[str] = None,
        config: Optional[Config] = None,
    ):
        # 加载配置
        self.config = config or Config(config_path)
        self.config.validate()

        # 初始化客户端
        self.client = MimoClient(self.config)

        # 初始化 Agents
        self.planner = PlannerAgent(
            self.client,
            self.config.agents.get("planner", self.config.agents.get("coder")),
        )
        self.coder = CoderAgent(
            self.client,
            self.config.agents.get("coder"),
        )
        self.tester = TesterAgent(
            self.client,
            self.config.agents.get("tester"),
        )

        # 代码生成器
        self.generator = CodeGenerator(self.client)

        logger.info("DevFlow 初始化完成")

    def generate(
        self,
        requirement: str,
        tech_stack: str,
        output_dir: str = "./output",
    ) -> GenerationResult:
        """执行完整的开发工作流

        Args:
            requirement: 需求描述
            tech_stack: 技术栈
            output_dir: 输出目录

        Returns:
            GenerationResult: 生成结果
        """
        logger.info(f"开始生成项目: {requirement[:50]}...")

        errors = []

        # Step 1: Planner 生成开发计划
        logger.info("Step 1: 需求规划")
        plan = self.planner.plan_from_requirement(requirement, tech_stack)

        # Step 2: Coder 生成代码
        logger.info("Step 2: 代码生成")
        try:
            files = self.generator.generate_project(
                requirement=requirement,
                tech_stack=tech_stack,
                output_dir=output_dir,
            )
        except Exception as e:
            errors.append(f"代码生成失败: {e}")
            files = []

        # Step 3: Tester 验证（可选）
        if self.config.agents.get("tester", {}).enabled and files:
            logger.info("Step 3: 测试验证")
            self._run_tests(files, requirement)

        # 收集 Token 使用量
        token_usage = self.client.get_token_stats()

        return GenerationResult(
            success=len(errors) == 0,
            project_path=output_dir,
            files=files,
            plan=plan,
            token_usage=token_usage,
            errors=errors,
        )

    def _run_tests(self, files: List[GeneratedFile], requirement: str):
        """运行测试验证"""
        for file in files[:3]:  # 限制测试文件数量
            try:
                result = self.tester.review_code(
                    code=file.content,
                    file_path=file.path,
                    requirement=requirement,
                )
                if result.issues:
                    logger.warning(
                        f"{file.path}: {len(result.issues)} 个问题"
                    )
            except Exception as e:
                logger.warning(f"测试失败 {file.path}: {e}")

    def review_code(
        self,
        code: str,
        file_path: str = "unknown",
    ) -> TestResult:
        """单独使用代码审查功能"""
        return self.tester.review_code(code, file_path)

    def get_token_stats(self) -> dict:
        """获取 Token 使用统计"""
        return self.client.get_token_stats()

    def close(self):
        """关闭资源"""
        self.client.close()
        logger.info("DevFlow 已关闭")