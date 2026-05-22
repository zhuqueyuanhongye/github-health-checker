from __future__ import annotations

import math
from typing import Any


def score_repository(
    repository: dict[str, Any],
    metrics: dict[str, Any],
    languages: list[dict[str, Any]],
) -> dict[str, Any]:
    popularity = _score_popularity(metrics)
    activity = _score_activity(metrics)
    completeness = _score_completeness(repository, metrics)
    community = _score_community(metrics)
    language_health = _score_language_health(languages)

    components = [
        {"name": "热度", "score": popularity, "max_score": 30},
        {"name": "活跃度", "score": activity, "max_score": 25},
        {"name": "项目完整度", "score": completeness, "max_score": 20},
        {"name": "社区信号", "score": community, "max_score": 15},
        {"name": "语言健康度", "score": language_health, "max_score": 10},
    ]
    total = round(sum(component["score"] for component in components))
    grade, label = _grade(total)

    strengths = _build_strengths(repository, metrics, languages)
    risks = _build_risks(repository, metrics, languages)
    recommendations = _build_recommendations(repository, metrics, languages)

    return {
        "total": total,
        "grade": grade,
        "label": label,
        "source": "规则评分",
        "components": components,
        "summary": f"该仓库规则评分为 {total}/100，整体处于「{label}」水平。",
        "strengths": strengths,
        "risks": risks,
        "recommendations": recommendations,
    }


def _score_popularity(metrics: dict[str, Any]) -> float:
    stars = metrics.get("stars", 0)
    forks = metrics.get("forks", 0)
    star_score = min(math.log10(stars + 1) / 5 * 22, 22)
    fork_score = min(math.log10(forks + 1) / 4 * 8, 8)
    return round(star_score + fork_score, 2)


def _score_activity(metrics: dict[str, Any]) -> float:
    days = metrics.get("days_since_push")
    if days is None:
        return 4
    if days <= 7:
        return 25
    if days <= 30:
        return 22
    if days <= 90:
        return 17
    if days <= 180:
        return 12
    if days <= 365:
        return 7
    return 3


def _score_completeness(repository: dict[str, Any], metrics: dict[str, Any]) -> float:
    score = 0.0
    if repository.get("description"):
        score += 4
    if metrics.get("has_readme"):
        score += 5
    if repository.get("license"):
        score += 4
    if repository.get("topics"):
        score += min(len(repository["topics"]), 4)
    if repository.get("homepage"):
        score += 2
    if repository.get("default_branch"):
        score += 1
    return min(score, 20)


def _score_community(metrics: dict[str, Any]) -> float:
    watchers = metrics.get("watchers", 0)
    open_issues = metrics.get("open_issues", 0)
    stars = metrics.get("stars", 0)

    watcher_score = min(math.log10(watchers + 1) / 4 * 8, 8)
    issue_ratio = open_issues / max(stars, 1)
    if open_issues == 0:
        issue_score = 7
    elif issue_ratio <= 0.01:
        issue_score = 7
    elif issue_ratio <= 0.05:
        issue_score = 5
    elif issue_ratio <= 0.15:
        issue_score = 3
    else:
        issue_score = 1
    return round(watcher_score + issue_score, 2)


def _score_language_health(languages: list[dict[str, Any]]) -> float:
    if not languages:
        return 3
    if len(languages) == 1:
        return 7

    top_percentage = languages[0].get("percentage", 100)
    diversity_bonus = min(len(languages), 5)
    balance_bonus = 3 if top_percentage < 90 else 1
    return min(5 + diversity_bonus + balance_bonus, 10)


def _grade(total: int) -> tuple[str, str]:
    if total >= 90:
        return "S", "非常健康"
    if total >= 80:
        return "A", "健康"
    if total >= 70:
        return "B", "良好"
    if total >= 60:
        return "C", "可观察"
    return "D", "需要谨慎"


def _build_strengths(
    repository: dict[str, Any],
    metrics: dict[str, Any],
    languages: list[dict[str, Any]],
) -> list[str]:
    strengths: list[str] = []
    if metrics.get("stars", 0) >= 1000:
        strengths.append("Star 数较高，说明项目具备较强的关注度和传播基础。")
    if metrics.get("days_since_push") is not None and metrics["days_since_push"] <= 30:
        strengths.append("最近 30 天内有代码推送，维护活跃度较好。")
    if metrics.get("has_readme"):
        strengths.append("仓库包含 README，便于新用户快速理解和接入。")
    if repository.get("license"):
        strengths.append("项目声明了开源许可证，使用边界更清晰。")
    if languages:
        strengths.append(f"主要语言为 {languages[0]['name']}，技术栈识别度明确。")
    return strengths[:4] or ["仓库基础信息完整，可以作为进一步评估的起点。"]


def _build_risks(
    repository: dict[str, Any],
    metrics: dict[str, Any],
    languages: list[dict[str, Any]],
) -> list[str]:
    risks: list[str] = []
    if metrics.get("days_since_push") is None or metrics.get("days_since_push", 9999) > 180:
        risks.append("最近代码推送间隔较长，需要确认项目是否仍在维护。")
    if not repository.get("license"):
        risks.append("未识别到开源许可证，正式使用前需要确认授权风险。")
    if not metrics.get("has_readme"):
        risks.append("未检测到 README，项目上手成本可能较高。")
    if metrics.get("open_issues", 0) > max(metrics.get("stars", 0) * 0.1, 100):
        risks.append("Open Issues 相对较多，可能存在维护压力或积压问题。")
    if not languages:
        risks.append("未检测到语言分布，可能是空仓库或非代码型项目。")
    return risks[:4] or ["暂无明显结构性风险，但仍建议结合 Issue 和提交记录人工复核。"]


def _build_recommendations(
    repository: dict[str, Any],
    metrics: dict[str, Any],
    languages: list[dict[str, Any]],
) -> list[str]:
    recommendations: list[str] = []
    if not metrics.get("has_readme"):
        recommendations.append("补充 README，说明项目定位、安装方式、使用示例和贡献流程。")
    if not repository.get("license"):
        recommendations.append("补充 LICENSE，明确开源授权和商业使用边界。")
    if metrics.get("days_since_push") is None or metrics.get("days_since_push", 9999) > 90:
        recommendations.append("检查维护计划，优先确认依赖安全、CI 状态和近期 Issue。")
    if repository.get("topics") and len(repository["topics"]) < 3:
        recommendations.append("补充更多 GitHub Topics，提升项目可发现性。")
    if languages and languages[0].get("percentage", 0) > 95 and len(languages) > 1:
        recommendations.append("语言结构高度集中，可检查生成文件或第三方代码是否影响统计。")
    return recommendations[:4] or ["继续保持文档、Release、Issue 响应和自动化测试的可见性。"]
