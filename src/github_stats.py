"""Fetch live GitHub contributions, UTC+8 streak, and persistent profile views via GitHub APIs."""

from __future__ import annotations
from datetime import datetime, timedelta, timezone
import json
import os
from pathlib import Path
import re
import requests


GRAPHQL_URL = "https://api.github.com/graphql"
REST_API_URL = "https://api.github.com"

LANGUAGE_TO_TOOL_KEY: dict[str, str] = {
    "TypeScript": "typescript",
    "JavaScript": "javascript",
    "Python": "python",
    "Java": "java",
    "Kotlin": "kotlin",
    "C": "clang",
    "C++": "cpp",
    "C#": "csharp",
    "Go": "go",
    "Rust": "rust",
    "Dart": "dart",
    "GDScript": "godot",
    "HTML": "html",
    "CSS": "css",
    "PLpgSQL": "postgres",
    "Dockerfile": "docker",
}

TOPIC_TO_TOOL_KEY: dict[str, str] = {
    "gemini": "gemini",
    "gemini-api": "gemini",
    "google-gemini": "gemini",
    "react": "react",
    "reactjs": "react",
    "react-native": "react",
    "nextjs": "nextjs",
    "next": "nextjs",
    "expo": "expo",
    "tailwindcss": "tailwind",
    "tailwind": "tailwind",
    "vite": "vite",
    "vue": "vue",
    "vuejs": "vue",
    "svelte": "svelte",
    "flutter": "flutter",
    "nodejs": "node",
    "node": "node",
    "express": "express",
    "expressjs": "express",
    "django": "django",
    "fastapi": "fastapi",
    "flask": "flask",
    "spring-boot": "springboot",
    "springboot": "springboot",
    "socket-io": "socketio",
    "socketio": "socketio",
    "graphql": "graphql",
    "postgresql": "postgres",
    "postgres": "postgres",
    "postgis": "postgres",
    "mysql": "mysql",
    "sqlite": "sqlite",
    "mongodb": "mongodb",
    "redis": "redis",
    "prisma": "prisma",
    "firebase": "firebase",
    "supabase": "supabase",
    "docker": "docker",
    "render": "render",
    "vercel": "vercel",
    "godot": "godot",
    "godot-engine": "godot",
    "maven": "maven",
    "gradle": "gradle",
    "pytest": "pytest",
    "vitest": "vitest",
    "playwright": "playwright",
    "github-actions": "actions",
}


def _detect_tools_from_repos(
    repos: list[dict],
    language_bytes: dict[str, int],
    min_lang_bytes: int = 1000,
) -> list[str]:
    """Infer canonical tool keys from repository languages, topics, and root manifest files."""
    detected: set[str] = {"git", "github"}

    for lang_name, size in language_bytes.items():
        key = LANGUAGE_TO_TOOL_KEY.get(lang_name)
        if key and (size >= min_lang_bytes or lang_name in ("Dockerfile", "PLpgSQL")):
            detected.add(key)

    for repo in repos:
        if not repo:
            continue

        for topic_node in ((repo.get("repositoryTopics") or {}).get("nodes") or []):
            t_name = (((topic_node or {}).get("topic") or {}).get("name") or "").strip().lower()
            if t_name in TOPIC_TO_TOOL_KEY:
                detected.add(TOPIC_TO_TOOL_KEY[t_name])

        if repo.get("dockerfile") or repo.get("composeYml"):
            detected.add("docker")
        if repo.get("workflowsDir"):
            detected.add("actions")
        if repo.get("firebaseJson"):
            detected.add("firebase")
        if repo.get("supabaseDir"):
            detected.add("supabase")
        if repo.get("renderYaml"):
            detected.add("render")
        if repo.get("vercelJson"):
            detected.add("vercel")
        if repo.get("godotProj"):
            detected.add("godot")
        if repo.get("pubspecYaml"):
            detected.update({"dart", "flutter"})

        pkg_text = ((repo.get("pkgJson") or {}).get("text") or "").lower()
        if pkg_text:
            detected.add("node")
            pkg_patterns = {
                "react": r'"react(-native)?"\s*:',
                "nextjs": r'"next"\s*:',
                "expo": r'"expo"\s*:',
                "tailwind": r'"tailwindcss"\s*:',
                "vite": r'"vite"\s*:',
                "vue": r'"vue"\s*:',
                "svelte": r'"svelte"\s*:',
                "express": r'"express"\s*:',
                "socketio": r'"socket\.io(-client)?"\s*:',
                "prisma": r'"@?prisma/client"\s*:|"prisma"\s*:',
                "supabase": r'"@supabase/',
                "firebase": r'"firebase(-admin)?"\s*:',
                "mongodb": r'"(mongoose|mongodb)"\s*:',
                "postgres": r'"pg"\s*:',
                "mysql": r'"mysql2?"\s*:',
                "sqlite": r'"(better-sqlite3|sqlite3)"\s*:',
                "redis": r'"(ioredis|redis)"\s*:',
                "graphql": r'"(graphql|@apollo/client)"\s*:',
                "gemini": r'"(@google/genai|@google/generative-ai)"\s*:',
                "vitest": r'"vitest"\s*:',
                "playwright": r'"@?playwright',
            }
            for tool_key, pattern in pkg_patterns.items():
                if re.search(pattern, pkg_text):
                    detected.add(tool_key)

        py_text = "\n".join(
            filter(
                None,
                [
                    ((repo.get("reqTxt") or {}).get("text") or "").lower(),
                    ((repo.get("pyproject") or {}).get("text") or "").lower(),
                ],
            )
        )
        if py_text:
            py_patterns = {
                "django": r"\bdjango\b",
                "fastapi": r"\bfastapi\b",
                "flask": r"\bflask\b",
                "pytest": r"\bpytest\b",
                "playwright": r"\bplaywright\b",
                "postgres": r"\bpsycopg2?(-binary)?\b|\basyncpg\b",
                "mysql": r"\b(pymysql|mysqlclient|mysql-connector)\b",
                "redis": r"\bredis\b",
                "mongodb": r"\bpymongo\b|\bmotor\b",
                "supabase": r"\bsupabase\b",
                "firebase": r"\bfirebase[-_]admin\b",
                "gemini": r"\bgoogle[-_]genai\b|\bgoogle[-_]generativeai\b",
            }
            for tool_key, pattern in py_patterns.items():
                if re.search(pattern, py_text):
                    detected.add(tool_key)

        pom_text = ((repo.get("pomXml") or {}).get("text") or "").lower()
        if pom_text:
            detected.add("maven")
            if "spring-boot" in pom_text:
                detected.add("springboot")
            if "postgresql" in pom_text:
                detected.add("postgres")
            if "mysql" in pom_text:
                detected.add("mysql")

        gradle_text = "\n".join(
            filter(
                None,
                [
                    ((repo.get("gradle") or {}).get("text") or "").lower(),
                    ((repo.get("gradleKts") or {}).get("text") or "").lower(),
                ],
            )
        )
        if gradle_text:
            detected.add("gradle")
            if "org.springframework.boot" in gradle_text or "spring-boot" in gradle_text:
                detected.add("springboot")
            if "firebase" in gradle_text:
                detected.add("firebase")

    return sorted(detected)


def _graphql(query: str, variables: dict, token: str) -> dict:
    resp = requests.post(
        GRAPHQL_URL,
        json={"query": query, "variables": variables},
        headers={
            "Authorization": f"Bearer {token}",
            "Accept": "application/vnd.github+json",
        },
        timeout=25,
    )
    resp.raise_for_status()
    payload = resp.json()
    if "errors" in payload:
        raise RuntimeError(f"GraphQL error: {payload['errors']}")
    return payload["data"]


def _format_hour_12(h: int) -> str:
    """Convert 0..23 hour integer into compact 12-hour label like '10PM' or '2AM'."""
    h = h % 24
    if h == 0:
        return "12AM"
    if h < 12:
        return f"{h}AM"
    if h == 12:
        return "12PM"
    return f"{h - 12}PM"


def _compute_coding_rhythm(username: str, token: str, user_tz: timezone) -> str:
    """Analyze recent commit timestamps in local user_tz to determine coding persona and peak 4h window."""
    rhythm_query = """
    query($login: String!) {
      user(login: $login) {
        repositories(first: 15, ownerAffiliations: [OWNER, COLLABORATOR, ORGANIZATION_MEMBER], orderBy: {field: PUSHED_AT, direction: DESC}) {
          nodes {
            defaultBranchRef {
              target {
                ... on Commit {
                  history(first: 40) {
                    nodes {
                      committedDate
                      author {
                        user { login }
                      }
                    }
                  }
                }
              }
            }
          }
        }
      }
    }
    """
    hour_counts = [0] * 24
    try:
        data = _graphql(rhythm_query, {"login": username}, token)
        repos = (data.get("user") or {}).get("repositories", {}).get("nodes") or []
        login_lower = username.lower()
        for repo in repos:
            ref = (repo or {}).get("defaultBranchRef") or {}
            history = ((ref.get("target") or {}).get("history") or {}).get("nodes") or []
            for node in history:
                if not node:
                    continue
                author_user = ((node.get("author") or {}).get("user") or {}).get("login")
                if author_user and author_user.lower() != login_lower:
                    continue
                iso_str = node.get("committedDate")
                if not iso_str:
                    continue
                dt_utc = datetime.fromisoformat(str(iso_str).replace("Z", "+00:00"))
                local_h = dt_utc.astimezone(user_tz).hour
                hour_counts[local_h] += 1
    except Exception as exc:
        print(f"Rhythm GraphQL warning: {exc}")

    if sum(hour_counts) == 0:
        return "Night Owl · UTC+8"

    # Find the 4-hour sliding window with highest commit concentration
    best_start = 22
    best_sum = -1
    for h in range(24):
        win_sum = sum(hour_counts[(h + offset) % 24] for offset in range(4))
        if win_sum > best_sum:
            best_sum = win_sum
            best_start = h

    end_h = (best_start + 4) % 24
    window_label = f"{_format_hour_12(best_start)}-{_format_hour_12(end_h)}"

    if best_start in (20, 21, 22, 23, 0, 1, 2):
        persona = "Night Owl"
    elif best_start in (3, 4, 5, 6, 7):
        persona = "Early Bird"
    elif best_start in (8, 9, 10, 11, 12, 13, 14):
        persona = "Day Builder"
    else:
        persona = "Evening Coder"

    return f"{persona} · peaks {window_label}"


def fetch_and_update_stats(
    config_path: str | Path = "config.json",
    stats_path: str | Path = "data/stats.json",
) -> dict:
    """Query GitHub GraphQL & Traffic APIs and persist updated stats in data/stats.json."""
    config_path = Path(config_path)
    stats_path = Path(stats_path)
    stats_path.parent.mkdir(parents=True, exist_ok=True)

    cfg = json.loads(config_path.read_text(encoding="utf-8"))
    gh_cfg = cfg.get("github", {})
    username = gh_cfg.get("username", "Bochikoyy")
    repo_name = gh_cfg.get("repo", username)
    tz_hours = int(gh_cfg.get("timezone_offset_hours", 8))
    user_tz = timezone(timedelta(hours=tz_hours))

    existing: dict = {}
    if stats_path.exists():
        try:
            existing = json.loads(stats_path.read_text(encoding="utf-8"))
        except json.JSONDecodeError:
            existing = {}

    # Prefer STATS_TOKEN (PAT with traffic + private contrib access), fallback to automatic GITHUB_TOKEN
    token = os.environ.get("STATS_TOKEN") or os.environ.get("GITHUB_TOKEN")
    if not token:
        print("No STATS_TOKEN or GITHUB_TOKEN set; keeping existing data/stats.json")
        return existing

    # 1. Fetch account creation date, public repo stats, and owned non-fork repos (including private when STATS_TOKEN PAT is active)
    repo_fields = """
          totalCount
          nodes {
            name
            isPrivate
            stargazerCount
            languages(first: 12, orderBy: {field: SIZE, direction: DESC}) {
              edges { size node { name } }
            }
            repositoryTopics(first: 12) {
              nodes { topic { name } }
            }
            pkgJson: object(expression: "HEAD:package.json") { ... on Blob { text } }
            reqTxt: object(expression: "HEAD:requirements.txt") { ... on Blob { text } }
            pyproject: object(expression: "HEAD:pyproject.toml") { ... on Blob { text } }
            pomXml: object(expression: "HEAD:pom.xml") { ... on Blob { text } }
            gradle: object(expression: "HEAD:build.gradle") { ... on Blob { text } }
            gradleKts: object(expression: "HEAD:build.gradle.kts") { ... on Blob { text } }
            pubspecYaml: object(expression: "HEAD:pubspec.yaml") { __typename }
            godotProj: object(expression: "HEAD:project.godot") { __typename }
            dockerfile: object(expression: "HEAD:Dockerfile") { __typename }
            composeYml: object(expression: "HEAD:docker-compose.yml") { __typename }
            renderYaml: object(expression: "HEAD:render.yaml") { __typename }
            vercelJson: object(expression: "HEAD:vercel.json") { __typename }
            firebaseJson: object(expression: "HEAD:firebase.json") { __typename }
            supabaseDir: object(expression: "HEAD:supabase") { __typename }
            workflowsDir: object(expression: "HEAD:.github/workflows") { __typename }
          }
    """
    meta_query = f"""
    query($login: String!) {{
      user(login: $login) {{
        createdAt
        followers {{ totalCount }}
        publicRepos: repositories(privacy: PUBLIC, ownerAffiliations: [OWNER, COLLABORATOR, ORGANIZATION_MEMBER], first: 100) {{
          totalCount
          nodes {{ stargazerCount }}
        }}
        ownedNonFork: repositories(ownerAffiliations: [OWNER, COLLABORATOR, ORGANIZATION_MEMBER], isFork: false, first: 60, orderBy: {{field: PUSHED_AT, direction: DESC}}) {{
          {repo_fields}
        }}
      }}
    }}
    """
    viewer_query = f"""
    query {{
      viewer {{
        login
        ownedNonFork: repositories(ownerAffiliations: [OWNER, COLLABORATOR, ORGANIZATION_MEMBER], isFork: false, first: 60, orderBy: {{field: PUSHED_AT, direction: DESC}}) {{
          {repo_fields}
        }}
      }}
    }}
    """
    meta = _graphql(meta_query, {"login": username}, token)["user"]
    created_year = int(meta["createdAt"][:4])
    public_repo_nodes = meta["publicRepos"]["nodes"] or []
    public_repos = int(meta["publicRepos"]["totalCount"])
    followers = int(meta["followers"]["totalCount"])
    stars_earned = sum(int(repo.get("stargazerCount", 0)) for repo in public_repo_nodes)

    owned_block = meta["ownedNonFork"]
    private_repos_included = False
    try:
        viewer_data = _graphql(viewer_query, {}, token).get("viewer") or {}
        if str(viewer_data.get("login", "")).lower() == username.lower():
            owned_block = viewer_data["ownedNonFork"]
            private_repos_included = True
    except Exception as exc:
        print(f"Viewer private-repo scan unavailable (using public owned repos): {exc}")

    repos = owned_block.get("nodes") or []
    total_repos = int(owned_block.get("totalCount", public_repos))
    language_bytes: dict[str, int] = {}
    for repo in repos:
        for edge in ((repo.get("languages") or {}).get("edges") or []):
            language = edge["node"]["name"]
            language_bytes[language] = language_bytes.get(language, 0) + int(edge["size"])
    languages = [
        {"name": name, "size": size}
        for name, size in sorted(language_bytes.items(), key=lambda item: item[1], reverse=True)
    ]
    detected_tools = sorted(
        set(existing.get("detected_tools", [])) | set(_detect_tools_from_repos(repos, language_bytes))
    )

    now_local = datetime.now(user_tz)
    current_year = now_local.year

    # 2. Fetch contribution calendars across every active year for accurate all-time totals & streak
    year_query = """
    query($login: String!, $from: DateTime!, $to: DateTime!) {
      user(login: $login) {
        contributionsCollection(from: $from, to: $to) {
          contributionCalendar {
            totalContributions
            weeks {
              contributionDays {
                date
                contributionCount
              }
            }
          }
        }
      }
    }
    """

    daily_contribs: dict[str, int] = {}
    all_time_total = 0

    for yr in range(created_year, current_year + 1):
        dt_from = f"{yr}-01-01T00:00:00Z"
        dt_to = f"{yr}-12-31T23:59:59Z"
        cal = _graphql(year_query, {"login": username, "from": dt_from, "to": dt_to}, token)[
            "user"
        ]["contributionsCollection"]["contributionCalendar"]
        all_time_total += int(cal["totalContributions"])
        for wk in cal["weeks"]:
            for day in wk["contributionDays"]:
                daily_contribs[day["date"]] = int(day["contributionCount"])

    # Compute trailing 365-day contributions and streaks aligned to Cebu UTC+8 date
    today_str = now_local.strftime("%Y-%m-%d")
    yesterday_str = (now_local - timedelta(days=1)).strftime("%Y-%m-%d")
    cutoff_12m = (now_local - timedelta(days=365)).strftime("%Y-%m-%d")

    sorted_days = sorted(d for d in daily_contribs.keys() if d <= today_str)
    last_12m_total = sum(daily_contribs[d] for d in sorted_days if d >= cutoff_12m)

    # Longest streak across history
    longest_streak = 0
    running = 0
    prev_dt: datetime | None = None
    for d_str in sorted_days:
        c = daily_contribs[d_str]
        cur_dt = datetime.strptime(d_str, "%Y-%m-%d")
        if c > 0:
            if prev_dt is not None and (cur_dt - prev_dt).days == 1:
                running += 1
            else:
                running = 1
            longest_streak = max(longest_streak, running)
            prev_dt = cur_dt
        else:
            running = 0
            prev_dt = None

    # Current active streak (stays intact today even before first commit of the day if yesterday was active)
    current_streak = 0
    anchor_str = today_str if daily_contribs.get(today_str, 0) > 0 else yesterday_str
    cursor_dt = datetime.strptime(anchor_str, "%Y-%m-%d")
    while daily_contribs.get(cursor_dt.strftime("%Y-%m-%d"), 0) > 0:
        current_streak += 1
        cursor_dt -= timedelta(days=1)

    # 3. Fetch repository/profile traffic views (accumulated permanently across 14-day rolling windows)
    daily_views: dict[str, int] = dict(existing.get("daily_views", {}))
    daily_uniques: dict[str, int] = dict(existing.get("daily_uniques", {}))
    views_available = bool(existing.get("views_available", False))

    traffic_resp = requests.get(
        f"{REST_API_URL}/repos/{username}/{repo_name}/traffic/views",
        headers={
            "Authorization": f"Bearer {token}",
            "Accept": "application/vnd.github+json",
        },
        timeout=20,
    )
    if traffic_resp.status_code == 200:
        traffic_data = traffic_resp.json()
        views_available = True
        for entry in traffic_data.get("views", []):
            day_key = str(entry["timestamp"])[:10]
            daily_views[day_key] = max(int(entry.get("count", 0)), int(daily_views.get(day_key, 0)))
            daily_uniques[day_key] = max(int(entry.get("uniques", 0)), int(daily_uniques.get(day_key, 0)))

    total_views = int(existing.get("base_views", 0)) + sum(daily_views.values())
    total_uniques = int(existing.get("base_uniques", 0)) + sum(daily_uniques.values())

    # Format display strings cleanly for the profile card
    if created_year == current_year or all_time_total == last_12m_total:
        contribs_display = f"{all_time_total:,} contributions"
    else:
        contribs_display = f"{all_time_total:,} total · {last_12m_total:,} this yr"

    day_unit = "day" if current_streak == 1 else "days"
    streak_display = f"{current_streak} {day_unit} (best: {longest_streak})"
    rhythm_display = _compute_coding_rhythm(username, token, user_tz)

    result_body = {
        "all_time_contributions": all_time_total,
        "last_12m_contributions": last_12m_total,
        "created_year": created_year,
        "current_streak": current_streak,
        "longest_streak": longest_streak,
        "stars_earned": stars_earned,
        "languages": languages,
        "detected_tools": detected_tools,
        "rhythm": rhythm_display,
        "public_repos": public_repos,
        "total_repos": total_repos,
        "private_repos_included": private_repos_included,
        "followers": followers,
        "views_available": views_available,
        "total_views": total_views,
        "total_uniques": total_uniques,
        # Keep the calendar so the renderer can build a contribution-driven art piece.
        "daily_contributions": daily_contribs,
        "base_views": int(existing.get("base_views", 0)),
        "base_uniques": int(existing.get("base_uniques", 0)),
        "daily_views": daily_views,
        "daily_uniques": daily_uniques,
        "display": {
            "contribs": contribs_display,
            "streak": streak_display,
            "rhythm": rhythm_display,
            "views": f"{total_views:,} views" if views_available else None,
            "repos_fallback": (
                f"{public_repos} public · {total_repos} total"
                if private_repos_included and total_repos > public_repos
                else f"{public_repos} public repos"
            ),
        },
    }

    existing_body = {k: v for k, v in existing.items() if k != "updated_at"}
    prev_updated_at = str(existing.get("updated_at", ""))
    if existing_body == result_body and prev_updated_at[:10] == today_str:
        updated_at = prev_updated_at
    else:
        updated_at = now_local.isoformat(timespec="seconds")

    result = {"updated_at": updated_at, **result_body}

    stats_path.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(f"Updated stats in {stats_path}: {contribs_display} | {streak_display}")
    return result


if __name__ == "__main__":
    fetch_and_update_stats()
