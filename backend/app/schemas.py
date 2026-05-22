from __future__ import annotations

from pydantic import BaseModel, Field


class AnalyzeRequest(BaseModel):
    url: str = Field(..., min_length=1, examples=["https://github.com/facebook/react"])


class RepositoryInfo(BaseModel):
    owner: str
    name: str
    full_name: str
    html_url: str
    description: str | None
    homepage: str | None
    default_branch: str
    created_at: str
    updated_at: str
    pushed_at: str | None
    license: str | None
    topics: list[str]


class Metrics(BaseModel):
    stars: int
    forks: int
    watchers: int
    open_issues: int
    size_kb: int
    primary_language: str | None
    has_readme: bool
    days_since_push: int | None


class LanguageShare(BaseModel):
    name: str
    bytes: int
    percentage: float


class ScoreComponent(BaseModel):
    name: str
    score: float
    max_score: float


class ScoreResult(BaseModel):
    total: int
    grade: str
    label: str
    source: str
    components: list[ScoreComponent]
    summary: str
    strengths: list[str]
    risks: list[str]
    recommendations: list[str]


class AiAssessment(BaseModel):
    enabled: bool
    source: str
    summary: str
    strengths: list[str]
    risks: list[str]
    recommendations: list[str]
    error: str | None = None


class AnalyzeResponse(BaseModel):
    repository: RepositoryInfo
    metrics: Metrics
    languages: list[LanguageShare]
    score: ScoreResult
    ai: AiAssessment
