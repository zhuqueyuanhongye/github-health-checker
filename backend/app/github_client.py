from __future__ import annotations

from datetime import datetime, timezone
from typing import Any
from urllib.parse import urlparse

import httpx


class GitHubClientError(RuntimeError):
    def __init__(self, message: str, status_code: int = 400) -> None:
        super().__init__(message)
        self.status_code = status_code


def parse_github_url(url: str) -> tuple[str, str]:
    parsed = urlparse(url.strip())
    if parsed.scheme not in {"http", "https"}:
        raise ValueError("请输入完整的 GitHub 仓库 URL，例如 https://github.com/owner/repo")

    host = parsed.netloc.lower()
    if host not in {"github.com", "www.github.com"}:
        raise ValueError("仅支持 github.com 上的公开仓库")

    parts = [part for part in parsed.path.split("/") if part]
    if len(parts) < 2:
        raise ValueError("URL 中缺少 owner/repo 信息")

    owner = parts[0]
    repo = parts[1]
    if repo.endswith(".git"):
        repo = repo[:-4]
    if not owner or not repo:
        raise ValueError("URL 中缺少 owner/repo 信息")

    return owner, repo


class GitHubClient:
    def __init__(self, token: str | None = None) -> None:
        self.headers = {
            "Accept": "application/vnd.github+json",
            "X-GitHub-Api-Version": "2022-11-28",
            "User-Agent": "github-health-checker",
        }
        if token:
            self.headers["Authorization"] = f"Bearer {token}"

    async def _get(self, client: httpx.AsyncClient, path: str) -> Any:
        response = await client.get(path, headers=self.headers)
        if response.status_code == 404:
            raise GitHubClientError("没有找到这个公开仓库，请检查 URL 是否正确", 404)
        if response.status_code == 403:
            message = "GitHub API 暂时拒绝请求，可能是未配置 Token 或已触发 rate limit"
            raise GitHubClientError(message, 403)
        if response.status_code >= 400:
            raise GitHubClientError(f"GitHub API 请求失败：HTTP {response.status_code}", 502)
        return response.json()

    async def analyze(self, owner: str, repo: str) -> dict[str, Any]:
        timeout = httpx.Timeout(20.0, connect=8.0)
        async with httpx.AsyncClient(base_url="https://api.github.com", timeout=timeout) as client:
            repo_data = await self._get(client, f"/repos/{owner}/{repo}")
            languages_data = await self._get(client, f"/repos/{owner}/{repo}/languages")
            has_readme = await self._has_readme(client, owner, repo)

        languages = normalize_languages(languages_data)
        return {
            "repository": normalize_repository(repo_data),
            "metrics": normalize_metrics(repo_data, has_readme),
            "languages": languages,
            "raw": repo_data,
        }

    async def _has_readme(self, client: httpx.AsyncClient, owner: str, repo: str) -> bool:
        response = await client.get(f"/repos/{owner}/{repo}/readme", headers=self.headers)
        return response.status_code == 200


def normalize_repository(repo_data: dict[str, Any]) -> dict[str, Any]:
    license_info = repo_data.get("license")
    return {
        "owner": repo_data["owner"]["login"],
        "name": repo_data["name"],
        "full_name": repo_data["full_name"],
        "html_url": repo_data["html_url"],
        "description": repo_data.get("description"),
        "homepage": repo_data.get("homepage") or None,
        "default_branch": repo_data.get("default_branch", "main"),
        "created_at": repo_data["created_at"],
        "updated_at": repo_data["updated_at"],
        "pushed_at": repo_data.get("pushed_at"),
        "license": license_info.get("spdx_id") if license_info else None,
        "topics": repo_data.get("topics") or [],
    }


def normalize_metrics(repo_data: dict[str, Any], has_readme: bool) -> dict[str, Any]:
    return {
        "stars": repo_data.get("stargazers_count", 0),
        "forks": repo_data.get("forks_count", 0),
        "watchers": repo_data.get("subscribers_count") or repo_data.get("watchers_count", 0),
        "open_issues": repo_data.get("open_issues_count", 0),
        "size_kb": repo_data.get("size", 0),
        "primary_language": repo_data.get("language"),
        "has_readme": has_readme,
        "days_since_push": days_since(repo_data.get("pushed_at")),
    }


def normalize_languages(languages_data: dict[str, int]) -> list[dict[str, Any]]:
    total = sum(languages_data.values())
    if total <= 0:
        return []

    languages = [
        {
            "name": name,
            "bytes": byte_count,
            "percentage": round(byte_count / total * 100, 2),
        }
        for name, byte_count in languages_data.items()
    ]
    return sorted(languages, key=lambda item: item["bytes"], reverse=True)


def days_since(iso_timestamp: str | None) -> int | None:
    if not iso_timestamp:
        return None
    timestamp = datetime.fromisoformat(iso_timestamp.replace("Z", "+00:00"))
    now = datetime.now(timezone.utc)
    return max((now - timestamp).days, 0)
