from app.scoring import score_repository


def test_score_popular_active_repository_is_high():
    score = score_repository(
        {
            "description": "A UI library",
            "license": "MIT",
            "topics": ["react", "ui", "javascript"],
            "homepage": "https://react.dev",
            "default_branch": "main",
        },
        {
            "stars": 200000,
            "forks": 40000,
            "watchers": 7000,
            "open_issues": 1000,
            "has_readme": True,
            "days_since_push": 3,
        },
        [
            {"name": "JavaScript", "bytes": 1000, "percentage": 82},
            {"name": "TypeScript", "bytes": 200, "percentage": 18},
        ],
    )

    assert score["total"] >= 80
    assert score["grade"] in {"A", "S"}


def test_score_inactive_incomplete_repository_has_risks():
    score = score_repository(
        {
            "description": None,
            "license": None,
            "topics": [],
            "homepage": None,
            "default_branch": "main",
        },
        {
            "stars": 2,
            "forks": 0,
            "watchers": 0,
            "open_issues": 10,
            "has_readme": False,
            "days_since_push": 900,
        },
        [],
    )

    assert score["total"] < 60
    assert score["grade"] == "D"
    assert score["risks"]
