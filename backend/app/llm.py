from __future__ import annotations

import json
from typing import Any

import httpx

from .config import Settings


async def generate_ai_assessment(
    settings: Settings,
    repository: dict[str, Any],
    metrics: dict[str, Any],
    languages: list[dict[str, Any]],
    rule_score: dict[str, Any],
) -> dict[str, Any]:
    if not settings.llm_api_key:
        return _disabled_assessment(rule_score)

    payload = {
        "repository": repository,
        "metrics": metrics,
        "languages": languages[:8],
        "rule_score": {
            "total": rule_score["total"],
            "grade": rule_score["grade"],
            "components": rule_score["components"],
        },
    }

    try:
        content = await _chat_completion(settings, payload)
        parsed = _parse_json_content(content)
        return {
            "enabled": True,
            "source": f"AI 评分 · {settings.llm_model}",
            "summary": _text(parsed.get("summary"), rule_score["summary"]),
            "strengths": _list(parsed.get("strengths"), rule_score["strengths"]),
            "risks": _list(parsed.get("risks"), rule_score["risks"]),
            "recommendations": _list(parsed.get("recommendations"), rule_score["recommendations"]),
            "error": None,
        }
    except Exception as exc:
        fallback = _disabled_assessment(rule_score)
        fallback["error"] = f"LLM 调用失败，已回退到规则建议：{exc}"
        return fallback


async def _chat_completion(settings: Settings, payload: dict[str, Any]) -> str:
    url = f"{settings.llm_base_url}/chat/completions"
    headers = {
        "Authorization": f"Bearer {settings.llm_api_key}",
        "Content-Type": "application/json",
    }
    body = {
        "model": settings.llm_model,
        "temperature": 0.3,
        "messages": [
            {
                "role": "system",
                "content": (
                    "你是资深开源项目评估专家。请基于输入的 GitHub 指标给出简洁中文评估。"
                    "只返回 JSON，不要返回 Markdown。JSON 字段必须包含 summary、strengths、risks、recommendations；"
                    "后三者都是字符串数组，每个数组 2 到 4 项。"
                ),
            },
            {
                "role": "user",
                "content": json.dumps(payload, ensure_ascii=False),
            },
        ],
    }
    timeout = httpx.Timeout(30.0, connect=10.0)
    async with httpx.AsyncClient(timeout=timeout) as client:
        response = await client.post(url, headers=headers, json=body)
        response.raise_for_status()
        data = response.json()

    return data["choices"][0]["message"]["content"]


def _parse_json_content(content: str) -> dict[str, Any]:
    text = content.strip()
    if text.startswith("```"):
        text = text.strip("`")
        if text.startswith("json"):
            text = text[4:].strip()
    start = text.find("{")
    end = text.rfind("}")
    if start >= 0 and end >= start:
        text = text[start : end + 1]
    parsed = json.loads(text)
    if not isinstance(parsed, dict):
        raise ValueError("LLM 返回不是 JSON 对象")
    return parsed


def _disabled_assessment(rule_score: dict[str, Any]) -> dict[str, Any]:
    return {
        "enabled": False,
        "source": "规则建议",
        "summary": rule_score["summary"],
        "strengths": rule_score["strengths"],
        "risks": rule_score["risks"],
        "recommendations": rule_score["recommendations"],
        "error": None,
    }


def _text(value: Any, fallback: str) -> str:
    return value.strip() if isinstance(value, str) and value.strip() else fallback


def _list(value: Any, fallback: list[str]) -> list[str]:
    if not isinstance(value, list):
        return fallback
    cleaned = [item.strip() for item in value if isinstance(item, str) and item.strip()]
    return cleaned[:4] or fallback
