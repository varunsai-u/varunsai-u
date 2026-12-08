#!/usr/bin/env python3
"""Generate 100% pixelated Pixel Studio & Showcase GitHub Profile README assets.

Uses only Python standard library so it runs both locally and inside
GitHub Actions without external dependencies. Every visible letter and word
is rendered as crisp pixel-bitmap SVG geometry (zero non-pixel font fallback).
"""

from __future__ import annotations

import datetime as dt
import html
import json
import os
import urllib.request
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent.parent
ASSETS_DIR = ROOT / "assets"

USERNAME = os.environ.get("GITHUB_USERNAME", "varunsai-u")
FULL_NAME = "Varun Sai Upputuri"
ROLE_TITLE = "Full Stack Developer"
TAGLINE_1 = "Python Full-Stack Developer | FastAPI | PostgreSQL | React"
TAGLINE_2 = "Building backend APIs, clean web UIs & AI-powered applications"
LOCATION_LABEL = "Hyderabad, India"
HYD_LAT = 17.3850
HYD_LON = 78.4867
IST = dt.timezone(dt.timedelta(hours=5, minutes=30))

# 5x7 crisp pixel bitmap font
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
    "0": ["01110", "10001", "10011", "10101", "11001", "10001", "01110"],
    "1": ["00100", "01100", "00100", "00100", "00100", "00100", "01110"],
    "2": ["01110", "10001", "00001", "00110", "01000", "10000", "11111"],
    "3": ["11110", "00001", "00001", "01110", "00001", "00001", "11110"],
    "4": ["00010", "00110", "01010", "10010", "11111", "00010", "00010"],
    "5": ["11111", "10000", "11110", "00001", "00001", "10001", "01110"],
    "6": ["01110", "10000", "10000", "11110", "10001", "10001", "01110"],
    "7": ["11111", "00001", "00010", "00100", "01000", "01000", "01000"],
    "8": ["01110", "10001", "10001", "01110", "10001", "10001", "01110"],
    "9": ["01110", "10001", "10001", "01111", "00001", "00001", "01110"],
    ">": ["10000", "01000", "00100", "00010", "00100", "01000", "10000"],
    "<": ["00010", "00100", "01000", "10000", "01000", "00100", "00010"],
    "+": ["00000", "00100", "00100", "11111", "00100", "00100", "00000"],
    "-": ["00000", "00000", "00000", "11111", "00000", "00000", "00000"],
    "_": ["00000", "00000", "00000", "00000", "00000", "00000", "11111"],
    ".": ["00000", "00000", "00000", "00000", "00000", "01100", "01100"],
    ",": ["00000", "00000", "00000", "00000", "00110", "00100", "01000"],
    "|": ["00100", "00100", "00100", "00100", "00100", "00100", "00100"],
    "&": ["01100", "10010", "10100", "01000", "10101", "10010", "01101"],
    "·": ["00000", "00000", "00000", "00100", "00000", "00000", "00000"],
    ":": ["00000", "01100", "01100", "00000", "01100", "01100", "00000"],
    "/": ["00001", "00010", "00010", "00100", "01000", "01000", "10000"],
    "$": ["00100", "01111", "10100", "01110", "00101", "11110", "00100"],
    " ": ["000", "000", "000", "000", "000", "000", "000"],
}

# Compact 3x5 pixel font for small category labels
PIXEL_FONT_3X5: dict[str, list[str]] = {
    "A": ["010", "101", "111", "101", "101"],
    "B": ["110", "101", "110", "101", "110"],
    "C": ["011", "100", "100", "100", "011"],
    "D": ["110", "101", "101", "101", "110"],
    "E": ["111", "100", "110", "100", "111"],
    "F": ["111", "100", "110", "100", "100"],
    "G": ["011", "100", "101", "101", "011"],
    "H": ["101", "101", "111", "101", "101"],
    "I": ["111", "010", "010", "010", "111"],
    "J": ["001", "001", "001", "101", "010"],
    "K": ["101", "101", "110", "101", "101"],
    "L": ["100", "100", "100", "100", "111"],
    "M": ["101", "111", "111", "101", "101"],
    "N": ["111", "101", "101", "101", "101"],
    "O": ["111", "101", "101", "101", "111"],
    "P": ["111", "101", "111", "100", "100"],
    "Q": ["111", "101", "101", "111", "001"],
    "R": ["110", "101", "110", "101", "101"],
    "S": ["011", "100", "010", "001", "110"],
    "T": ["111", "010", "010", "010", "010"],
    "U": ["101", "101", "101", "101", "111"],
    "V": ["101", "101", "101", "101", "010"],
    "W": ["101", "101", "111", "111", "101"],
    "X": ["101", "101", "010", "101", "101"],
    "Y": ["101", "101", "010", "010", "010"],
    "Z": ["111", "001", "010", "100", "111"],
    "&": ["010", "101", "010", "101", "011"],
    ",": ["000", "000", "000", "010", "100"],
    ">": ["100", "010", "001", "010", "100"],
    " ": ["00", "00", "00", "00", "00"],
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

DEFAULT_DATA: dict[str, Any] = {
    "followers": 1,
    "public_repos": 12,
    "total_stars": 0,
    "commits_count": 20,
    "prs_count": 2,
    "best_streak": 2,
    "weather": "clear_night",
    "commits": [
        "portfolio: Add JavaScript skill",
        "git-test: Initial commit",
        "nxtwave: Initial commit",
        "portfolio: updated resume 3",
        "portfolio: second resume",
        "portfolio: updated resume",
        "carepulse: AI priority score",
        "varunsai-u: Pixel Studio",
    ],
    "languages": ["Python", "JavaScript", "HTML", "CSS", "PHP", "SQL"],
}

# 8x8 pixel-art icons for skill tags (1.5px or 2px pixel blocks -> 16x16 icon!)
SKILL_CATEGORIES: list[tuple[str, list[tuple[str, str, str]]]] = [
    (
        "LANGUAGES",
        [
            ("PYTHON", "#FFD43B", "python"),
            ("SQL", "#5EEAD4", "db"),
            ("JAVASCRIPT", "#F7DF1E", "js"),
            ("HTML5", "#E34F26", "code"),
            ("CSS3", "#38BDF8", "grid"),
        ],
    ),
    (
        "BACKEND & DATABASES",
        [
            ("FASTAPI", "#10B981", "bolt"),
            ("POSTGRESQL", "#60A5FA", "db"),
            ("SQLALCHEMY", "#EF4444", "link"),
            ("REST APIS", "#3FB950", "api"),
            ("JWT AUTH", "#F472B6", "key"),
        ],
    ),
    (
        "AI & VECTOR SEARCH",
        [
            ("GOOGLE ADK", "#60A5FA", "spark"),
            ("GEMINI", "#A78BFA", "spark"),
            ("AZURE OPENAI", "#38BDF8", "cloud"),
            ("QDRANT", "#F43F5E", "cube"),
        ],
    ),
    (
        "FRONTEND, CLOUD & TOOLS",
        [
            ("REACT", "#61DAFB", "atom"),
            ("AZURE", "#38BDF8", "cloud"),
            ("VERCEL", "#F0F6FC", "tri"),
            ("GIT", "#F97316", "branch"),
            ("POSTMAN", "#FB923C", "rocket"),
        ],
    ),
]

PIXEL_ICONS_8X8: dict[str, list[str]] = {
    "python": [
        "00111100",
        "01101110",
        "01111110",
        "11110000",
        "00001111",
        "01111110",
        "01110110",
        "00111100",
    ],
    "db": [
        "01111110",
        "11111111",
        "10000001",
        "11111111",
        "10000001",
        "11111111",
        "10000001",
        "01111110",
    ],
    "js": [
        "11111111",
        "11111111",
        "11111111",
        "11010111",
        "11010100",
        "11010111",
        "10110001",
        "11111111",
    ],
    "code": [
        "00100100",
        "01000010",
        "10001001",
        "01001010",
        "00110100",
        "00100000",
        "01000000",
        "00000000",
    ],
    "grid": [
        "11100111",
        "11100111",
        "11100111",
        "00000000",
        "11100111",
        "11100111",
        "11100111",
        "00000000",
    ],
    "bolt": [
        "00011100",
        "00111000",
        "01110000",
        "11111110",
        "00011100",
        "00111000",
        "01100000",
        "10000000",
    ],
    "link": [
        "00111100",
        "01000010",
        "01001100",
        "00111100",
        "00110010",
        "01000010",
        "00111100",
        "00000000",
    ],
    "api": [
        "00111100",
        "01000010",
        "10100101",
        "10111101",
        "10100101",
        "01000010",
        "00111100",
        "00000000",
    ],
    "key": [
        "01110000",
        "10001000",
        "10001000",
        "01111111",
        "00000101",
        "00000100",
        "00000000",
        "00000000",
    ],
    "spark": [
        "00011000",
        "00011000",
        "00111100",
        "11111111",
        "11111111",
        "00111100",
        "00011000",
        "00011000",
    ],
    "cloud": [
        "00011100",
        "00111110",
        "01111111",
        "11111111",
        "11111111",
        "01111110",
        "00000000",
        "00000000",
    ],
    "cube": [
        "00111100",
        "01111110",
        "11011011",
        "11111111",
        "11100111",
        "11100111",
        "01111110",
        "00111100",
    ],
    "atom": [
        "00100100",
        "01011010",
        "10000001",
        "01011010",
        "01011010",
        "10000001",
        "01011010",
        "00100100",
    ],
    "tri": [
        "00011000",
        "00111100",
        "00111100",
        "01111110",
        "01111110",
        "11111111",
        "11111111",
        "00000000",
    ],
    "branch": [
        "01100110",
        "01100110",
        "01100100",
        "01111000",
        "01100000",
        "01100000",
        "01100000",
        "00000000",
    ],
    "rocket": [
        "00011000",
        "00111100",
        "01100110",
        "01111110",
        "11111111",
        "10111101",
        "00100100",
        "01000010",
    ],
    "github": [
        "01100110",
        "11111111",
        "11111111",
        "11011011",
        "11111111",
        "01111110",
        "00111100",
        "01100110",
    ],
    "linkedin": [
        "11111111",
        "10100001",
        "10000001",
        "10101111",
        "10101001",
        "10101001",
        "10101001",
        "11111111",
    ],
    "globe": [
        "00111100",
        "01011010",
        "11111111",
        "10011001",
        "10011001",
        "11111111",
        "01011010",
        "00111100",
    ],
    "doc": [
        "01111100",
        "01000110",
        "01011010",
        "01000010",
        "01011110",
        "01000010",
        "01111110",
        "00000000",
    ],
    "mail": [
        "11111111",
        "11000011",
        "10100101",
        "10011001",
        "10000001",
        "10000001",
        "11111111",
        "00000000",
    ],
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


def compute_best_streak(days: list[tuple[str, int]]) -> int:
    best = 0
    run = 0
    for _, cnt in days:
        if cnt > 0:
            run += 1
            best = max(best, run)
        else:
            run = 0
    return best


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
        data["total_stars"] = sum(int(r.get("stargazers_count", 0)) for r in repos)
        langs: list[str] = []
        for r in repos:
            lang = r.get("language")
            if lang and lang not in langs:
                langs.append(lang)
        if langs:
            data["languages"] = (langs + DEFAULT_DATA["languages"])[:6]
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
                    data["best_streak"] = compute_best_streak(days)
        except Exception:
            pass

    return data


def layout_pixel_chars(text: str, cx: float, y: float, px: int, align: str = "center") -> list[tuple[float, str, int]]:
    upper = text.upper()
    glyphs = [PIXEL_FONT.get(ch, PIXEL_FONT[" "]) for ch in upper]
    gap = 1
    total_cols = sum(len(g[0]) for g in glyphs) + gap * max(0, len(glyphs) - 1)
    if align == "center":
        start_x = cx - (total_cols * px) / 2
    elif align == "left":
        start_x = cx
    else:
        start_x = cx - total_cols * px

    positions: list[tuple[float, str, int]] = []
    cur_col = 0
    for ch, g in zip(upper, glyphs):
        w_cols = len(g[0])
        positions.append((start_x + cur_col * px, ch, w_cols))
        cur_col += w_cols + gap
    return positions


def text_pixel_width(text: str, px: int = 2, font_map: dict[str, list[str]] | None = None) -> int:
    fmap = font_map or PIXEL_FONT
    upper = text.upper()
    glyphs = [fmap.get(ch, fmap[" "]) for ch in upper]
    total_cols = sum(len(g[0]) for g in glyphs) + max(0, len(glyphs) - 1)
    return total_cols * px


def render_pixel_text(
    text: str,
    x: float,
    y: float,
    px: int = 3,
    color: str = "#1a1f2e",
    align: str = "center",
) -> str:
    """Render static pixelated text using 5x7 bitmap rectangles."""
    rects: list[str] = []
    for char_x, ch, _ in layout_pixel_chars(text, x, y, px, align=align):
        g = PIXEL_FONT.get(ch, PIXEL_FONT[" "])
        for r_idx, row in enumerate(g):
            for c_idx, bit in enumerate(row):
                if bit == "1":
                    rx = char_x + c_idx * px
                    ry = y + r_idx * px
                    rects.append(f'<rect x="{rx:.1f}" y="{ry:.1f}" width="{px}" height="{px}" fill="{color}" />')
    return "\n    ".join(rects)


def render_pixel_text_3x5(
    text: str,
    x: float,
    y: float,
    px: int = 2,
    color: str = "#8b949e",
) -> str:
    """Render compact 3x5 pixel bitmap text left-aligned."""
    upper = text.upper()
    rects: list[str] = []
    cur_col = 0
    for ch in upper:
        g = PIXEL_FONT_3X5.get(ch, PIXEL_FONT_3X5[" "])
        w_cols = len(g[0])
        for r_idx, row in enumerate(g):
            for c_idx, bit in enumerate(row):
                if bit == "1":
                    rx = x + (cur_col + c_idx) * px
                    ry = y + r_idx * px
                    rects.append(f'<rect x="{rx:.1f}" y="{ry:.1f}" width="{px}" height="{px}" fill="{color}" />')
        cur_col += w_cols + 1
    return "\n    ".join(rects)


def render_pixel_icon(icon_name: str, x: float, y: float, px: int = 2, color: str = "#f0f6fc") -> str:
    grid = PIXEL_ICONS_8X8.get(icon_name, PIXEL_ICONS_8X8["code"])
    rects: list[str] = []
    for r_idx, row in enumerate(grid):
        for c_idx, bit in enumerate(row):
            if bit == "1":
                rects.append(
                    f'<rect x="{x + c_idx * px:.1f}" y="{y + r_idx * px:.1f}" width="{px}" height="{px}" fill="{color}" />'
                )
    return "".join(rects)


def render_typing_marquee(cx: float, y: float, px: int = 3, color: str = "#1a1f2e") -> str:
    """Render pixelated typing animation cycling:
    VARUN SAI UPPUTURI -> FULL STACK DEVELOPER -> VARUN SAI UPPUTURI (loop).
    """
    dur = "10s"
    p1 = FULL_NAME.upper()
    p2 = ROLE_TITLE.upper()

    pos1 = layout_pixel_chars(p1, cx, y, px, align="center")
    pos2 = layout_pixel_chars(p2, cx, y, px, align="center")

    elements: list[str] = []
    cursor_times: list[str] = []
    cursor_xs: list[str] = []

    start1_x = pos1[0][0]
    cursor_times.append("0.0000")
    cursor_xs.append(f"{start1_x:.1f}")

    n1 = len(pos1)
    for idx, (char_x, ch, w_cols) in enumerate(pos1):
        t_on = 0.015 + idx * (0.205 / n1)
        g = PIXEL_FONT.get(ch, PIXEL_FONT[" "])
        char_rects = []
        for r_idx, row in enumerate(g):
            for c_idx, bit in enumerate(row):
                if bit == "1":
                    char_rects.append(
                        f'<rect x="{char_x + c_idx * px:.1f}" y="{y + r_idx * px:.1f}" width="{px}" height="{px}" fill="{color}" />'
                    )
        elements.append(
            f'<g opacity="0">'
            f'<animate attributeName="opacity" values="0;1;0" keyTimes="0;{t_on:.4f};0.4800" calcMode="discrete" dur="{dur}" repeatCount="indefinite" />'
            f'{"".join(char_rects)}'
            f'</g>'
        )
        cursor_times.append(f"{t_on:.4f}")
        cursor_xs.append(f"{char_x + (w_cols + 1) * px:.1f}")

    start2_x = pos2[0][0]
    cursor_times.append("0.4900")
    cursor_xs.append(f"{start2_x:.1f}")

    n2 = len(pos2)
    for idx, (char_x, ch, w_cols) in enumerate(pos2):
        t_on = 0.515 + idx * (0.205 / n2)
        g = PIXEL_FONT.get(ch, PIXEL_FONT[" "])
        char_rects = []
        for r_idx, row in enumerate(g):
            for c_idx, bit in enumerate(row):
                if bit == "1":
                    char_rects.append(
                        f'<rect x="{char_x + c_idx * px:.1f}" y="{y + r_idx * px:.1f}" width="{px}" height="{px}" fill="{color}" />'
                    )
        elements.append(
            f'<g opacity="0">'
            f'<animate attributeName="opacity" values="0;1;0" keyTimes="0;{t_on:.4f};0.9800" calcMode="discrete" dur="{dur}" repeatCount="indefinite" />'
            f'{"".join(char_rects)}'
            f'</g>'
        )
        cursor_times.append(f"{t_on:.4f}")
        cursor_xs.append(f"{char_x + (w_cols + 1) * px:.1f}")

    cursor_times.append("0.9900")
    cursor_xs.append(f"{start1_x:.1f}")

    cursor_h = 7 * px
    cursor = (
        f'<rect x="{start1_x:.1f}" y="{y:.1f}" width="{px + 1}" height="{cursor_h}" fill="#3fb950">'
        f'<animate attributeName="x" values="{";".join(cursor_xs)}" keyTimes="{";".join(cursor_times)}" calcMode="discrete" dur="{dur}" repeatCount="indefinite" />'
        f'<animate attributeName="opacity" values="1;0" keyTimes="0;0.5" calcMode="discrete" dur="0.7s" repeatCount="indefinite" />'
        f'</rect>'
    )
    elements.append(cursor)
    return "\n    ".join(elements)


def render_pixel_studio(data: dict[str, Any], now_ist: dt.datetime) -> str:
    weather = data["weather"]
    is_day = weather.endswith("_day")
    sky_bg = "#3b82f6" if is_day else "#080d1a"
    sky_pane = "#60a5fa" if weather == "clear_day" else ("#475569" if "cloudy" in weather or "rain" in weather else "#0d1529")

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

    # Pixelated monitor commit lines (zero <text> elements!)
    commits = data["commits"][:8]
    log_lines = ["$ git log --oneline"] + commits
    all_lines = log_lines + log_lines
    commit_pixels: list[str] = []
    for idx, line in enumerate(all_lines):
        y_pos = 140 + idx * 11
        trimmed = line[:27]
        if trimmed.startswith("$ "):
            commit_pixels.append(render_pixel_text(trimmed, x=360, y=y_pos, px=1, color="#e3b341", align="left"))
        elif ":" in trimmed:
            repo, rest = trimmed.split(":", 1)
            prefix = f"{repo}:"
            commit_pixels.append(render_pixel_text(prefix, x=360, y=y_pos, px=1, color="#79c0ff", align="left"))
            rest_x = 360 + text_pixel_width(prefix, px=1) + 2
            commit_pixels.append(render_pixel_text(rest, x=rest_x, y=y_pos, px=1, color="#c9d1d9", align="left"))
        else:
            commit_pixels.append(render_pixel_text(trimmed, x=360, y=y_pos, px=1, color="#c9d1d9", align="left"))

    scroll_dist = len(log_lines) * 11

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

    stripes = "\n    ".join(
        f'<rect x="{x}" y="0" width="16" height="292" fill="#1c2238" />'
        for x in range(0, 840, 32)
    )

    minute_angle = now_ist.minute * 6
    hour_angle = ((now_ist.hour % 12) + now_ist.minute / 60.0) * 30

    marquee_typing = render_typing_marquee(cx=420, y=38, px=3, color="#1a1f2e")
    cat_z_small = render_pixel_text("Z", x=662, y=296, px=1, color="#8b949e", align="left")
    cat_z_big = render_pixel_text("Z", x=674, y=282, px=2, color="#8b949e", align="left")
    corner_label = render_pixel_text("HYDERABAD · PIXEL STUDIO", x=824, y=364, px=1, color="#9ca3af", align="right")

    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 840 380" width="840" height="380" role="img" aria-label="{html.escape(FULL_NAME)} — {html.escape(ROLE_TITLE)}">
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

  <!-- Wall Banner / Pixel Typing Marquee -->
  <g shape-rendering="crispEdges">
    <rect x="196" y="28" width="456" height="48" fill="#0d111b" opacity="0.55" />
    <rect x="192" y="24" width="456" height="48" fill="#3b2f24" />
    <rect x="196" y="28" width="448" height="40" fill="#f5efe0" />
    <rect x="196" y="28" width="448" height="3" fill="#ded5be" />
    {marquee_typing}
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
    <rect x="124" y="102" width="4" height="110" fill="#3d271a" />
    <rect x="54" y="155" width="144" height="4" fill="#3d271a" />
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
    <rect x="276" y="256" width="14" height="68" fill="#462918" />
    <rect x="550" y="256" width="14" height="68" fill="#462918" />
    <rect x="260" y="244" width="320" height="12" fill="#704528" />
    <rect x="260" y="244" width="320" height="3" fill="#885736" />

    <rect x="290" y="238" width="22" height="6" fill="#2d333b" />
    <rect x="298" y="206" width="5" height="32" fill="#444c56" />
    <rect x="296" y="196" width="20" height="12" fill="#545d68" />
    <polygon points="310,208 348,244 282,244" fill="url(#lamp-glow)" />

    <rect x="424" y="230" width="36" height="14" fill="#2b313c" />
    <rect x="408" y="240" width="68" height="4" fill="#3b4351" />
    <rect x="348" y="126" width="188" height="108" rx="3" fill="#222732" />
    <rect x="354" y="132" width="176" height="96" fill="#0d1117" />
  </g>

  <!-- Pixelated Monitor Terminal Commits -->
  <g clip-path="url(#monitor-screen)" shape-rendering="crispEdges">
    <g class="scroll-group">
      {''.join(commit_pixels)}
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

  <!-- Chair -->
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
    <g>
      <animate attributeName="opacity" values="0.2;0.9;0.2" dur="2.5s" repeatCount="indefinite" />
      {cat_z_small}
    </g>
    <g>
      <animate attributeName="opacity" values="0.9;0.2;0.9" dur="2.5s" repeatCount="indefinite" />
      {cat_z_big}
    </g>
  </g>

  <g shape-rendering="crispEdges" opacity="0.6">
    {corner_label}
  </g>
</svg>
"""


def render_about_card(data: dict[str, Any]) -> str:
    """Render > ABOUT card (no profile picture, 100% pixel text) and stats bar."""
    meta_line = (
        f"{LOCATION_LABEL} · {data['followers']} followers · "
        f"{data['public_repos']} repos · {data['total_stars']} stars"
    )
    about_header = render_pixel_text("> ABOUT", x=28, y=22, px=2, color="#3fb950", align="left")
    name_pixels = render_pixel_text(FULL_NAME, x=28, y=46, px=3, color="#f0f6fc", align="left")
    line1_pixels = render_pixel_text(TAGLINE_1, x=28, y=82, px=2, color="#c9d1d9", align="left")
    line2_pixels = render_pixel_text(TAGLINE_2, x=28, y=104, px=2, color="#c9d1d9", align="left")
    meta_pixels = render_pixel_text(meta_line, x=28, y=130, px=2, color="#8b949e", align="left")

    stats = [
        (str(data["commits_count"]), "COMMITS", 36),
        (str(data["prs_count"]), "PULL REQS", 246),
        (str(data["total_stars"]), "STARS", 456),
        (f"{data['best_streak']}D", "BEST STREAK", 666),
    ]
    stat_items = []
    for val, label, x in stats:
        val_pixels = render_pixel_text(val, x=x, y=198, px=3, color="#f0f6fc", align="left")
        label_pixels = render_pixel_text(label, x=x, y=232, px=2, color="#8b949e", align="left")
        stat_items.append(f"{val_pixels}\n    {label_pixels}")

    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 840 268" width="840" height="268" role="img" aria-label="About {html.escape(FULL_NAME)} and GitHub Stats">
  <rect x="1" y="1" width="838" height="162" rx="10" fill="#11161d" stroke="#222933" stroke-width="1.2" />
  <g shape-rendering="crispEdges">
    {about_header}
    {name_pixels}
    {line1_pixels}
    {line2_pixels}
    {meta_pixels}
  </g>

  <rect x="1" y="178" width="838" height="88" rx="10" fill="#11161d" stroke="#222933" stroke-width="1.2" />
  <g shape-rendering="crispEdges">
    {''.join(stat_items)}
  </g>
</svg>
"""


def render_skills_card() -> str:
    """Render > SKILLS card with 100% pixelated labels and pixel icons."""
    skills_header = render_pixel_text("> SKILLS", x=28, y=22, px=2, color="#3fb950", align="left")
    parts: list[str] = []
    row_y = 54
    for cat_name, items in SKILL_CATEGORIES:
        parts.append(render_pixel_text_3x5(cat_name, x=28, y=row_y, px=2, color="#8b949e"))
        pill_y = row_y + 16
        cur_x = 28
        for label, icon_color, icon_name in items:
            label_w = text_pixel_width(label, px=2)
            pill_w = 8 + 16 + 8 + label_w + 10
            parts.append(
                f'<rect x="{cur_x}" y="{pill_y}" width="{pill_w}" height="30" rx="6" fill="#161b22" stroke="#30363d" stroke-width="1" />'
            )
            parts.append(render_pixel_icon(icon_name, x=cur_x + 8, y=pill_y + 7, px=2, color=icon_color))
            parts.append(render_pixel_text(label, x=cur_x + 32, y=pill_y + 8, px=2, color="#f0f6fc", align="left"))
            cur_x += pill_w + 8
        row_y += 66

    total_h = row_y + 12
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 840 {total_h}" width="840" height="{total_h}" role="img" aria-label="Skills">
  <rect x="1" y="1" width="838" height="{total_h - 2}" rx="10" fill="#11161d" stroke="#222933" stroke-width="1.2" />
  <g shape-rendering="crispEdges">
    {skills_header}
    {''.join(parts)}
  </g>
</svg>
"""


def render_connect_header() -> str:
    connect_pixels = render_pixel_text("> CONNECT", x=2, y=9, px=2, color="#3fb950", align="left")
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 840 34" width="840" height="34" role="img" aria-label="Connect">
  <g shape-rendering="crispEdges">
    {connect_pixels}
  </g>
  <line x1="122" y1="16" x2="838" y2="16" stroke="#222933" stroke-width="1.5" stroke-dasharray="4 4" />
</svg>
"""


def render_link_tag(label: str, icon_name: str, accent: str) -> str:
    label_w = text_pixel_width(label, px=2)
    width = 12 + 16 + 10 + label_w + 14
    height = 38
    icon_svg = render_pixel_icon(icon_name, x=12, y=11, px=2, color=accent)
    text_svg = render_pixel_text(label, x=38, y=12, px=2, color="#f0f6fc", align="left")
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" width="{width}" height="{height}" role="img" aria-label="{html.escape(label)}">
  <rect x="1" y="1" width="{width - 2}" height="{height - 2}" rx="8" fill="#11161d" stroke="#2a3340" stroke-width="1.2" />
  <g shape-rendering="crispEdges">
    {icon_svg}
    {text_svg}
  </g>
</svg>
"""


def render_readme() -> str:
    return f"""<div align="center">
  <img src="./assets/pixel-studio.svg" alt="{FULL_NAME} — Pixel Studio" width="100%" />
</div>

<br />

<div align="center">
  <img src="./assets/about-card.svg" alt="About {FULL_NAME} and Stats" width="100%" />
</div>

<br />

<div align="center">
  <img src="./assets/skills-card.svg" alt="Skills" width="100%" />
</div>

<br />

<div align="center">
  <img src="./assets/connect-header.svg" alt="Connect" width="100%" />
</div>

<p align="left">
  <a href="https://github.com/{USERNAME}"><img src="./assets/link-github.svg" alt="GitHub" height="38" /></a>
  <a href="https://www.linkedin.com/in/varun-sai-upputuri/"><img src="./assets/link-linkedin.svg" alt="LinkedIn" height="38" /></a>
  <a href="https://varun-sai-upputuri-portfolio.vercel.app/"><img src="./assets/link-website.svg" alt="Website" height="38" /></a>
  <a href="https://varun-sai-upputuri-portfolio.vercel.app/assets/Varun_Sai_Upputuri_Resume.pdf"><img src="./assets/link-resume.svg" alt="Resume" height="38" /></a>
  <a href="mailto:varunsaiupputuri@gmail.com"><img src="./assets/link-email.svg" alt="Email" height="38" /></a>
</p>
"""


def main() -> None:
    ASSETS_DIR.mkdir(parents=True, exist_ok=True)
    now_ist = dt.datetime.now(IST)
    data = fetch_live_data(now_ist)

    (ASSETS_DIR / "pixel-studio.svg").write_text(render_pixel_studio(data, now_ist), encoding="utf-8")
    (ASSETS_DIR / "about-card.svg").write_text(render_about_card(data), encoding="utf-8")
    (ASSETS_DIR / "skills-card.svg").write_text(render_skills_card(), encoding="utf-8")
    (ASSETS_DIR / "connect-header.svg").write_text(render_connect_header(), encoding="utf-8")

    links = [
        ("link-github.svg", "GITHUB", "github", "#F0F6FC"),
        ("link-linkedin.svg", "LINKEDIN", "linkedin", "#38BDF8"),
        ("link-website.svg", "WEBSITE", "globe", "#3FB950"),
        ("link-resume.svg", "RESUME", "doc", "#F59E0B"),
        ("link-email.svg", "EMAIL", "mail", "#A78BFA"),
    ]
    for fname, label, icon_name, accent in links:
        (ASSETS_DIR / fname).write_text(render_link_tag(label, icon_name, accent), encoding="utf-8")

    (ROOT / "README.md").write_text(render_readme(), encoding="utf-8")
    print(f"Generated README.md and pixel SVG assets in {ASSETS_DIR} (weather={data['weather']})")


if __name__ == "__main__":
    main()
