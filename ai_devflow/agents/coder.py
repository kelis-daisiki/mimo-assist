"""Coder Agent - 代码生成"""

from typing import Dict, Any, List
from dataclasses import dataclass

from loguru import logger

from .base import BaseAgent, AgentResult
from ..config import AgentConfig


@dataclass
class CodeResult:
    """代码生成结果"""
    file_path: str
    content: str
    language: str
    line_count: int = 0


class CoderAgent(BaseAgent):
    """代码生成 Agent

    根据规划计划，生成具体的代码实现。
    支持多种技术栈和编程语言的代码生成。
    """

    def __init__(self, client, config: AgentConfig):
        super().__init__(client, config, name="coder")

        self.system_prompt = """你是一个专业的全栈开发工程师。你的职责是：
1. 根据开发计划编写高质量代码
2. 遵循最佳实践和编码规范
3. 添加必要的注释和文档字符串
4. 处理边界情况和错误

代码要求：
- 代码要完整、可运行
- 遵循单一职责原则
- 使用有意义的变量名
- 添加类型注解（如适用）"""

    def execute(self, prompt: str, **kwargs) -> AgentResult:
        """执行代码生成任务"""
        logger.info("Coder 开始生成代码")

        messages = self._build_messages(self.system_prompt, prompt)

        try:
            response = self._call_api(messages)

            # 提取代码块
            code = self._extract_code(response)

            return AgentResult(
                success=True,
                content=code,
                metadata={"line_count": len(code.split("\n"))},
            )

        except Exception as e:
            logger.error(f"Coder 执行失败: {e}")
            return AgentResult(
                success=False,
                content="",
                error=str(e),
            )

    def generate_file(
        self,
        requirement: str,
        tech_stack: str,
        file_path: str,
        context: str = "",
    ) -> CodeResult:
        """生成单个文件"""
        prompt = f"""需求: {requirement}
技术栈: {tech_stack}
目标文件: {file_path}
{f'上下文:\n{context}' if context else ''}

请生成这个文件的完整代码。"""

        result = self.execute(prompt)

        if result.success:
            language = self._detect_language(file_path)
            return CodeResult(
                file_path=file_path,
                content=result.content,
                language=language,
                line_count=result.metadata.get("line_count", 0),
            )

        return CodeResult(
            file_path=file_path,
            content="",
            language="",
        )

    def _extract_code(self, response: str) -> str:
        """从响应中提取代码块"""
        # 尝试提取 markdown 代码块
        if "```" in response:
            parts = response.split("```")
            for part in parts:
                if part.strip() and not part.strip()[0].isalpha():
                    continue
                # 跳过语言标识行
                lines = part.strip().split("\n")
                if lines and (lines[0].strip().isalpha() or lines[0].strip().startswith("//")):
                    return "\n".join(lines[1:]) if len(lines) > 1 else part.strip()
                return part.strip()

        return response.strip()

    def _detect_language(self, file_path: str) -> str:
        """根据文件路径检测语言"""
        extensions = {
            ".py": "python",
            ".js": "javascript",
            ".ts": "typescript",
            ".tsx": "typescript",
            ".jsx": "javascript",
            ".go": "go",
            ".java": "java",
            ".rs": "rust",
            ".rb": "ruby",
            ".php": "php",
            ".html": "html",
            ".css": "css",
            ".sql": "sql",
            ".yaml": "yaml",
            ".yml": "yaml",
            ".json": "json",
            ".md": "markdown",
            ".sh": "bash",
            ".dockerfile": "dockerfile",
        }

        for ext, lang in extensions.items():
            if file_path.endswith(ext):
                return lang

        return "unknown"