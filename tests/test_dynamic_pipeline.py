from __future__ import annotations

import json
import xml.etree.ElementTree as ET

from src.contribution_art import _local_today, build_contribution_svg
from src.generator import _apply_live_profile_stats
from src.github_stats import _detect_tools_from_repos
from src.readme_sync import sync_readme_cache_busters
from src.tech_stack import build_tech_stack_svg, resolve_dynamic_rows


SVG_NS = "http://www.w3.org/2000/svg"


def test_detect_tools_from_repos_discovers_manifests_and_topics() -> None:
    repos = [
        {
            "repositoryTopics": {"nodes": [{"topic": {"name": "fastapi"}}, {"topic": {"name": "vercel"}}]},
            "pkgJson": {"text": '{"dependencies": {"next": "15.0.0", "vue": "^3.5.0", "@prisma/client": "5.0.0"}}'},
            "reqTxt": {"text": "fastapi==0.115.0\npymongo==4.9.0\n"},
            "gradleKts": {"text": 'plugins { id("org.springframework.boot") }'},
            "dockerfile": {"__typename": "Blob"},
            "workflowsDir": {"__typename": "Tree"},
            "godotProj": {"__typename": "Blob"},
        }
    ]
    detected = set(_detect_tools_from_repos(repos, {"Kotlin": 50000, "Rust": 12000}))
    assert {"kotlin", "rust", "nextjs", "vue", "prisma", "fastapi", "mongodb", "gradle", "springboot", "docker", "actions", "godot", "vercel"} <= detected


def test_tech_stack_dynamically_includes_stats_languages_and_tools(tmp_path) -> None:
    stats_file = tmp_path / "stats.json"
    stats_file.write_text(
        json.dumps(
            {
                "languages": [
                    {"name": "Kotlin", "size": 180991},
                    {"name": "TypeScript", "size": 2050635},
                    {"name": "GDScript", "size": 27680},
                ],
                "detected_tools": ["fastapi", "mongodb"],
            }
        ),
        encoding="utf-8",
    )
    rows = dict(resolve_dynamic_rows(stats_file))
    lang_keys = [key for _, key in rows["LANGUAGES"]]
    assert "kotlin" in lang_keys
    # TypeScript has more bytes than Kotlin so it sorts first
    assert lang_keys.index("typescript") < lang_keys.index("kotlin")
    assert ("FastAPI", "fastapi") in rows["BACKEND"]
    assert ("MongoDB", "mongodb") in rows["CLOUD / DATA"]
    assert ("Godot Engine", "godot") in rows["TOOLS"]

    out_svg = build_tech_stack_svg(tmp_path / "tech-stack.svg", stats_path=stats_file)
    root = ET.fromstring(out_svg.read_text(encoding="utf-8"))
    assert root.tag == f"{{{SVG_NS}}}svg"
    assert "39 TOOLS" in out_svg.read_text(encoding="utf-8")


def test_apply_live_profile_stats_updates_repos_experience_and_optional_rows(tmp_path) -> None:
    stats_file = tmp_path / "stats.json"
    stats_file.write_text(
        json.dumps(
            {
                "display": {
                    "repos_fallback": "24 public · 38 total",
                    "streak": "15 days (best: 16)",
                    "rhythm": "Night Owl · peaks 10PM-2AM",
                }
            }
        ),
        encoding="utf-8",
    )
    profile = {
        "status_badge": "auto",
        "experience_start_year": 2023,
        "sections": [
            {
                "title": "Chrisnel Caipang",
                "rows": [
                    ["Experience", "1 year in software development"],
                    ["Repos", "10 public repos"],
                    ["Streak", "0 days"],
                    ["Rhythm", "Unknown"],
                ],
            }
        ],
    }
    _apply_live_profile_stats(profile, cfg={"github": {"timezone_offset_hours": 8}}, stats_path=stats_file)
    rows = dict(profile["sections"][0]["rows"])
    assert rows["Repos"] == "24 public · 38 total"
    assert rows["Streak"] == "15 days (best: 16)"
    assert rows["Rhythm"] == "Night Owl · peaks 10PM-2AM"
    assert "years in software development" in rows["Experience"]
    assert profile["status_badge"] == "active · night owl"


def test_readme_sync_updates_content_hash_only_on_change(tmp_path) -> None:
    dist = tmp_path / "dist"
    dist.mkdir()
    svg = dist / "tech-stack.svg"
    svg.write_text("<svg>v1</svg>", encoding="utf-8")

    readme = tmp_path / "README.md"
    readme.write_text(
        '<img src="https://raw.githubusercontent.com/Bochikoyy/Bochikoyy/main/dist/tech-stack.svg?theme=dark&v=logos1" />',
        encoding="utf-8",
    )

    assert sync_readme_cache_busters(readme, dist) is True
    first_pass = readme.read_text(encoding="utf-8")
    assert "v=logos1" not in first_pass
    assert "theme=dark&v=" in first_pass

    # Second run without asset change should be a no-op
    assert sync_readme_cache_busters(readme, dist) is False

    # Mutating asset changes the hash
    svg.write_text("<svg>v2</svg>", encoding="utf-8")
    assert sync_readme_cache_busters(readme, dist) is True
    assert readme.read_text(encoding="utf-8") != first_pass


def test_local_today_uses_configured_timezone() -> None:
    d = _local_today({"github": {"timezone_offset_hours": 8}})
    assert d.year >= 2026


def test_contribution_svg_uses_dynamic_tspan_for_multi_digit_year_total(tmp_path) -> None:
    stats_file = tmp_path / "stats.json"
    stats_file.write_text(
        json.dumps({"all_time_contributions": 12450, "last_12m_contributions": 1046}),
        encoding="utf-8",
    )
    out_svg = build_contribution_svg(stats_path=stats_file, output_path=tmp_path / "contributions.svg")
    markup = out_svg.read_text(encoding="utf-8")
    ET.fromstring(markup)
    assert '>1,046</tspan><tspan dx="8"' in markup
    assert 'x="95"' not in markup
