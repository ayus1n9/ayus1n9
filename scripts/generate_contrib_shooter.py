#!/usr/bin/env python3
"""Generate an animated Space-Shooter GitHub contribution graph SVG in cyber-neon theme."""

import argparse
import html.parser
import json
import os
import random
import re
import urllib.request
from pathlib import Path

LEVEL_COLORS = {
    "NONE": None,
    "FIRST_QUARTILE": "#4c1d95",   # Deep Neon Violet
    "SECOND_QUARTILE": "#7c3aed",  # Electric Purple
    "THIRD_QUARTILE": "#22d3ee",   # Neon Cyan
    "FOURTH_QUARTILE": "#f472b6",  # Hot Neon Magenta
}

LEVEL_NUM_MAP = {
    "0": "NONE",
    "1": "FIRST_QUARTILE",
    "2": "SECOND_QUARTILE",
    "3": "THIRD_QUARTILE",
    "4": "FOURTH_QUARTILE",
}


def fetch_graphql(username: str, token: str):
    query = """
    query($login: String!) {
      user(login: $login) {
        contributionsCollection {
          contributionCalendar {
            totalContributions
            weeks {
              contributionDays {
                date
                contributionCount
                contributionLevel
              }
            }
          }
        }
      }
    }
    """
    payload = json.dumps({"query": query, "variables": {"login": username}}).encode("utf-8")
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=payload,
        headers={
            "Authorization": f"bearer {token}",
            "Content-Type": "application/json",
            "User-Agent": "contrib-shooter-svg",
        },
    )
    with urllib.request.urlopen(req, timeout=20) as resp:
        data = json.loads(resp.read().decode("utf-8"))
    return data["data"]["user"]["contributionsCollection"]["contributionCalendar"]


def fetch_html_fallback(username: str):
    url = f"https://github.com/users/{username}/contributions"
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=20) as resp:
        body = resp.read().decode("utf-8", errors="ignore")

    m_total = re.search(r"([\d,]+)\s+contributions?\s+in\s+the\s+last\s+year", body, re.I)
    total = int(m_total.group(1).replace(",", "")) if m_total else 0

    cells = re.findall(
        r'data-date="(\d{4}-\d{2}-\d{2})"[^>]*id="contribution-day-component-(\d+)-(\d+)"[^>]*data-level="(\d)"',
        body,
    )
    if not cells:
        cells = re.findall(
            r'id="contribution-day-component-(\d+)-(\d+)"[^>]*data-date="(\d{4}-\d{2}-\d{2})"[^>]*data-level="(\d)"',
            body,
        )
        cells = [(d, row, col, lvl) for row, col, d, lvl in cells]
    else:
        # In GitHub HTML, component-ROW-COL has row=0..6, col=0..52
        pass

    grid = {}
    max_col = 0
    for date_str, row_s, col_s, lvl_s in cells:
        row, col = int(row_s), int(col_s)
        max_col = max(max_col, col)
        grid[(col, row)] = {
            "date": date_str,
            "contributionCount": int(lvl_s),
            "contributionLevel": LEVEL_NUM_MAP.get(lvl_s, "NONE"),
        }

    weeks = []
    for c in range(max_col + 1):
        days = []
        for r in range(7):
            if (c, r) in grid:
                days.append(grid[(c, r)])
        if days:
            weeks.append({"contributionDays": days})
    return {"totalContributions": total, "weeks": weeks}


def generate_svg(calendar: dict, username: str) -> str:
    weeks = calendar["weeks"]
    total = calendar.get("totalContributions", 0)

    width = 880
    height = 300
    cell = 12
    gap = 3
    step = cell + gap  # 15px
    num_weeks = len(weeks)
    grid_w = num_weeks * step - gap
    offset_x = (width - grid_w) / 2
    offset_y = 48

    # Collect active cells (non-NONE)
    active_cells = []
    for w_idx, w in enumerate(weeks):
        for d_idx, day in enumerate(w["contributionDays"]):
            lvl = day["contributionLevel"]
            color = LEVEL_COLORS.get(lvl)
            if color:
                cx = offset_x + w_idx * step
                cy = offset_y + d_idx * step
                active_cells.append({
                    "col": w_idx,
                    "row": d_idx,
                    "x": cx,
                    "y": cy,
                    "color": color,
                    "level": lvl,
                })

    # Order targets: column by column left-to-right, bottom-most invader in each column first!
    # If >110 targets, thin or pair shots cleanly; for <=120 targets shoot every single one.
    targets = sorted(active_cells, key=lambda c: (c["col"], -c["row"]))

    ship_y = 242
    ship_center_offset = cell / 2  # align ship center with cell center

    # Total animation loop duration
    n_targets = len(targets)
    dur = max(14.0, min(28.0, n_targets * 0.34)) if n_targets else 12.0

    # Schedule shots between 4% and 88% of loop
    t_start = 0.04
    t_end = 0.88
    span = t_end - t_start

    css_parts = [
        "@media (prefers-reduced-motion: reduce){*{animation:none!important}}",
        ".twk{animation:twk 3.4s ease-in-out infinite}@keyframes twk{0%,100%{opacity:.25}50%{opacity:.9}}",
    ]

    ship_kf = []
    block_elements = []
    pool_size = 8
    laser_kf = [[] for _ in range(pool_size)]
    expl_kf = [[] for _ in range(pool_size)]

    if n_targets > 0:
        first_x = targets[0]["x"] + ship_center_offset
        ship_kf.append(f"0%{{transform:translateX({first_x:.1f}px)}}")

        for idx, cell_info in enumerate(targets):
            frac = t_start + (idx / max(1, n_targets - 1)) * span if n_targets > 1 else 0.45
            t_arrive_ship = max(0.0, frac - 0.008)
            t_fire = frac
            t_hit = min(0.92, frac + 0.012)
            t_fade = min(0.93, t_hit + 0.008)

            tx = cell_info["x"] + ship_center_offset
            ty = cell_info["y"] + cell / 2

            # Ship moves to tx just before firing and holds through firing
            ship_kf.append(f"{t_arrive_ship*100:.2f}%{{transform:translateX({tx:.1f}px)}}")
            ship_kf.append(f"{t_hit*100:.2f}%{{transform:translateX({tx:.1f}px)}}")

            # Block visibility keyframes
            cls = f"b{idx}"
            css_parts.append(
                f".{cls}{{animation:{cls} {dur:.2f}s linear infinite}}"
                f"@keyframes {cls}{{0%,{t_hit*100:.2f}%{{opacity:1;transform:scale(1)}}"
                f"{t_fade*100:.2f}%,95%{{opacity:0;transform:scale(0.2)}}"
                f"98.5%,100%{{opacity:1;transform:scale(1)}}}}"
            )
            block_elements.append(
                f'<rect class="{cls}" x="{cell_info["x"]:.1f}" y="{cell_info["y"]:.1f}" '
                f'width="{cell}" height="{cell}" rx="2.5" fill="{cell_info["color"]}" '
                f'style="transform-box:fill-box;transform-origin:center"/>'
            )

            # Pooled laser bolt
            p = idx % pool_size
            t_pre = max(0.0, t_fire - 0.002)
            t_post = min(0.94, t_hit + 0.002)
            laser_kf[p].append(
                f"{t_pre*100:.2f}%{{opacity:0;transform:translate({tx:.1f}px,{ship_y-8:.1f}px)}}"
                f"{t_fire*100:.2f}%{{opacity:1;transform:translate({tx:.1f}px,{ship_y-14:.1f}px)}}"
                f"{t_hit*100:.2f}%{{opacity:1;transform:translate({tx:.1f}px,{ty:.1f}px)}}"
                f"{t_post*100:.2f}%{{opacity:0;transform:translate({tx:.1f}px,{ty:.1f}px)}}"
            )

            # Pooled pixel explosion burst
            t_ex_pre = max(0.0, t_hit - 0.002)
            t_ex_peak = min(0.95, t_hit + 0.008)
            t_ex_end = min(0.96, t_hit + 0.024)
            expl_kf[p].append(
                f"{t_ex_pre*100:.2f}%{{opacity:0;transform:translate({tx:.1f}px,{ty:.1f}px) scale(0.3)}}"
                f"{t_hit*100:.2f}%{{opacity:1;transform:translate({tx:.1f}px,{ty:.1f}px) scale(0.9)}}"
                f"{t_ex_peak*100:.2f}%{{opacity:.9;transform:translate({tx:.1f}px,{ty:.1f}px) scale(1.45)}}"
                f"{t_ex_end*100:.2f}%{{opacity:0;transform:translate({tx:.1f}px,{ty:.1f}px) scale(1.8)}}"
            )

        ship_kf.append(f"95%,100%{{transform:translateX({first_x:.1f}px)}}")
        css_parts.append(f".ship{{animation:ship {dur:.2f}s linear infinite}}@keyframes ship{{{''.join(ship_kf)}}}")

        for p in range(pool_size):
            if laser_kf[p]:
                css_parts.append(
                    f".l{p}{{opacity:0;animation:l{p} {dur:.2f}s linear infinite}}"
                    f"@keyframes l{p}{{0%{{opacity:0}}{''.join(laser_kf[p])}100%{{opacity:0}}}}"
                )
            if expl_kf[p]:
                css_parts.append(
                    f".e{p}{{opacity:0;animation:e{p} {dur:.2f}s linear infinite}}"
                    f"@keyframes e{p}{{0%{{opacity:0}}{''.join(expl_kf[p])}100%{{opacity:0}}}}"
                )

    # Background stars (deterministic)
    rng = random.Random(42)
    stars = []
    for i in range(65):
        sx = rng.uniform(12, width - 12)
        sy = rng.uniform(12, height - 16)
        sr = rng.uniform(0.5, 1.4)
        op = rng.uniform(0.25, 0.75)
        cls = ' class="twk"' if i % 4 == 0 else ""
        delay = f' style="animation-delay:{(i%7)*0.45:.1f}s"' if cls else ""
        col = "#a5b4fc" if i % 3 else "#22d3ee"
        stars.append(f'<circle cx="{sx:.1f}" cy="{sy:.1f}" r="{sr:.1f}" fill="{col}" opacity="{op:.2f}"{cls}{delay}/>')

    # Subtle empty cell grid dots so week structure stays clean
    grid_dots = []
    for w_idx, w in enumerate(weeks):
        for d_idx, day in enumerate(w["contributionDays"]):
            if day["contributionLevel"] == "NONE":
                gx = offset_x + w_idx * step + cell / 2
                gy = offset_y + d_idx * step + cell / 2
                grid_dots.append(f'<circle cx="{gx:.1f}" cy="{gy:.1f}" r="1.1" fill="#1e293b" opacity="0.65"/>')

    # Laser pool elements
    lasers_svg = []
    for p in range(pool_size):
        if laser_kf[p]:
            lasers_svg.append(
                f'<g class="l{p}">'
                f'<rect x="-1.5" y="-10" width="3" height="12" rx="1.5" fill="#22d3ee" filter="url(#neon-glow)"/>'
                f'<rect x="-0.7" y="-8" width="1.4" height="8" rx="0.7" fill="#ffffff"/>'
                f'</g>'
            )

    # Explosion pool elements (pixel burst particles)
    expls_svg = []
    for p in range(pool_size):
        if expl_kf[p]:
            expls_svg.append(
                f'<g class="e{p}" shape-rendering="crispEdges">'
                f'<rect x="-7" y="-7" width="3" height="3" fill="#f472b6"/>'
                f'<rect x="4" y="-7" width="3" height="3" fill="#22d3ee"/>'
                f'<rect x="-8" y="2" width="3" height="3" fill="#22d3ee"/>'
                f'<rect x="5" y="3" width="3" height="3" fill="#f472b6"/>'
                f'<rect x="-2" y="-9" width="4" height="4" fill="#a855f7"/>'
                f'<rect x="-2" y="5" width="3" height="3" fill="#fde047"/>'
                f'</g>'
            )

    # Cyber Galaga pixel spaceship centered at x=0, y=ship_y
    ship_svg = f"""
    <g class="ship" shape-rendering="crispEdges">
      <g transform="translate(0, {ship_y})">
        <!-- Thruster flame -->
        <rect x="-2" y="10" width="4" height="4" fill="#f472b6" opacity="0.9"/>
        <rect x="-1" y="14" width="2" height="3" fill="#22d3ee" opacity="0.8"/>
        <!-- Wings -->
        <rect x="-11" y="4" width="4" height="6" fill="#22d3ee"/>
        <rect x="7" y="4" width="4" height="6" fill="#22d3ee"/>
        <rect x="-11" y="-1" width="2" height="5" fill="#f472b6"/>
        <rect x="9" y="-1" width="2" height="5" fill="#f472b6"/>
        <!-- Wing inner -->
        <rect x="-7" y="2" width="4" height="7" fill="#7c3aed"/>
        <rect x="3" y="2" width="4" height="7" fill="#7c3aed"/>
        <!-- Body -->
        <rect x="-3" y="-3" width="6" height="12" fill="#e0f2fe"/>
        <rect x="-1.5" y="-9" width="3" height="6" fill="#e0f2fe"/>
        <rect x="-1.5" y="-2" width="3" height="4" fill="#22d3ee"/>
      </g>
    </g>
    """

    legend_colors = ["#1e293b", "#4c1d95", "#7c3aed", "#22d3ee", "#f472b6"]
    legend_svg = []
    lx = width - 135
    for idx, lc in enumerate(legend_colors):
        legend_svg.append(f'<rect x="{lx + idx * 14}" y="272" width="10" height="10" rx="2" fill="{lc}"/>')

    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}" role="img" aria-label="{username} contribution space shooter">
  <defs>
    <linearGradient id="space-bg" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="#040510"/>
      <stop offset="55%" stop-color="#090b1e"/>
      <stop offset="100%" stop-color="#050614"/>
    </linearGradient>
    <filter id="neon-glow" x="-40%" y="-40%" width="180%" height="180%">
      <feGaussianBlur stdDeviation="2" result="blur"/>
      <feMerge>
        <feMergeNode in="blur"/>
        <feMergeNode in="SourceGraphic"/>
      </feMerge>
    </filter>
    <clipPath id="arena">
      <rect width="{width}" height="{height}" rx="18"/>
    </clipPath>
  </defs>
  <style>{"".join(css_parts)}</style>
  <g clip-path="url(#arena)">
    <rect width="{width}" height="{height}" fill="url(#space-bg)"/>
    {"".join(stars)}
    <text x="28" y="29" font-family="ui-monospace,SFMono-Regular,'SF Mono',Menlo,Consolas,monospace" font-size="11" font-weight="700" letter-spacing="2" fill="#22d3ee">CONTRIBUTION ARCADE</text>
    <text x="{width - 28}" y="29" text-anchor="end" font-family="ui-monospace,SFMono-Regular,'SF Mono',Menlo,Consolas,monospace" font-size="11" font-weight="700" fill="#f472b6">{total:,} CONTRIBUTIONS THIS YEAR</text>
    {"".join(grid_dots)}
    {"".join(block_elements)}
    {"".join(lasers_svg)}
    {"".join(expls_svg)}
    {ship_svg}
    <text x="28" y="281" font-family="ui-monospace,SFMono-Regular,'SF Mono',Menlo,Consolas,monospace" font-size="10" fill="#94a3b8">@{username} · cyber-neon grid</text>
    <text x="{lx - 8}" y="281" text-anchor="end" font-family="ui-monospace,SFMono-Regular,'SF Mono',Menlo,Consolas,monospace" font-size="10" fill="#94a3b8">Less</text>
    {"".join(legend_svg)}
    <text x="{lx + 74}" y="281" font-family="ui-monospace,SFMono-Regular,'SF Mono',Menlo,Consolas,monospace" font-size="10" fill="#94a3b8">More</text>
  </g>
  <rect x="0.5" y="0.5" width="{width-1}" height="{height-1}" rx="17.5" fill="none" stroke="#818cf8" stroke-opacity="0.35"/>
</svg>'''
    return svg


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--username", default="ayus1n9")
    parser.add_argument("--input-json", default=None)
    parser.add_argument("--output", default="assets/contrib-shooter.svg")
    args = parser.parse_args()

    if args.input_json and Path(args.input_json).exists():
        data = json.loads(Path(args.input_json).read_text())
        cal = data["data"]["user"]["contributionsCollection"]["contributionCalendar"]
    elif os.environ.get("GITHUB_TOKEN"):
        cal = fetch_graphql(args.username, os.environ["GITHUB_TOKEN"])
    else:
        cal = fetch_html_fallback(args.username)

    svg = generate_svg(cal, args.username)
    out_path = Path(args.output)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(svg, encoding="utf-8")
    print(f"Wrote {out_path} ({len(svg)} bytes, {cal.get('totalContributions', 0)} contributions)")


if __name__ == "__main__":
    main()
