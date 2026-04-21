from __future__ import annotations
from dataclasses import dataclass
from typing import Any
from openai import OpenAI

@dataclass(frozen=True)
class GitHubAIConfig:
    api_key: str
    base_url: str
    model: str

def load_ai_config() -> GitHubAIConfig:
    """
    Simplification totale: n'7ottou el key direct hna mademna Local.
    """
    # 7ott el token mte3ek hna direct bin el dhfayer ""
    token = "" 
    endpoint = "https://models.inference.ai.azure.com"
    model_name = "gpt-4o"

    return GitHubAIConfig(
        api_key=token,
        base_url=endpoint,
        model=model_name
    )

def get_client(cfg: GitHubAIConfig) -> OpenAI:
    """Ysna3 el client b'tari9a direct."""
    return OpenAI(
        api_key=cfg.api_key,
        base_url=cfg.base_url
    )

def chat_completion(
    *,
    client: OpenAI,
    model: str,
    messages: list[dict[str, Any]],
    temperature: float = 0.4,
) -> str:
    """Yeb3ath w yjib el klem."""
    resp = client.chat.completions.create(
        model=model,
        messages=messages,
        temperature=temperature,
    )
    return resp.choices[0].message.content or ""