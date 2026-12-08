"""Fetch live GitHub contributions, UTC+8 streak, and persistent profile views via GitHub APIs."""

from __future__ import annotations
from datetime import datetime, timedelta, timezone
import json
import os
from pathlib import Path
import requests


GRAPHQL_URL = "https://api.github.com/graphql"
REST_API_URL = "https://api.github.com"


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

    # 1. Fetch account creation date and public repository count
    meta_query = """
    query($login: String!) {
      user(login: $login) {
        createdAt
        repositories(privacy: PUBLIC) { totalCount }
        followers { totalCount }
      }
    }
    """
    meta = _graphql(meta_query, {"login": username}, token)["user"]
    created_year = int(meta["createdAt"][:4])
    public_repos = int(meta["repositories"]["totalCount"])
    followers = int(meta["followers"]["totalCount"])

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

    result = {
        "updated_at": now_local.isoformat(timespec="seconds"),
        "all_time_contributions": all_time_total,
        "last_12m_contributions": last_12m_total,
        "current_streak": current_streak,
        "longest_streak": longest_streak,
        "public_repos": public_repos,
        "followers": followers,
        "views_available": views_available,
        "total_views": total_views,
        "total_uniques": total_uniques,
        "base_views": int(existing.get("base_views", 0)),
        "base_uniques": int(existing.get("base_uniques", 0)),
        "daily_views": daily_views,
        "daily_uniques": daily_uniques,
        "display": {
            "contribs": contribs_display,
            "streak": streak_display,
            "views": f"{total_views:,} views" if views_available else None,
            "repos_fallback": f"{public_repos} public repos",
        },
    }

    stats_path.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(f"Updated stats in {stats_path}: {contribs_display} | {streak_display}")
    return result


if __name__ == "__main__":
    fetch_and_update_stats()
