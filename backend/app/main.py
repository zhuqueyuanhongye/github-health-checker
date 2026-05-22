from __future__ import annotations

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware

from .config import get_settings
from .github_client import GitHubClient, GitHubClientError, parse_github_url
from .llm import generate_ai_assessment
from .schemas import AnalyzeRequest, AnalyzeResponse
from .scoring import score_repository

settings = get_settings()

app = FastAPI(
    title="GitHub Repository Health Checker",
    description="Analyze public GitHub repositories and generate a health score.",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.frontend_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/api/health")
async def health() -> dict[str, str]:
    return {"status": "ok"}


@app.post("/api/analyze", response_model=AnalyzeResponse)
async def analyze_repository(request: AnalyzeRequest) -> AnalyzeResponse:
    try:
        owner, repo = parse_github_url(request.url)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc

    client = GitHubClient(settings.github_token)
    try:
        analysis = await client.analyze(owner, repo)
    except GitHubClientError as exc:
        raise HTTPException(status_code=exc.status_code, detail=str(exc)) from exc

    repository = analysis["repository"]
    metrics = analysis["metrics"]
    languages = analysis["languages"]
    score = score_repository(repository, metrics, languages)
    ai = await generate_ai_assessment(settings, repository, metrics, languages, score)

    return AnalyzeResponse(
        repository=repository,
        metrics=metrics,
        languages=languages,
        score=score,
        ai=ai,
    )
