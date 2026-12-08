#!/usr/bin/env python3
"""Generate Pixel Studio & Showcase GitHub Profile README SVG assets.

Uses only Python standard library so it runs both locally and inside
GitHub Actions without external dependencies.
"""

from __future__ import annotations

import base64
import datetime as dt
import hashlib
import html
import json
import os
import urllib.error
import urllib.request
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent.parent
ASSETS_DIR = ROOT / "assets"

USERNAME = os.environ.get("GITHUB_USERNAME", "varunsai-u")
FULL_NAME = "Varun Sai Upputuri"
TAGLINE_1 = "Python Full-Stack Developer | Python, FastAPI, PostgreSQL, JavaScript & React"
TAGLINE_2 = "Building backend APIs, clean web UIs, and AI-powered applications."
LOCATION_LABEL = "Hyderabad, India"
HYD_LAT = 17.3850
HYD_LON = 78.4867
IST = dt.timezone(dt.timedelta(hours=5, minutes=30))

# 5x7 crisp pixel font for the wall marquee sign
PIXEL_FONT: dict[str, list[str]] = {
    "A": ["01110", "10001", "10001", "11111", "10001", "10001", "10001"],
    "B": ["11110", "10001", "10001", "11110", "10001", "10001", "11110"],
    "C": ["01111", "10000", "10000", "10000", "10000", "10000", "01111"],
    "D": ["11110", "10001", "10001", "10001", "10001", "10001", "11110"],
    "E": ["11111", "10000", "10000", "11110", "10000", "10000", "11111"],
    "F": ["11111", "10000", "10000", "11110", "10000", "10000", "10000"],
    "G": ["01111", "10000", "10000", "10111", "10001", "10001", "01111"],
    "H": ["10001", "10001", "10001", "11111", "10001", "10001", "10001"],
    "I": ["11111", "00100", "00100", "00100", "00100", "00100", "11111"],
    "J": ["00111", "00010", "00010", "00010", "10010", "10010", "01100"],
    "K": ["10001", "10010", "10100", "11000", "10100", "10010", "10001"],
    "L": ["10000", "10000", "10000", "10000", "10000", "10000", "11111"],
    "M": ["10001", "11011", "10101", "10101", "10001", "10001", "10001"],
    "N": ["10001", "11001", "10101", "10011", "10001", "10001", "10001"],
    "O": ["01110", "10001", "10001", "10001", "10001", "10001", "01110"],
    "P": ["11110", "10001", "10001", "11110", "10000", "10000", "10000"],
    "Q": ["01110", "10001", "10001", "10001", "10101", "10010", "01101"],
    "R": ["11110", "10001", "10001", "11110", "10100", "10010", "10001"],
    "S": ["01111", "10000", "10000", "01110", "00001", "00001", "11110"],
    "T": ["11111", "00100", "00100", "00100", "00100", "00100", "00100"],
    "U": ["10001", "10001", "10001", "10001", "10001", "10001", "01110"],
    "V": ["10001", "10001", "10001", "10001", "10001", "01010", "00100"],
    "W": ["10001", "10001", "10001", "10101", "10101", "11011", "10001"],
    "X": ["10001", "10001", "01010", "00100", "01010", "10001", "10001"],
    "Y": ["10001", "10001", "01010", "00100", "00100", "00100", "00100"],
    "Z": ["11111", "00001", "00010", "00100", "01000", "10000", "11111"],
    " ": ["000", "000", "000", "000", "000", "000", "000"],
}

LANG_COLORS: dict[str, str] = {
    "Python": "#3572A5",
    "JavaScript": "#f1e05a",
    "TypeScript": "#3178c6",
    "HTML": "#e34c26",
    "CSS": "#563d7c",
    "PHP": "#4F5D95",
    "Java": "#b07219",
    "SQL": "#e38c00",
    "Shell": "#89e051",
}

PROJECT_PALETTES: list[tuple[str, str, str]] = [
    ("#2d2508", "#a16207", "#facc15"),  # Gold / Amber (carepulse)
    ("#2f0f0f", "#991b1b", "#ef4444"),  # Crimson / Red (crud-app)
    ("#152033", "#2b4c7e", "#60a5fa"),  # Slate / Blue (Feast-Flavour)
    ("#241038", "#6b21a8", "#c084fc"),  # Violet / Purple (landing-page)
]

DEFAULT_DATA: dict[str, Any] = {
    "followers": 1,
    "public_repos": 12,
    "total_stars": 0,
    "commits_count": 20,
    "prs_count": 2,
    "current_streak": 2,
    "best_streak": 2,
    "weather": "clear_night",
    "commits": [
        "portfolio: Add JavaScript skill, updated projects",
        "git-test: Initial commit",
        "nxtwave: Initial commit",
        "portfolio: updated resume 3",
        "portfolio: second resume update",
        "portfolio: updated resume",
        "carepulse: Add AI priority scoring",
        "varunsai-u: Add Pixel Studio profile",
    ],
    "languages": ["Python", "JavaScript", "HTML", "CSS", "PHP", "SQL"],
    "repos": [
        {
            "name": "carepulse",
            "slug": "carepulse",
            "description": "AI-powered patient health monitoring prototype built with FastAPI, PostgreSQL, and Azure OpenAI.",
            "stars": 0,
            "language": "JavaScript",
            "url": f"https://github.com/{USERNAME}/carepulse",
        },
        {
            "name": "crud-app",
            "slug": "crud-app",
            "description": "A simple full stack CRUD application using Spring Boot and HTML.",
            "stars": 0,
            "language": "HTML",
            "url": f"https://github.com/{USERNAME}/crud-app",
        },
        {
            "name": "Feast-Flavour",
            "slug": "feast-flavour",
            "description": "A project in progress.",
            "stars": 0,
            "language": "PHP",
            "url": f"https://github.com/{USERNAME}/Feast-Flavour",
        },
        {
            "name": "landing-page",
            "slug": "landing-page",
            "description": "A project in progress.",
            "stars": 0,
            "language": "CSS",
            "url": f"https://github.com/{USERNAME}/landing-page",
        },
    ],
    "heatmap": None,
}


def fetch_json(url: str, headers: dict[str, str] | None = None, body: bytes | None = None) -> Any:
    req = urllib.request.Request(url, data=body, headers=headers or {"User-Agent": "pixel-studio-readme"})
    with urllib.request.urlopen(req, timeout=12) as resp:
        return json.loads(resp.read().decode("utf-8"))


def detect_weather(now_ist: dt.datetime) -> str:
    is_day = 6 <= now_ist.hour < 18
    try:
        url = (
            f"https://api.open-meteo.com/v1/forecast?latitude={HYD_LAT}&longitude={HYD_LON}"
            "&current=weather_code,is_day"
        )
        res = fetch_json(url)
        cur = res.get("current", {})
        code = int(cur.get("weather_code", 0))
        is_day = bool(cur.get("is_day", 1 if is_day else 0))
        if code in (51, 53, 55, 61, 63, 65, 80, 81, 82, 95, 96, 99):
            return "rain_day" if is_day else "rain_night"
        if code in (2, 3, 45, 48):
            return "cloudy_day" if is_day else "cloudy_night"
        return "clear_day" if is_day else "clear_night"
    except Exception:
        return "clear_day" if is_day else "clear_night"


def compute_streaks(days: list[tuple[str, int]]) -> tuple[int, int]:
    """Compute (current_streak, best_streak) from sorted [(date, count), ...]."""
    best = 0
    run = 0
    for _, cnt in days:
        if cnt > 0:
            run += 1
            best = max(best, run)
        else:
            run = 0

    current = 0
    # Allow today to be 0 if yesterday had contributions
    idx = len(days) - 1
    if idx >= 0 and days[idx][1] == 0:
        idx -= 1
    while idx >= 0 and days[idx][1] > 0:
        current += 1
        idx -= 1
    return current, max(best, current)


def fetch_live_data(now_ist: dt.datetime) -> dict[str, Any]:
    data = json.loads(json.dumps(DEFAULT_DATA))
    data["weather"] = detect_weather(now_ist)

    token = os.environ.get("GITHUB_TOKEN", "").strip()
    gh_headers = {
        "User-Agent": "pixel-studio-readme",
        "Accept": "application/vnd.github+json",
    }
    if token:
        gh_headers["Authorization"] = f"Bearer {token}"

    try:
        user = fetch_json(f"https://api.github.com/users/{USERNAME}", headers=gh_headers)
        data["followers"] = int(user.get("followers", data["followers"]))
        data["public_repos"] = int(user.get("public_repos", data["public_repos"]))
    except Exception:
        pass

    try:
        repos = fetch_json(
            f"https://api.github.com/users/{USERNAME}/repos?sort=updated&per_page=30",
            headers=gh_headers,
        )
        non_self = [r for r in repos if not r.get("fork") and r.get("name") != USERNAME]
        data["total_stars"] = sum(int(r.get("stargazers_count", 0)) for r in repos)
        langs: list[str] = []
        for r in repos:
            lang = r.get("language")
            if lang and lang not in langs:
                langs.append(lang)
        if langs:
            data["languages"] = (langs + DEFAULT_DATA["languages"])[:6]
        if len(non_self) >= 4:
            ranked = sorted(
                non_self,
                key=lambda r: (
                    1 if r.get("description") else 0,
                    int(r.get("stargazers_count", 0)),
                    r.get("pushed_at", ""),
                ),
                reverse=True,
            )[:4]
            data["repos"] = [
                {
                    "name": r["name"],
                    "slug": r["name"].lower().replace("_", "-"),
                    "description": r.get("description") or "A project in progress.",
                    "stars": int(r.get("stargazers_count", 0)),
                    "language": r.get("language") or "Python",
                    "url": r["html_url"],
                }
                for r in ranked
            ]
    except Exception:
        pass

    try:
        events = fetch_json(
            f"https://api.github.com/users/{USERNAME}/events/public?per_page=30",
            headers=gh_headers,
        )
        commits: list[str] = []
        for ev in events:
            if ev.get("type") == "PushEvent":
                repo_short = ev.get("repo", {}).get("name", "").split("/")[-1]
                for c in ev.get("payload", {}).get("commits", []):
                    msg = c.get("message", "").splitlines()[0].strip()
                    if msg:
                        commits.append(f"{repo_short}: {msg}")
        if commits:
            data["commits"] = commits[:10]
    except Exception:
        pass

    if token:
        query = """
        query($login: String!) {
          user(login: $login) {
            pullRequests { totalCount }
            contributionsCollection {
              totalCommitContributions
              contributionCalendar {
                weeks {
                  contributionDays { date contributionCount }
                }
              }
            }
          }
        }
        """
        try:
            payload = json.dumps({"query": query, "variables": {"login": USERNAME}}).encode("utf-8")
            gql = fetch_json(
                "https://api.github.com/graphql",
                headers={**gh_headers, "Content-Type": "application/json"},
                body=payload,
            )
            u = gql.get("data", {}).get("user", {})
            cc = u.get("contributionsCollection", {})
            if cc:
                data["commits_count"] = int(cc.get("totalCommitContributions", data["commits_count"]))
                data["prs_count"] = int(u.get("pullRequests", {}).get("totalCount", data["prs_count"]))
                weeks = cc.get("contributionCalendar", {}).get("weeks", [])
                days = [
                    (d["date"], int(d["contributionCount"]))
                    for w in weeks
                    for d in w.get("contributionDays", [])
                ]
                if days:
                    cur, best = compute_streaks(days)
                    data["current_streak"] = cur
                    data["best_streak"] = best
                    data["heatmap"] = weeks[-36:]
        except Exception:
            pass

    return data


def render_pixel_text(text: str, cx: float, y: float, px: int = 3, color: str = "#1b1f2e") -> str:
    """Render uppercase string using 5x7 pixel bitmap rectangles centered at cx."""
    upper = text.upper()
    glyphs = [PIXEL_FONT.get(ch, PIXEL_FONT[" "]) for ch in upper]
    gap = 1
    total_cols = sum(len(g[0]) for g in glyphs) + gap * max(0, len(glyphs) - 1)
    start_x = cx - (total_cols * px) / 2
    rects: list[str] = []
    cur_col = 0
    for g in glyphs:
        w = len(g[0])
        for row_idx, row in enumerate(g):
            for col_idx, bit in enumerate(row):
                if bit == "1":
                    rx = start_x + (cur_col + col_idx) * px
                    ry = y + row_idx * px
                    rects.append(f'<rect x="{rx:.1f}" y="{ry:.1f}" width="{px}" height="{px}" fill="{color}" />')
        cur_col += w + gap
    return "\n    ".join(rects)


def render_pixel_studio(data: dict[str, Any], now_ist: dt.datetime) -> str:
    weather = data["weather"]
    is_day = weather.endswith("_day")
    sky_bg = "#3b82f6" if is_day else "#080d1a"
    sky_pane = "#60a5fa" if weather == "clear_day" else ("#475569" if "cloudy" in weather or "rain" in weather else "#0d1529")

    # Window sky details
    sky_details: list[str] = []
    if is_day:
        if weather == "clear_day":
            sky_details.append('<rect x="156" y="108" width="16" height="16" fill="#fde047" />')
            sky_details.append('<rect x="160" y="104" width="8" height="24" fill="#fde047" opacity="0.6" />')
            sky_details.append('<rect x="152" y="112" width="24" height="8" fill="#fde047" opacity="0.6" />')
        if "cloudy" in weather or "rain" in weather:
            sky_details.append('<rect x="66" y="114" width="38" height="12" fill="#cbd5e1" />')
            sky_details.append('<rect x="74" y="108" width="22" height="8" fill="#e2e8f0" />')
            sky_details.append('<rect x="136" y="128" width="42" height="12" fill="#94a3b8" />')
    else:
        stars = [(64, 112, "0s"), (86, 134, "0.6s"), (108, 110, "1.2s"), (70, 178, "0.4s"), (152, 166, "0.9s"), (180, 192, "1.5s")]
        for sx, sy, delay in stars:
            sky_details.append(
                f'<rect x="{sx}" y="{sy}" width="3" height="3" fill="#e2e8f0">'
                f'<animate attributeName="opacity" values="0.3;1;0.3" dur="2.6s" begin="{delay}" repeatCount="indefinite" />'
                f'</rect>'
            )
        # Pixel crescent moon
        sky_details.extend([
            '<rect x="156" y="112" width="12" height="15" fill="#fef08a" />',
            '<rect x="160" y="109" width="12" height="15" fill="#0d1529" />',
        ])
    if "rain" in weather:
        for rx, ry, delay in [(66, 145, "0s"), (92, 135, "0.3s"), (144, 148, "0.15s"), (172, 138, "0.45s")]:
            sky_details.append(
                f'<rect x="{rx}" y="{ry}" width="2" height="8" fill="#38bdf8" opacity="0.8">'
                f'<animateTransform attributeName="transform" type="translate" values="0 0; 0 42" dur="0.9s" begin="{delay}" repeatCount="indefinite" />'
                f'</rect>'
            )

    # Scrolling git commits inside monitor
    commits = data["commits"][:8]
    log_lines = ["$ git log --oneline"] + commits
    # Duplicate lines so seamless loop looks continuous
    all_lines = log_lines + log_lines
    commit_texts: list[str] = []
    for idx, line in enumerate(all_lines):
        y_pos = 148 + idx * 14
        trimmed = line[:30] + ("..." if len(line) > 30 else "")
        escaped = html.escape(trimmed)
        if trimmed.startswith("$ "):
            fill = "#e3b341"
            commit_texts.append(
                f'<text x="360" y="{y_pos}" fill="{fill}" font-family="\'SFMono-Regular\', Consolas, Menlo, monospace" font-size="9.5" font-weight="700">{escaped}</text>'
            )
        elif ":" in trimmed:
            repo, rest = trimmed.split(":", 1)
            commit_texts.append(
                f'<text x="360" y="{y_pos}" font-family="\'SFMono-Regular\', Consolas, Menlo, monospace" font-size="9">'
                f'<tspan fill="#79c0ff">{html.escape(repo)}:</tspan>'
                f'<tspan fill="#c9d1d9">{html.escape(rest)}</tspan></text>'
            )
        else:
            commit_texts.append(
                f'<text x="360" y="{y_pos}" fill="#c9d1d9" font-family="\'SFMono-Regular\', Consolas, Menlo, monospace" font-size="9">{escaped}</text>'
            )

    scroll_dist = len(log_lines) * 14

    # Bookshelf books (up to 6 language books)
    books_svg: list[str] = []
    langs = data["languages"][:6]
    book_heights = [32, 36, 28, 34, 30, 35]
    for i, lang in enumerate(langs):
        bx = 626 + i * 24
        bh = book_heights[i % len(book_heights)]
        by = 192 - bh
        color = LANG_COLORS.get(lang, "#58a6ff")
        books_svg.append(
            f'<rect x="{bx}" y="{by}" width="18" height="{bh}" fill="{color}" />'
            f'<rect x="{bx + 2}" y="{by + 4}" width="14" height="3" fill="#ffffff" opacity="0.35" />'
            f'<rect x="{bx + 15}" y="{by}" width="3" height="{bh}" fill="#000000" opacity="0.22" />'
        )

    # Wall stripes
    stripes = "\n    ".join(
        f'<rect x="{x}" y="0" width="16" height="292" fill="#1c2238" />'
        for x in range(0, 840, 32)
    )

    # Clock hands for Hyderabad IST
    minute_angle = now_ist.minute * 6
    hour_angle = ((now_ist.hour % 12) + now_ist.minute / 60.0) * 30

    marquee_pixels = render_pixel_text(FULL_NAME, cx=420, y=39, px=3, color="#1a1f2e")

    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 840 380" width="840" height="380" role="img" aria-label="{html.escape(FULL_NAME)} — Pixel Studio">
  <defs>
    <clipPath id="monitor-screen">
      <rect x="354" y="132" width="176" height="96" rx="2" />
    </clipPath>
    <clipPath id="window-glass">
      <rect x="54" y="102" width="144" height="110" />
    </clipPath>
    <linearGradient id="lamp-glow" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#fbbf24" stop-opacity="0.22" />
      <stop offset="100%" stop-color="#fbbf24" stop-opacity="0" />
    </linearGradient>
    <style>
      .scroll-group {{
        animation: scrollCommits 14s linear infinite;
      }}
      @keyframes scrollCommits {{
        0% {{ transform: translateY(0px); }}
        100% {{ transform: translateY(-{scroll_dist}px); }}
      }}
    </style>
  </defs>

  <!-- Room background & vertical striped wallpaper -->
  <rect width="840" height="292" fill="#161b2e" />
  <g shape-rendering="crispEdges">
    {stripes}
  </g>

  <!-- Baseboard & Wood Floor -->
  <g shape-rendering="crispEdges">
    <rect x="0" y="286" width="840" height="8" fill="#2a1b12" />
    <rect x="0" y="294" width="840" height="86" fill="#4f301d" />
    <rect x="0" y="314" width="840" height="2" fill="#3a2113" />
    <rect x="0" y="338" width="840" height="2" fill="#3a2113" />
    <rect x="0" y="362" width="840" height="2" fill="#3a2113" />
    <rect x="140" y="294" width="2" height="20" fill="#3a2113" />
    <rect x="420" y="316" width="2" height="22" fill="#3a2113" />
    <rect x="690" y="340" width="2" height="22" fill="#3a2113" />
  </g>

  <!-- Wall Banner / Name Marquee -->
  <g shape-rendering="crispEdges">
    <rect x="196" y="30" width="448" height="46" fill="#0d111b" opacity="0.55" />
    <rect x="192" y="26" width="448" height="46" fill="#3b2f24" />
    <rect x="196" y="30" width="440" height="38" fill="#f5efe0" />
    <rect x="196" y="30" width="440" height="3" fill="#ded5be" />
    {marquee_pixels}
  </g>

  <!-- Window showing Hyderabad weather -->
  <g shape-rendering="crispEdges">
    <rect x="46" y="94" width="160" height="126" fill="#3d271a" />
    <rect x="54" y="102" width="144" height="110" fill="{sky_bg}" />
  </g>
  <g clip-path="url(#window-glass)" shape-rendering="crispEdges">
    <rect x="54" y="102" width="144" height="110" fill="{sky_pane}" opacity="0.7" />
    {''.join(sky_details)}
  </g>
  <g shape-rendering="crispEdges">
    <!-- Window mullions -->
    <rect x="124" y="102" width="4" height="110" fill="#3d271a" />
    <rect x="54" y="155" width="144" height="4" fill="#3d271a" />
    <!-- Window sill -->
    <rect x="40" y="218" width="172" height="8" fill="#5c3b28" />
  </g>

  <!-- Potted Plant (Left) -->
  <g shape-rendering="crispEdges">
    <rect x="116" y="266" width="32" height="28" fill="#9a4d24" />
    <rect x="112" y="260" width="40" height="8" fill="#b45c2c" />
    <rect x="128" y="236" width="8" height="24" fill="#238636" />
    <rect x="116" y="242" width="14" height="10" fill="#2ea043" />
    <rect x="134" y="240" width="16" height="10" fill="#3fb950" />
    <rect x="122" y="228" width="18" height="10" fill="#3fb950" />
  </g>

  <!-- Desk & Monitor -->
  <g shape-rendering="crispEdges">
    <!-- Desk legs -->
    <rect x="276" y="256" width="14" height="68" fill="#462918" />
    <rect x="550" y="256" width="14" height="68" fill="#462918" />
    <!-- Desk top -->
    <rect x="260" y="244" width="320" height="12" fill="#704528" />
    <rect x="260" y="244" width="320" height="3" fill="#885736" />

    <!-- Desk lamp -->
    <rect x="290" y="238" width="22" height="6" fill="#2d333b" />
    <rect x="298" y="206" width="5" height="32" fill="#444c56" />
    <rect x="296" y="196" width="20" height="12" fill="#545d68" />
    <polygon points="310,208 348,244 282,244" fill="url(#lamp-glow)" />

    <!-- Monitor frame & stand -->
    <rect x="424" y="230" width="36" height="14" fill="#2b313c" />
    <rect x="408" y="240" width="68" height="4" fill="#3b4351" />
    <rect x="348" y="126" width="188" height="108" rx="3" fill="#222732" />
    <rect x="354" y="132" width="176" height="96" fill="#0d1117" />
  </g>

  <!-- Monitor Terminal Commits -->
  <g clip-path="url(#monitor-screen)">
    <g class="scroll-group">
      {''.join(commit_texts)}
    </g>
  </g>

  <!-- Coffee Mug & Steam -->
  <g shape-rendering="crispEdges">
    <rect x="546" y="226" width="16" height="18" fill="#e6edf3" />
    <rect x="562" y="230" width="5" height="10" fill="#e6edf3" />
    <rect x="562" y="232" width="3" height="6" fill="#161b2e" />
    <rect x="550" y="218" width="3" height="4" fill="#8b949e" opacity="0.6">
      <animate attributeName="y" values="220;210;220" dur="2.8s" repeatCount="indefinite" />
      <animate attributeName="opacity" values="0.6;0;0.6" dur="2.8s" repeatCount="indefinite" />
    </rect>
    <rect x="556" y="214" width="3" height="4" fill="#8b949e" opacity="0.5">
      <animate attributeName="y" values="216;206;216" dur="3.4s" repeatCount="indefinite" />
      <animate attributeName="opacity" values="0.5;0;0.5" dur="3.4s" repeatCount="indefinite" />
    </rect>
  </g>

  <!-- Chair (in front of desk) -->
  <g shape-rendering="crispEdges">
    <rect x="414" y="248" width="56" height="42" fill="#282f3c" />
    <rect x="418" y="252" width="48" height="34" fill="#323a4a" />
    <rect x="410" y="288" width="64" height="8" fill="#222732" />
    <rect x="438" y="296" width="8" height="24" fill="#3b4351" />
    <rect x="422" y="318" width="40" height="5" fill="#222732" />
  </g>

  <!-- Wall Clock (Hyderabad IST) -->
  <g>
    <circle cx="704" cy="98" r="24" fill="#2b2218" />
    <circle cx="704" cy="98" r="20" fill="#f5efe0" />
    <circle cx="704" cy="82" r="1.5" fill="#2b2218" />
    <circle cx="720" cy="98" r="1.5" fill="#2b2218" />
    <circle cx="704" cy="114" r="1.5" fill="#2b2218" />
    <circle cx="688" cy="98" r="1.5" fill="#2b2218" />
    <line x1="704" y1="98" x2="704" y2="87" stroke="#1f2430" stroke-width="2.5" stroke-linecap="round" transform="rotate({hour_angle:.1f} 704 98)" />
    <line x1="704" y1="98" x2="704" y2="82" stroke="#b91c1c" stroke-width="1.8" stroke-linecap="round" transform="rotate({minute_angle:.1f} 704 98)" />
    <circle cx="704" cy="98" r="2.2" fill="#1f2430" />
  </g>

  <!-- Bookshelf (Language books) -->
  <g shape-rendering="crispEdges">
    {''.join(books_svg)}
    <rect x="614" y="192" width="180" height="8" fill="#704528" />
    <rect x="624" y="200" width="8" height="8" fill="#462918" />
    <rect x="776" y="200" width="8" height="8" fill="#462918" />

    <!-- Lower shelf & decor -->
    <rect x="634" y="220" width="22" height="24" fill="#4f46e5" />
    <rect x="658" y="226" width="18" height="18" fill="#10b981" />
    <rect x="738" y="216" width="18" height="28" fill="#f59e0b" />
    <rect x="614" y="244" width="180" height="8" fill="#704528" />
    <rect x="624" y="252" width="8" height="8" fill="#462918" />
    <rect x="776" y="252" width="8" height="8" fill="#462918" />
  </g>

  <!-- Sleeping Orange Pixel Cat -->
  <g shape-rendering="crispEdges">
    <rect x="668" y="324" width="44" height="18" fill="#d97706" />
    <rect x="660" y="318" width="18" height="18" fill="#f59e0b" />
    <rect x="660" y="313" width="5" height="5" fill="#f59e0b" />
    <rect x="673" y="313" width="5" height="5" fill="#f59e0b" />
    <rect x="682" y="324" width="6" height="8" fill="#b45309" />
    <rect x="694" y="324" width="6" height="8" fill="#b45309" />
    <rect x="712" y="334" width="18" height="6" fill="#d97706" />
    <rect x="726" y="328" width="6" height="6" fill="#f59e0b" />
    <text x="662" y="306" fill="#8b949e" font-family="monospace" font-size="11" font-weight="700">z
      <animate attributeName="opacity" values="0.2;0.9;0.2" dur="2.5s" repeatCount="indefinite" />
    </text>
    <text x="674" y="294" fill="#8b949e" font-family="monospace" font-size="13" font-weight="700">Z
      <animate attributeName="opacity" values="0.9;0.2;0.9" dur="2.5s" repeatCount="indefinite" />
    </text>
  </g>

  <!-- Subtle corner badge -->
  <text x="826" y="368" text-anchor="end" fill="#9ca3af" opacity="0.55" font-family="'SFMono-Regular', Consolas, Menlo, monospace" font-size="9.5">Hyderabad · Pixel Studio</text>
</svg>
"""


def load_avatar_data_uri() -> str:
    avatar_path = ASSETS_DIR / "avatar.jpg"
    if not avatar_path.exists():
        return ""
    encoded = base64.b64encode(avatar_path.read_bytes()).decode("ascii")
    return f"data:image/jpeg;base64,{encoded}"


def render_about_card(data: dict[str, Any]) -> str:
    avatar_uri = load_avatar_data_uri()
    meta_line = (
        f"{LOCATION_LABEL} · {data['followers']} followers · "
        f"{data['public_repos']} repositories · ★ {data['total_stars']} stars"
    )
    avatar_el = (
        f'<image href="{avatar_uri}" x="702" y="24" width="110" height="110" preserveAspectRatio="xMidYMid slice" clip-path="url(#avatar-clip)" />'
        if avatar_uri
        else '<rect x="702" y="24" width="110" height="110" fill="#1e293b" />'
    )

    stats = [
        (str(data["commits_count"]), "COMMITS", 36),
        (str(data["prs_count"]), "PULL REQS", 246),
        (str(data["total_stars"]), "STARS", 456),
        (f"{data['best_streak']}D", "BEST STREAK", 666),
    ]
    stat_items = "\n  ".join(
        f'<text x="{x}" y="226" fill="#f0f6fc" font-family="\'SFMono-Regular\', Consolas, Menlo, monospace" font-size="24" font-weight="700">{html.escape(val)}</text>\n'
        f'  <text x="{x}" y="246" fill="#8b949e" font-family="\'SFMono-Regular\', Consolas, Menlo, monospace" font-size="11" letter-spacing="1.2">{html.escape(label)}</text>'
        for val, label, x in stats
    )

    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 840 270" width="840" height="270" role="img" aria-label="About {html.escape(FULL_NAME)} and GitHub Stats">
  <defs>
    <clipPath id="avatar-clip">
      <rect x="702" y="24" width="110" height="110" rx="6" />
    </clipPath>
  </defs>

  <!-- About Card -->
  <rect x="1" y="1" width="838" height="162" rx="10" fill="#11161d" stroke="#222933" stroke-width="1.2" />
  <text x="28" y="34" fill="#3fb950" font-family="'SFMono-Regular', Consolas, Menlo, monospace" font-size="12" font-weight="700" letter-spacing="1.2">&gt; ABOUT</text>
  <text x="28" y="66" fill="#f0f6fc" font-family="Inter, -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif" font-size="22" font-weight="700">{html.escape(FULL_NAME)}</text>
  <text x="28" y="92" fill="#c9d1d9" font-family="Inter, -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif" font-size="13">{html.escape(TAGLINE_1)}</text>
  <text x="28" y="111" fill="#c9d1d9" font-family="Inter, -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif" font-size="13">{html.escape(TAGLINE_2)}</text>
  <text x="28" y="140" fill="#8b949e" font-family="'SFMono-Regular', Consolas, Menlo, monospace" font-size="11.5">{html.escape(meta_line)}</text>

  <!-- Avatar Frame -->
  <rect x="700" y="22" width="114" height="114" rx="8" fill="#161b22" stroke="#30363d" stroke-width="1.5" />
  {avatar_el}

  <!-- Stats Card -->
  <rect x="1" y="180" width="838" height="88" rx="10" fill="#11161d" stroke="#222933" stroke-width="1.2" />
  {stat_items}
</svg>
"""


def render_projects_header() -> str:
    return """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 840 34" width="840" height="34" role="img" aria-label="Projects">
  <text x="2" y="23" fill="#3fb950" font-family="'SFMono-Regular', Consolas, Menlo, monospace" font-size="16" font-weight="700" letter-spacing="1.5">&gt; PROJECTS</text>
  <line x1="138" y1="18" x2="838" y2="18" stroke="#222933" stroke-width="1.5" stroke-dasharray="4 4" />
</svg>
"""


def render_identicon(seed: str, bg: str, mid: str, fg: str, x0: int, y0: int) -> str:
    digest = hashlib.md5(seed.encode("utf-8")).digest()
    cell = 11
    pad = 8
    rects = [f'<rect x="{x0}" y="{y0}" width="72" height="72" rx="8" fill="{bg}" />']
    for row in range(5):
        for col in range(3):
            bit = (digest[row] >> col) & 1
            if bit:
                color = fg if (row + col) % 2 == 0 else mid
                for c in {col, 4 - col}:
                    rx = x0 + pad + c * cell
                    ry = y0 + pad + row * cell
                    rects.append(f'<rect x="{rx}" y="{ry}" width="{cell}" height="{cell}" fill="{color}" />')
    return "\n  ".join(rects)


def wrap_text(text: str, width: int = 38, max_lines: int = 3) -> list[str]:
    words = text.split()
    lines: list[str] = []
    cur = ""
    for w in words:
        candidate = f"{cur} {w}".strip()
        if len(candidate) <= width:
            cur = candidate
        else:
            if cur:
                lines.append(cur)
            cur = w
            if len(lines) == max_lines:
                break
    if cur and len(lines) < max_lines:
        lines.append(cur)
    if len(lines) == max_lines and len(" ".join(words)) > sum(len(l) for l in lines):
        lines[-1] = lines[-1][: max(0, width - 3)].rstrip() + "..."
    return lines or ["A project in progress."]


def render_project_card(repo: dict[str, Any], palette: tuple[str, str, str]) -> str:
    bg, mid, fg = palette
    identicon = render_identicon(repo["name"], bg, mid, fg, x0=20, y0=24)
    desc_lines = wrap_text(repo["description"], width=40, max_lines=3)
    desc_svg = "\n  ".join(
        f'<text x="112" y="{66 + i * 18}" fill="#8b949e" font-family="Inter, -apple-system, BlinkMacSystemFont, \'Segoe UI\', Roboto, sans-serif" font-size="12.5">{html.escape(line)}</text>'
        for i, line in enumerate(desc_lines)
    )
    lang = repo.get("language") or "Python"
    lang_color = LANG_COLORS.get(lang, "#58a6ff")
    stars = repo.get("stars", 0)
    dot_cx = 390 - len(lang) * 7 - 12

    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 412 164" width="412" height="164" role="img" aria-label="{html.escape(repo['name'])}">
  <rect x="1" y="1" width="410" height="162" rx="10" fill="#11161d" stroke="#222933" stroke-width="1.2" />
  <g shape-rendering="crispEdges">
    {identicon}
  </g>
  <text x="112" y="42" fill="#f0f6fc" font-family="'SFMono-Regular', Consolas, Menlo, monospace" font-size="15.5" font-weight="700">{html.escape(repo['name'])}</text>
  {desc_svg}
  <text x="22" y="142" fill="#3fb950" font-family="'SFMono-Regular', Consolas, Menlo, monospace" font-size="12" font-weight="700">★ {stars}</text>
  <circle cx="{dot_cx}" cy="138" r="5" fill="{lang_color}" />
  <text x="390" y="142" text-anchor="end" fill="#c9d1d9" font-family="'SFMono-Regular', Consolas, Menlo, monospace" font-size="11.5">{html.escape(lang)}</text>
</svg>
"""


def render_activity_card(data: dict[str, Any]) -> str:
    weeks = data.get("heatmap")
    cells: list[str] = []
    levels = ["#161b22", "#0e4429", "#006d32", "#26a641", "#39d353"]

    if weeks:
        for w_idx, w in enumerate(weeks[-36:]):
            for d_idx, day in enumerate(w.get("contributionDays", [])[:7]):
                cnt = int(day.get("contributionCount", 0))
                lvl = 0 if cnt == 0 else (1 if cnt <= 2 else (2 if cnt <= 5 else (3 if cnt <= 9 else 4)))
                cx = 28 + w_idx * 14
                cy = 56 + d_idx * 14
                cells.append(f'<rect x="{cx}" y="{cy}" width="11" height="11" rx="2" fill="{levels[lvl]}" />')
    else:
        # Clean representative heatmap matching recent activity
        active = {
            (22, 1): 2, (22, 3): 1,
            (24, 2): 2, (25, 4): 1,
            (28, 1): 3, (29, 2): 2,
            (32, 3): 2, (33, 5): 1,
            (35, 1): 3, (35, 2): 4,
        }
        for w_idx in range(36):
            for d_idx in range(7):
                lvl = active.get((w_idx, d_idx), 0)
                cx = 28 + w_idx * 14
                cy = 56 + d_idx * 14
                cells.append(f'<rect x="{cx}" y="{cy}" width="11" height="11" rx="2" fill="{levels[lvl]}" />')

    cur_streak = data["current_streak"]
    best_streak = data["best_streak"]

    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 840 176" width="840" height="176" role="img" aria-label="GitHub Activity and Streaks">
  <rect x="1" y="1" width="838" height="174" rx="10" fill="#11161d" stroke="#222933" stroke-width="1.2" />
  <text x="28" y="34" fill="#3fb950" font-family="'SFMono-Regular', Consolas, Menlo, monospace" font-size="12" font-weight="700" letter-spacing="1.2">&gt; ACTIVITY</text>
  {''.join(cells)}

  <line x1="560" y1="48" x2="560" y2="152" stroke="#222933" stroke-width="1" />
  <text x="590" y="72" fill="#8b949e" font-family="'SFMono-Regular', Consolas, Menlo, monospace" font-size="11" letter-spacing="1.1">CURRENT STREAK</text>
  <text x="590" y="96" fill="#f0f6fc" font-family="Inter, -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif" font-size="20" font-weight="700">{cur_streak} days</text>
  <text x="590" y="126" fill="#8b949e" font-family="'SFMono-Regular', Consolas, Menlo, monospace" font-size="11" letter-spacing="1.1">BEST STREAK</text>
  <text x="590" y="150" fill="#f0f6fc" font-family="Inter, -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif" font-size="20" font-weight="700">{best_streak} days</text>
</svg>
"""


def render_readme(repos: list[dict[str, Any]]) -> str:
    links_html = "\n".join(
        f'  <a href="{html.escape(r["url"])}"><img src="./assets/project-{i + 1}.svg" alt="{html.escape(r["name"])}" width="49%" /></a>'
        + ("<br />" if i == 1 else "")
        for i, r in enumerate(repos[:4])
    )
    return f"""<div align="center">
  <a href="https://varun-sai-upputuri-portfolio.vercel.app/">
    <img src="./assets/pixel-studio.svg" alt="{FULL_NAME} — Pixel Studio" width="100%" />
  </a>
</div>

<p align="left">
  <sub>The window shows the weather in Hyderabad, India right now. The monitor scrolls my latest commits; the shelf holds a book for each language I write.</sub>
</p>

<p align="left">
  <a href="https://github.com/{USERNAME}">GitHub</a> ·
  <a href="https://varun-sai-upputuri-portfolio.vercel.app/">Website</a> ·
  <a href="https://www.linkedin.com/in/varun-sai-upputuri/">LinkedIn</a> ·
  <a href="https://varun-sai-upputuri-portfolio.vercel.app/assets/Varun_Sai_Upputuri_Resume.pdf">Resume</a> ·
  <a href="mailto:varunsaiupputuri@gmail.com">Email</a>
</p>

<div align="center">
  <img src="./assets/about-card.svg" alt="About {FULL_NAME} and Stats" width="100%" />
</div>

<br />

<div align="center">
  <img src="./assets/projects-header.svg" alt="Projects" width="100%" />
</div>

<p align="center">
{links_html}
</p>

<br />

<div align="center">
  <img src="./assets/activity-card.svg" alt="GitHub Activity and Streaks" width="100%" />
</div>
"""


def main() -> None:
    ASSETS_DIR.mkdir(parents=True, exist_ok=True)
    now_ist = dt.datetime.now(IST)
    data = fetch_live_data(now_ist)

    (ASSETS_DIR / "pixel-studio.svg").write_text(render_pixel_studio(data, now_ist), encoding="utf-8")
    (ASSETS_DIR / "about-card.svg").write_text(render_about_card(data), encoding="utf-8")
    (ASSETS_DIR / "projects-header.svg").write_text(render_projects_header(), encoding="utf-8")
    for idx, repo in enumerate(data["repos"][:4]):
        svg = render_project_card(repo, PROJECT_PALETTES[idx % len(PROJECT_PALETTES)])
        (ASSETS_DIR / f"project-{idx + 1}.svg").write_text(svg, encoding="utf-8")
    (ASSETS_DIR / "activity-card.svg").write_text(render_activity_card(data), encoding="utf-8")
    (ROOT / "README.md").write_text(render_readme(data["repos"][:4]), encoding="utf-8")
    print(f"Generated README.md and SVG assets in {ASSETS_DIR} (weather={data['weather']})")


if __name__ == "__main__":
    main()
