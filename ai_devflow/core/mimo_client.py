"""Mimo API 客户端"""

import time
from typing import List, Dict, Optional
from dataclasses import dataclass, field

import httpx
from loguru import logger

from ..config import Config


@dataclass
class TokenUsage:
    """Token 使用统计"""
    prompt_tokens: int = 0
    completion_tokens: int = 0
    total_tokens: int = 0
    requests_count: int = 0

    def add(self, prompt: int, completion: int):
        self.prompt_tokens += prompt
        self.completion_tokens += completion
        self.total_tokens += prompt + completion
        self.requests_count += 1


@dataclass
class ChatMessage:
    """聊天消息"""
    role: str  # system, user, assistant
    content: str


class MimoClient:
    """Mimo API 客户端"""

    def __init__(self, config: Config):
        self.config = config
        self.base_url = config.api.base_url.rstrip("/")
        self.api_key = config.api.api_key
        self.model = config.api.model
        self.timeout = config.api.timeout
        self.max_retries = config.api.max_retries

        self._client = httpx.Client(
            base_url=self.base_url,
            timeout=self.timeout,
            headers={
                "Authorization": f"Bearer {self.api_key}",
                "Content-Type": "application/json",
            },
        )

        # Token 统计
        self.token_usage = TokenUsage()

        logger.info(f"MimoClient 初始化完成: model={self.model}")

    def chat(
        self,
        messages: List[Dict[str, str]],
        model: Optional[str] = None,
        temperature: float = 0.2,
        max_tokens: int = 4096,
    ) -> str:
        """发送聊天请求"""
        model = model or self.model

        payload = {
            "model": model,
            "messages": messages,
            "temperature": temperature,
            "max_tokens": max_tokens,
        }

        for attempt in range(self.max_retries):
            try:
                response = self._client.post("/chat/completions", json=payload)
                response.raise_for_status()

                data = response.json()
                content = data["choices"][0]["message"]["content"]

                # 统计 Token
                usage = data.get("usage", {})
                self.token_usage.add(
                    usage.get("prompt_tokens", 0),
                    usage.get("completion_tokens", 0),
                )

                logger.debug(f"请求成功: tokens={self.token_usage.total_tokens}")
                return content

            except httpx.HTTPError as e:
                logger.warning(f"请求失败 (尝试 {attempt + 1}/{self.max_retries}): {e}")
                if attempt < self.max_retries - 1:
                    time.sleep(2 ** attempt)
                else:
                    raise

    def generate(
        self,
        system_prompt: str,
        user_prompt: str,
        model: Optional[str] = None,
        temperature: float = 0.2,
        max_tokens: int = 4096,
    ) -> str:
        """快捷生成方法"""
        messages = [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt},
        ]
        return self.chat(messages, model, temperature, max_tokens)

    def get_token_stats(self) -> Dict[str, int]:
        """获取 Token 使用统计"""
        return {
            "prompt_tokens": self.token_usage.prompt_tokens,
            "completion_tokens": self.token_usage.completion_tokens,
            "total_tokens": self.token_usage.total_tokens,
            "requests_count": self.token_usage.requests_count,
        }

    def close(self):
        """关闭客户端"""
        self._client.close()
        logger.info(f"MimoClient 已关闭. 总 Token 消耗: {self.token_usage.total_tokens}")