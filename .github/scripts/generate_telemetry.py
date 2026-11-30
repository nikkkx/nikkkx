#!/usr/bin/env python3
"""Generate live animated futuristic telemetry HUD SVG for @nikkkx."""

from __future__ import annotations

import datetime as dt
import html
import json
import os
import urllib.request
from pathlib import Path

USERNAME = os.environ.get("GITHUB_USERNAME", "nikkkx")
TOKEN = os.environ.get("GITHUB_TOKEN", "")
OUT_PATH = Path(__file__).resolve().parents[2] / "assets" / "telemetry-hud.svg"

LANG_COLORS = {
    "Python": "#00F0FF",
    "TypeScript": "#8B5CF6",
    "JavaScript": "#F59E0B",
    "Shell": "#10B981",
    "C": "#38BDF8",
    "C++": "#EC4899",
    "HTML": "#F97316",
    "CSS": "#6366F1",
}


def api_get(url: str) -> dict | list:
    headers = {
        "Accept": "application/vnd.github+json",
        "User-Agent": f"{USERNAME}-profile-telemetry",
    }
    if TOKEN:
        headers["Authorization"] = f"Bearer {TOKEN}"
    req = urllib.request.Request(url, headers=headers)
    with urllib.request.urlopen(req, timeout=20) as resp:
        return json.loads(resp.read().decode("utf-8"))


def main() -> None:
    user = api_get(f"https://api.github.com/users/{USERNAME}")
    repos = api_get(f"https://api.github.com/users/{USERNAME}/repos?per_page=100&sort=updated")

    public_repos = int(user.get("public_repos", len(repos)))
    followers = int(user.get("followers", 0))
    total_stars = sum(int(r.get("stargazers_count", 0)) for r in repos)

    lang_bytes: dict[str, int] = {}
    for r in repos:
        if r.get("fork"):
            continue
        lang_url = r.get("languages_url")
        if not lang_url:
            continue
        try:
            langs = api_get(lang_url)
            for lang, count in langs.items():
                lang_bytes[lang] = lang_bytes.get(lang, 0) + int(count)
        except Exception:
            continue

    total_bytes = sum(lang_bytes.values()) or 1
    top_langs = sorted(lang_bytes.items(), key=lambda x: x[1], reverse=True)[:5]

    latest_push = "N/A"
    if repos:
        pushed = max((r.get("pushed_at") or "" for r in repos), default="")
        if pushed:
            latest_push = pushed[:10]

    synced_utc = dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%d %H:%M UTC")

    # Build language bars SVG
    lang_rows = []
    y_start = 118
    for idx, (lang, bcount) in enumerate(top_langs):
        pct = (bcount / total_bytes) * 100.0
        bar_w = max(8.0, (pct / 100.0) * 340.0)
        color = LANG_COLORS.get(lang, "#38BDF8")
        y = y_start + idx * 36
        safe_lang = html.escape(lang)
        lang_rows.append(
            f"""
    <text x="456" y="{y}" class="mono-font" font-size="12.5" fill="#E2E8F0">{safe_lang}</text>
    <text x="796" y="{y}" text-anchor="end" class="mono-font" font-size="12" fill="{color}">{pct:.1f}%</text>
    <rect x="456" y="{y + 7}" width="340" height="7" rx="3.5" fill="#0F172A" stroke="#1E293B" stroke-width="0.8"/>
    <rect x="456" y="{y + 7}" width="{bar_w:.1f}" height="7" rx="3.5" fill="{color}" fill-opacity="0.9">
      <animate attributeName="width" from="0" to="{bar_w:.1f}" dur="1.2s" fill="freeze"/>
    </rect>"""
        )

    lang_svg = "\n".join(lang_rows)

    # Top 4 public non-profile repos for Systems Status (auto-updates from GitHub API)
    featured = [r for r in repos if r.get("name", "").lower() != USERNAME.lower()][:4]
    sys_rows = []
    sys_y = 122
    for idx, r in enumerate(featured):
        name = html.escape(r.get("name", "repo"))
        lang = html.escape(r.get("language") or "Core")
        y = sys_y + idx * 42
        sys_rows.append(
            f"""
    <rect x="846" y="{y - 18}" width="306" height="32" rx="7" fill="#0B1120" stroke="#1E293B" stroke-width="1"/>
    <circle cx="864" cy="{y - 2}" r="3.5" fill="#10B981">
      <animate attributeName="opacity" values="0.4;1;0.4" dur="{2.0 + idx * 0.4:.1f}s" repeatCount="indefinite"/>
    </circle>
    <text x="878" y="{y + 2}" class="mono-font" font-size="12.5" font-weight="600" fill="#E2E8F0">{name}</text>
    <text x="1138" y="{y + 2}" text-anchor="end" class="mono-font" font-size="11" fill="#00F0FF">{lang}</text>"""
        )
    if len(featured) < 4:
        y4 = sys_y + len(featured) * 42
        sys_rows.append(
            f"""
    <rect x="846" y="{y4 - 18}" width="306" height="32" rx="7" fill="#0B1120" stroke="#8B5CF6" stroke-opacity="0.45" stroke-width="1"/>
    <circle cx="864" cy="{y4 - 2}" r="3.5" fill="#8B5CF6">
      <animate attributeName="opacity" values="0.4;1;0.4" dur="2.6s" repeatCount="indefinite"/>
    </circle>
    <text x="878" y="{y4 + 2}" class="mono-font" font-size="12.5" font-weight="600" fill="#E2E8F0">Stealth R&amp;D</text>
    <text x="1138" y="{y4 + 2}" text-anchor="end" class="mono-font" font-size="11" fill="#C4B5FD">WORKING ON</text>"""
        )
    sys_svg = "\n".join(sys_rows)

    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 320" width="100%" height="320" fill="none">
  <defs>
    <linearGradient id="hudBg" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#060A15"/>
      <stop offset="100%" stop-color="#0B1224"/>
    </linearGradient>
    <linearGradient id="hudBorder" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#00F0FF" stop-opacity="0.45"/>
      <stop offset="50%" stop-color="#8B5CF6" stop-opacity="0.45"/>
      <stop offset="100%" stop-color="#10B981" stop-opacity="0.45"/>
    </linearGradient>
  </defs>
  <style>
    .hud-font {{ font-family: 'Segoe UI', -apple-system, BlinkMacSystemFont, Roboto, Helvetica, Arial, sans-serif; }}
    .mono-font {{ font-family: 'JetBrains Mono', 'Fira Code', ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace; }}
  </style>

  <rect x="1.5" y="1.5" width="1197" height="317" rx="16" fill="url(#hudBg)" stroke="url(#hudBorder)" stroke-width="1.3"/>

  <!-- Header Bar -->
  <text x="36" y="42" class="mono-font" font-size="13" font-weight="700" fill="#00F0FF" letter-spacing="1.8">
    ◈ LIVE TELEMETRY HUD
  </text>
  <text x="1164" y="42" text-anchor="end" class="mono-font" font-size="11.5" fill="#64748B">
    SYNCED: {synced_utc}
  </text>
  <line x1="36" y1="58" x2="1164" y2="58" stroke="#1E293B" stroke-width="1"/>

  <!-- Left Panel: Core Metrics -->
  <text x="36" y="88" class="mono-font" font-size="11.5" font-weight="700" fill="#94A3B8" letter-spacing="1.5">
    ACCOUNT METRICS
  </text>

  <rect x="36" y="104" width="180" height="82" rx="10" fill="#0B1120" stroke="#1E293B" stroke-width="1"/>
  <text x="52" y="130" class="mono-font" font-size="11" fill="#64748B">PUBLIC REPOS</text>
  <text x="52" y="168" class="hud-font" font-size="30" font-weight="800" fill="#00F0FF">{public_repos}</text>

  <rect x="232" y="104" width="180" height="82" rx="10" fill="#0B1120" stroke="#1E293B" stroke-width="1"/>
  <text x="248" y="130" class="mono-font" font-size="11" fill="#64748B">TOTAL STARS</text>
  <text x="248" y="168" class="hud-font" font-size="30" font-weight="800" fill="#8B5CF6">{total_stars}</text>

  <rect x="36" y="200" width="180" height="82" rx="10" fill="#0B1120" stroke="#1E293B" stroke-width="1"/>
  <text x="52" y="226" class="mono-font" font-size="11" fill="#64748B">FOLLOWERS</text>
  <text x="52" y="264" class="hud-font" font-size="30" font-weight="800" fill="#10B981">{followers}</text>

  <rect x="232" y="200" width="180" height="82" rx="10" fill="#0B1120" stroke="#1E293B" stroke-width="1"/>
  <text x="248" y="226" class="mono-font" font-size="11" fill="#64748B">LAST PUSH</text>
  <text x="248" y="260" class="mono-font" font-size="17" font-weight="700" fill="#E2E8F0">{latest_push}</text>

  <!-- Vertical Dividers -->
  <line x1="434" y1="78" x2="434" y2="290" stroke="#1E293B" stroke-width="1"/>
  <line x1="822" y1="78" x2="822" y2="290" stroke="#1E293B" stroke-width="1"/>

  <!-- Center Panel: Language Matrix -->
  <text x="456" y="88" class="mono-font" font-size="11.5" font-weight="700" fill="#94A3B8" letter-spacing="1.5">
    LANGUAGE MATRIX
  </text>
  {lang_svg}

  <!-- Right Panel: Active Systems -->
  <text x="846" y="88" class="mono-font" font-size="11.5" font-weight="700" fill="#94A3B8" letter-spacing="1.5">
    ACTIVE SYSTEMS
  </text>
  {sys_svg}
</svg>
"""

    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    OUT_PATH.write_text(svg, encoding="utf-8")
    print(f"Wrote {OUT_PATH}")


if __name__ == "__main__":
    main()
