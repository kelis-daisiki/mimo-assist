"""代码生成器"""

import os
from pathlib import Path
from typing import Dict, List, Optional
from dataclasses import dataclass

from loguru import logger

from .mimo_client import MimoClient


@dataclass
class GeneratedFile:
    """生成的文件"""
    path: str
    content: str
    language: str = ""


class CodeGenerator:
    """代码生成器"""

    # 技术栈模板
    TECH_STACKS = {
        "fastapi": {
            "name": "FastAPI",
            "description": "现代 Python Web 框架",
            "files": ["main.py", "models.py", "schemas.py", "routers.py", "database.py"],
        },
        "react": {
            "name": "React",
            "description": "前端 UI 框架",
            "files": ["App.tsx", "index.tsx", "components", "hooks", "types"],
        },
        "nextjs": {
            "name": "Next.js",
            "description": "全栈 React 框架",
            "files": ["pages", "components", "styles", "lib", "types"],
        },
    }

    def __init__(self, client: MimoClient):
        self.client = client

    def generate_project(
        self,
        requirement: str,
        tech_stack: str,
        output_dir: str,
    ) -> List[GeneratedFile]:
        """生成完整项目"""
        logger.info(f"开始生成项目: tech_stack={tech_stack}")

        # 生成项目结构
        structure = self._generate_structure(requirement, tech_stack)

        # 生成每个文件的内容
        files = []
        for file_path in structure:
            content = self._generate_file_content(
                requirement, tech_stack, file_path
            )
            files.append(GeneratedFile(
                path=file_path,
                content=content,
            ))

        # 写入文件
        self._write_files(files, output_dir)

        logger.info(f"项目生成完成: {len(files)} 个文件")
        return files

    def _generate_structure(self, requirement: str, tech_stack: str) -> List[str]:
        """生成项目结构"""
        system_prompt = """你是一个全栈架构师。根据用户需求和技术栈，生成项目文件结构。
只返回文件路径列表，每行一个路径。"""

        user_prompt = f"""需求: {requirement}
技术栈: {tech_stack}

请生成项目文件结构，只返回文件路径列表。"""

        response = self.client.generate(system_prompt, user_prompt, temperature=0.3)

        # 解析响应
        files = [line.strip() for line in response.split("\n") if line.strip()]
        return files

    def _generate_file_content(
        self,
        requirement: str,
        tech_stack: str,
        file_path: str,
    ) -> str:
        """生成单个文件的内容"""
        system_prompt = """你是一个专业的全栈开发工程师。请根据需求生成代码。
要求：
1. 代码要完整、可运行
2. 遵循最佳实践
3. 添加必要的注释
4. 处理边界情况"""

        user_prompt = f"""需求: {requirement}
技术栈: {tech_stack}
文件: {file_path}

请生成这个文件的完整代码。只返回代码，不要其他解释。"""

        return self.client.generate(
            system_prompt,
            user_prompt,
            temperature=0.2,
            max_tokens=4096,
        )

    def _write_files(self, files: List[GeneratedFile], output_dir: str):
        """将生成的文件写入磁盘"""
        output_path = Path(output_dir)
        output_path.mkdir(parents=True, exist_ok=True)

        for file in files:
            file_path = output_path / file.path
            file_path.parent.mkdir(parents=True, exist_ok=True)

            with open(file_path, "w", encoding="utf-8") as f:
                f.write(file.content)

            logger.debug(f"文件已写入: {file_path}")