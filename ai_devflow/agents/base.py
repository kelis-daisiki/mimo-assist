"""Agent 基类"""

from abc import ABC, abstractmethod
from typing import Dict, Any, Optional
from dataclasses import dataclass, field

from loguru import logger

from ..core.mimo_client import MimoClient
from ..config import AgentConfig


@dataclass
class AgentResult:
    """Agent 执行结果"""
    success: bool
    content: str
    metadata: Dict[str, Any] = field(default_factory=dict)
    error: Optional[str] = None


class BaseAgent(ABC):
    """Agent 基类"""

    def __init__(
        self,
        client: MimoClient,
        config: AgentConfig,
        name: str,
    ):
        self.client = client
        self.config = config
        self.name = name
        self._history = []

        logger.info(f"Agent 初始化: {name}")

    @abstractmethod
    def execute(self, prompt: str, **kwargs) -> AgentResult:
        """执行 Agent 任务"""
        pass

    def _build_messages(
        self,
        system_prompt: str,
        user_prompt: str,
        context: Optional[str] = None,
    ) -> list:
        """构建消息列表"""
        messages = [
            {"role": "system", "content": system_prompt},
        ]

        if context:
            messages.append({"role": "user", "content": f"上下文:\n{context}"})

        messages.append({"role": "user", "content": user_prompt})

        return messages

    def _call_api(
        self,
        messages: list,
        temperature: Optional[float] = None,
        max_tokens: Optional[int] = None,
    ) -> str:
        """调用 API"""
        temp = temperature if temperature is not None else self.config.temperature
        tokens = max_tokens if max_tokens is not None else self.config.max_tokens

        return self.client.chat(
            messages=messages,
            model=self.config.model,
            temperature=temp,
            max_tokens=tokens,
        )

    def reset(self):
        """重置 Agent 状态"""
        self._history = []
        logger.debug(f"Agent {self.name} 已重置")