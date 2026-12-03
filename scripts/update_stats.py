# -*- coding: utf-8 -*-
"""Sync live GitHub contribution & language metrics into self-hosted profile SVG cards."""

import json
import os
import subprocess
from pathlib import Path

GH_EXE = r"D:\Antigravity_Workspaces\tools\gh\bin\gh.exe"
REPO_ROOT = Path(r"D:\Antigravity_Workspaces\zyb0618-profile")
ASSETS_DIR = REPO_ROOT / "assets"
USERNAME = "zyb0618"

GRAPHQL_QUERY = """
query($login: String!) {
  user(login: $login) {
    repositories(first: 30, isFork: false, ownerAffiliations: OWNER) {
      nodes {
        name
        stargazerCount
        hasPages: homepageUrl
        languages(first: 10, orderBy: {field: SIZE, direction: DESC}) {
          edges { size node { name color } }
        }
      }
    }
    contributionsCollection {
      totalCommitContributions
      totalIssueContributions
      totalPullRequestContributions
      contributionCalendar { totalContributions }
    }
  }
}
""".strip()


def run_gh_graphql() -> dict:
    env = os.environ.copy()
    env.setdefault("HTTP_PROXY", "http://127.0.0.1:7890")
    env.setdefault("HTTPS_PROXY", "http://127.0.0.1:7890")
    out = subprocess.check_output(
        [GH_EXE, "api", "graphql", "-f", f"query={GRAPHQL_QUERY}", "-F", f"login={USERNAME}"],
        env=env,
        text=True,
        encoding="utf-8",
    )
    return json.loads(out)["data"]["user"]


def render_stats_svg(user_data: dict) -> str:
    repos = user_data["repositories"]["nodes"]
    contrib = user_data["contributionsCollection"]
    total_contrib = contrib["contributionCalendar"]["totalContributions"]
    commits = contrib["totalCommitContributions"]
    prs = contrib["totalPullRequestContributions"]
    repo_count = len(repos)
    stars = sum(r.get("stargazerCount", 0) for r in repos)
    live_demos = sum(1 for r in repos if (r.get("hasPages") or "").startswith("https://zyb0618.github.io"))

    return f"""<svg width="495" height="195" viewBox="0 0 495 195" fill="none" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="Yibo Zhao's GitHub Stats">
  <defs>
    <linearGradient id="bgGrad" x1="0" y1="0" x2="495" y2="195" gradientUnits="userSpaceOnUse">
      <stop offset="0%" stop-color="#141417"/>
      <stop offset="100%" stop-color="#0C0C0E"/>
    </linearGradient>
    <linearGradient id="accentGrad" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="#F6C90E"/>
      <stop offset="100%" stop-color="#D9381E"/>
    </linearGradient>
  </defs>
  <rect x="0.5" y="0.5" width="494" height="194" rx="8" fill="url(#bgGrad)" stroke="#2A2A2E"/>
  <text x="25" y="34" fill="#F6C90E" font-family="Segoe UI, Ubuntu, sans-serif" font-size="16" font-weight="700" letter-spacing="0.4">Yibo Zhao's GitHub Stats</text>
  <text x="25" y="52" fill="#8E8E98" font-family="Segoe UI, Ubuntu, sans-serif" font-size="11">ARCHIVE // LIVE REPOSITORY &amp; CONTRIBUTION METRICS</text>

  <g font-family="Segoe UI, Ubuntu, sans-serif" font-size="13.5">
    <circle cx="31" cy="79" r="3.5" fill="#F6C90E"/>
    <text x="44" y="83" fill="#D8D8DF" font-weight="600">Total Contributions (2026):</text>
    <text x="275" y="83" fill="#FFFFFF" font-weight="700" text-anchor="end">{total_contrib}</text>

    <circle cx="31" cy="105" r="3.5" fill="#D9381E"/>
    <text x="44" y="109" fill="#D8D8DF" font-weight="600">Total Commits:</text>
    <text x="275" y="109" fill="#FFFFFF" font-weight="700" text-anchor="end">{commits}</text>

    <circle cx="31" cy="131" r="3.5" fill="#F6C90E"/>
    <text x="44" y="135" fill="#D8D8DF" font-weight="600">Total Pull Requests:</text>
    <text x="275" y="135" fill="#FFFFFF" font-weight="700" text-anchor="end">{prs}</text>

    <circle cx="31" cy="157" r="3.5" fill="#D9381E"/>
    <text x="44" y="161" fill="#D8D8DF" font-weight="600">Original Repos / Stars:</text>
    <text x="275" y="161" fill="#FFFFFF" font-weight="700" text-anchor="end">{repo_count} / {stars} ★</text>

    <circle cx="31" cy="181" r="3.5" fill="#3FA36D"/>
    <text x="44" y="185" fill="#D8D8DF" font-weight="600">Live GitHub Pages Demos:</text>
    <text x="275" y="185" fill="#3FA36D" font-weight="700" text-anchor="end">{live_demos} Online</text>
  </g>

  <line x1="305" y1="68" x2="305" y2="176" stroke="#26262B" stroke-width="1"/>
  <circle cx="400" cy="112" r="40" stroke="#26262B" stroke-width="6" fill="none"/>
  <circle cx="400" cy="112" r="40" stroke="url(#accentGrad)" stroke-width="6" stroke-linecap="round" stroke-dasharray="190 251" transform="rotate(-90 400 112)" fill="none"/>
  <text x="400" y="114" fill="#FAF8F2" font-family="Segoe UI, Ubuntu, sans-serif" font-size="22" font-weight="800" text-anchor="middle">AI·3D</text>
  <text x="400" y="132" fill="#F6C90E" font-family="Segoe UI, Ubuntu, sans-serif" font-size="10" font-weight="600" text-anchor="middle">CREATIVE DEV</text>
  <text x="400" y="172" fill="#8E8E98" font-family="Segoe UI, Ubuntu, sans-serif" font-size="11" text-anchor="middle">40+ Awards · WAIC</text>
</svg>
"""


def render_langs_svg(user_data: dict) -> str:
    totals: dict[str, int] = {}
    colors: dict[str, str] = {
        "JavaScript": "#F1E05A",
        "TypeScript": "#3178C6",
        "Python": "#3572A5",
        "CSS": "#8B5CF6",
        "HTML": "#E34C26",
    }
    for repo in user_data["repositories"]["nodes"]:
        for edge in repo["languages"]["edges"]:
            name = edge["node"]["name"]
            totals[name] = totals.get(name, 0) + edge["size"]
            colors.setdefault(name, edge["node"].get("color") or "#F6C90E")

    grand_total = max(1, sum(totals.values()))
    top5 = sorted(totals.items(), key=lambda kv: kv[1], reverse=True)[:5]

    bar_rects = []
    x = 25
    total_w = 445
    for idx, (name, sz) in enumerate(top5):
        w = (25 + total_w - x) if idx == len(top5) - 1 else max(6, round(total_w * sz / grand_total))
        bar_rects.append(f'    <rect x="{x}" y="64" width="{w}" height="10" fill="{colors.get(name, "#F6C90E")}"/>')
        x += w

    coords = [(32, 45, 215, 102, 106), (268, 281, 468, 102, 106), (32, 45, 215, 133, 137), (268, 281, 468, 133, 137), (32, 45, 215, 164, 168)]
    legend_items = []
    for (name, sz), (cx, tx, px, cy, ty) in zip(top5, coords):
        pct = sz * 100.0 / grand_total
        label = "CSS / Tailwind" if name == "CSS" else ("HTML5" if name == "HTML" else name)
        legend_items.append(
            f'    <circle cx="{cx}" cy="{cy}" r="5" fill="{colors.get(name, "#F6C90E")}"/>\n'
            f'    <text x="{tx}" y="{ty}" fill="#E4E4EA" font-weight="600">{label}</text>\n'
            f'    <text x="{px}" y="{ty}" fill="#9A9AA6" text-anchor="end">{pct:.1f}%</text>'
        )

    return f"""<svg width="495" height="195" viewBox="0 0 495 195" fill="none" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="Most Used Languages">
  <defs>
    <linearGradient id="bgLang" x1="0" y1="0" x2="495" y2="195" gradientUnits="userSpaceOnUse">
      <stop offset="0%" stop-color="#141417"/>
      <stop offset="100%" stop-color="#0C0C0E"/>
    </linearGradient>
    <clipPath id="barClip">
      <rect x="25" y="64" width="445" height="10" rx="5"/>
    </clipPath>
  </defs>
  <rect x="0.5" y="0.5" width="494" height="194" rx="8" fill="url(#bgLang)" stroke="#2A2A2E"/>
  <text x="25" y="34" fill="#F6C90E" font-family="Segoe UI, Ubuntu, sans-serif" font-size="16" font-weight="700" letter-spacing="0.4">Most Used Languages</text>
  <text x="25" y="51" fill="#8E8E98" font-family="Segoe UI, Ubuntu, sans-serif" font-size="11">REAL CODEBASE DISTRIBUTION ACROSS PUBLIC REPOSITORIES</text>

  <g clip-path="url(#barClip)">
{chr(10).join(bar_rects)}
  </g>

  <g font-family="Segoe UI, Ubuntu, sans-serif" font-size="13">
{chr(10).join(legend_items)}
    <circle cx="268" cy="164" r="5" fill="#D9381E"/>
    <text x="281" y="168" fill="#E4E4EA" font-weight="600">Three.js / MediaPipe</text>
    <text x="468" y="168" fill="#F6C90E" text-anchor="end">Web 3D</text>
  </g>
</svg>
"""


def main() -> None:
    data = run_gh_graphql()
    stats_path = ASSETS_DIR / "github-stats.svg"
    langs_path = ASSETS_DIR / "top-langs.svg"

    new_stats = render_stats_svg(data)
    new_langs = render_langs_svg(data)

    changed = False
    for path, content in [(stats_path, new_stats), (langs_path, new_langs)]:
        old = path.read_text(encoding="utf-8") if path.exists() else ""
        if old != content:
            path.write_text(content, encoding="utf-8", newline="\n")
            changed = True
            print(f"Updated {path.name}")
        else:
            print(f"No change in {path.name}")

    if changed:
        print("SVG cards updated with latest live GitHub metrics.")


if __name__ == "__main__":
    main()
