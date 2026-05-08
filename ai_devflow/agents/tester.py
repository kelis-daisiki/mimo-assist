"""Tester Agent - 测试验证"""

from typing import Dict, Any, List
from dataclasses import dataclass, field

from loguru import logger

from .base import BaseAgent, AgentResult
from ..config import AgentConfig


@dataclass
class TestResult:
    """测试结果"""
    file_path: str
    test_content: str
    issues: List[Dict[str, str]] = field(default_factory=list)
    passed: bool = True


class TesterAgent(BaseAgent):
    """测试验证 Agent

    负责生成测试用例、检查代码质量、
    识别潜在问题并提供优化建议。
    """

    def __init__(self, client, config: AgentConfig):
        super().__init__(client, config, name="tester")

        self.system_prompt = """你是一个资深的 QA 工程师。你的职责是：
1. 生成全面的单元测试用例
2. 检查代码质量和潜在问题
3. 提供优化建议
4. 验证代码是否符合需求

检查维度：
- 功能正确性
- 边界情况处理
- 错误处理
- 性能问题
- 安全隐患
- 代码规范"""

    def execute(self, prompt: str, **kwargs) -> AgentResult:
        """执行测试任务"""
        logger.info("Tester 开始执行测试")

        messages = self._build_messages(self.system_prompt, prompt)

        try:
            response = self._call_api(messages)

            # 解析测试结果
            issues = self._parse_issues(response)

            return AgentResult(
                success=True,
                content=response,
                metadata={"issues": issues},
            )

        except Exception as e:
            logger.error(f"Tester 执行失败: {e}")
            return AgentResult(
                success=False,
                content="",
                error=str(e),
            )

    def generate_tests(
        self,
        code: str,
        file_path: str,
        test_type: str = "unit",
    ) -> TestResult:
        """生成测试用例"""
        prompt = f"""文件: {file_path}
测试类型: {test_type}

代码:
```
{code}
```

请为这段代码生成完整的单元测试用例。"""

        result = self.execute(prompt)

        if result.success:
            return TestResult(
                file_path=file_path,
                test_content=result.content,
                issues=result.metadata.get("issues", []),
            )

        return TestResult(
            file_path=file_path,
            test_content="",
            issues=[],
            passed=False,
        )

    def review_code(
        self,
        code: str,
        file_path: str,
        requirement: str = "",
    ) -> TestResult:
        """代码审查"""
        prompt = f"""文件: {file_path}
{f'需求: {requirement}' if requirement else ''}

代码:
```
{code}
```

请审查这段代码，检查以下方面：
1. 功能是否正确实现
2. 是否有潜在 bug
3. 是否有性能问题
4. 是否有安全隐患
5. 代码风格是否规范

返回发现的问题列表。"""

        result = self.execute(prompt)

        issues = result.metadata.get("issues", [])

        return TestResult(
            file_path=file_path,
            test_content=result.content,
            issues=issues,
            passed=len(issues) == 0,
        )

    def _parse_issues(self, response: str) -> List[Dict[str, str]]:
        """解析响应中的问题列表"""
        issues = []
        lines = response.split("\n")

        for line in lines:
            line = line.strip()
            if line.startswith("-") or line.startswith("*"):
                content = line[1:].strip()
                if content:
                    severity = "info"
                    if any(kw in content.lower() for kw in ["error", "bug", "critical"]):
                        severity = "error"
                    elif any(kw in content.lower() for kw in ["warn", "suggestion"]):
                        severity = "warning"

                    issues.append({
                        "content": content,
                        "severity": severity,
                    })

        return issues