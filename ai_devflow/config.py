"""配置管理模块"""

import os
from pathlib import Path
from typing import Optional

import yaml
from dotenv import load_dotenv
from pydantic import BaseModel, Field


class APIConfig(BaseModel):
    """API 配置"""
    base_url: str = "https://api.mimo.com/v1"
    api_key: str = ""
    model: str = "mimo-coder"
    timeout: int = 120
    max_retries: int = 3


class AgentConfig(BaseModel):
    """Agent 配置"""
    enabled: bool = True
    model: str = "mimo-coder"
    temperature: float = 0.2
    max_tokens: int = 4096
    system_prompt: str = ""


class GenerationConfig(BaseModel):
    """生成配置"""
    output_format: str = "directory"
    include_tests: bool = True
    include_docs: bool = True


class Config:
    """全局配置"""

    def __init__(self, config_path: Optional[str] = None):
        self.config_path = config_path or "config.yaml"
        self._load_config()

    def _load_config(self):
        """加载配置文件"""
        # 加载环境变量
        load_dotenv()

        # API 配置
        self.api = APIConfig(
            base_url=os.getenv("MIMO_API_BASE", "https://api.mimo.com/v1"),
            api_key=os.getenv("MIMO_API_KEY", ""),
            model=os.getenv("MIMO_MODEL", "mimo-coder"),
            timeout=int(os.getenv("TIMEOUT", "120")),
            max_retries=int(os.getenv("MAX_RETRIES", "3")),
        )

        # 如果配置文件存在，从 YAML 加载
        config_file = Path(self.config_path)
        if config_file.exists():
            self._load_from_yaml(config_file)

    def _load_from_yaml(self, config_file: Path):
        """从 YAML 文件加载配置"""
        with open(config_file, "r", encoding="utf-8") as f:
            raw_config = yaml.safe_load(f)

        # 解析环境变量占位符
        config = self._resolve_env_vars(raw_config)

        # Agent 配置
        self.agents = {}
        if "agents" in config:
            for name, agent_conf in config["agents"].items():
                self.agents[name] = AgentConfig(**agent_conf)

        # 生成配置
        if "generation" in config:
            self.generation = GenerationConfig(**config["generation"])
        else:
            self.generation = GenerationConfig()

    def _resolve_env_vars(self, config: dict) -> dict:
        """解析配置中的环境变量占位符"""
        if isinstance(config, dict):
            return {k: self._resolve_env_vars(v) for k, v in config.items()}
        elif isinstance(config, str):
            if config.startswith("${") and config.endswith("}"):
                env_var = config[2:-1]
                return os.getenv(env_var, config)
            return config
        return config

    def validate(self) -> bool:
        """验证配置是否有效"""
        if not self.api.api_key:
            raise ValueError("MIMO_API_KEY 未设置，请在 .env 文件中配置")
        return True