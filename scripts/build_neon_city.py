#!/usr/bin/env python3
"""Build upgraded cyber-neon street-level neon-city SVG for ayus1n9."""

import random
import re
import urllib.request

# Fetch or read the ayus1n9 skyline towers from the existing neon-city.svg
src_path = "/home/s1n9/.gemini/antigravity/scratch/ayus1n9/assets/neon-city.svg"
with open(src_path, "r", encoding="utf-8") as f:
    existing = f.read()

# Extract the skyline building rects (y between 190 and 410, x >= 20)
# Specifically all rects between the moon and #street-pillars
moon_marker = '<circle cx="772" cy="72" r="27" fill="#1f0832"/>'
pillars_marker = '<g id="street-pillars">'
assert moon_marker in existing and pillars_marker in existing, "Markers not found in existing neon-city.svg"

skyline_rects = existing.split(moon_marker)[1].split(pillars_marker)[0]
# Extract the contribution text
m_contrib = re.search(r'>(each tower is a week[^<]+)<', existing)
contrib_label = m_contrib.group(1) if m_contrib else "each tower is a week · 454 contributions this year"

W, H = 880, 460
ROAD_TOP = 402
ROAD_BOT = 442

# 1. Rich starry night sky (twinkling stars across y=6..360)
rng = random.Random(108)
stars_svg = []
for i in range(135):
    sx = rng.uniform(8, W - 8)
    sy = rng.uniform(6, 355)
    sr = rng.uniform(0.4, 1.55)
    base_op = rng.uniform(0.25, 0.85)
    col = rng.choices(["#ffffff", "#e0e7ff", "#a5b4fc", "#67e8f9", "#f9a8d4"], weights=[45, 25, 15, 8, 7])[0]
    if i % 3 == 0:
        dur = rng.uniform(2.2, 5.2)
        delay = -rng.uniform(0, 5.0)
        stars_svg.append(
            f'<circle cx="{sx:.1f}" cy="{sy:.1f}" r="{sr:.2f}" fill="{col}" opacity="{base_op:.2f}" '
            f'class="twk" style="animation-duration:{dur:.1f}s;animation-delay:{delay:.1f}s"/>'
        )
    else:
        stars_svg.append(f'<circle cx="{sx:.1f}" cy="{sy:.1f}" r="{sr:.2f}" fill="{col}" opacity="{base_op:.2f}"/>')

# Add a few 4-point sparkle stars
for sx, sy, s, col, dur, delay in [
    (115, 58, 5, "#e0e7ff", 3.4, -0.5),
    (310, 42, 4.5, "#67e8f9", 4.1, -1.8),
    (535, 68, 5.5, "#f9a8d4", 3.7, -2.2),
    (660, 34, 4, "#ffffff", 4.5, -1.1),
    (825, 138, 4.5, "#a5b4fc", 3.9, -2.7),
    (62, 175, 4, "#67e8f9", 4.2, -0.9),
]:
    stars_svg.append(
        f'<path d="M{sx},{sy-s} L{sx+1.1},{sy-1.1} L{sx+s},{sy} L{sx+1.1},{sy+1.1} '
        f'L{sx},{sy+s} L{sx-1.1},{sy+1.1} L{sx-s},{sy} L{sx-1.1},{sy-1.1} Z" '
        f'fill="{col}" class="twk" style="animation-duration:{dur}s;animation-delay:{delay}s"/>'
    )

# 2. Moving clouds across the night sky (drifting left-to-right at different altitudes & speeds)
def make_cloud(x, y, scale, fill, opacity, dur, delay, cls="cloud-r"):
    return (
        f'<g class="{cls}" style="animation-duration:{dur}s;animation-delay:{delay}s" opacity="{opacity}">'
        f'<g transform="translate({x},{y}) scale({scale})">'
        f'<ellipse cx="46" cy="18" rx="44" ry="11" fill="{fill}"/>'
        f'<ellipse cx="26" cy="13" rx="22" ry="11" fill="{fill}"/>'
        f'<ellipse cx="52" cy="10" rx="26" ry="13" fill="{fill}"/>'
        f'<ellipse cx="74" cy="15" rx="18" ry="9" fill="{fill}"/>'
        f'</g></g>'
    )

clouds_svg = [
    make_cloud(-180, 56, 1.35, "#3b1764", 0.36, 42, -6, "cloud-r"),
    make_cloud(-220, 128, 1.15, "#2e1065", 0.42, 34, -18, "cloud-r"),
    make_cloud(-160, 198, 1.5, "#4c1d95", 0.25, 50, -29, "cloud-r"),
    make_cloud(-150, 92, 0.9, "#312e81", 0.32, 38, -24, "cloud-r"),
    make_cloud(-200, 224, 1.25, "#3b0764", 0.28, 46, -11, "cloud-r"),
]

# 3. Shooting stars streaking diagonally across the night sky
shooting_stars_svg = """
    <g class="shoot1">
      <line x1="0" y1="0" x2="72" y2="26" stroke="url(#shoot-grad)" stroke-width="2" stroke-linecap="round"/>
      <circle cx="72" cy="26" r="2.2" fill="#ffffff" filter="url(#glow)"/>
    </g>
    <g class="shoot2">
      <line x1="0" y1="0" x2="58" y2="21" stroke="url(#shoot-grad-cyan)" stroke-width="1.8" stroke-linecap="round"/>
      <circle cx="58" cy="21" r="2" fill="#e0f2fe" filter="url(#glow)"/>
    </g>
    <g class="shoot3">
      <line x1="0" y1="0" x2="64" y2="23" stroke="url(#shoot-grad-pink)" stroke-width="1.8" stroke-linecap="round"/>
      <circle cx="64" cy="23" r="2" fill="#fdf2f8" filter="url(#glow)"/>
    </g>
"""

# 4. Masked crescent moon with soft atmospheric halo
moon_svg = """
    <circle cx="760" cy="78" r="54" fill="#fde68a" opacity="0.06"/>
    <circle cx="760" cy="78" r="38" fill="#fde68a" opacity="0.10"/>
    <circle cx="760" cy="78" r="28" fill="#fde68a" opacity="0.92" mask="url(#moon-mask)"/>
"""

# 5. Shift skyline towers slightly up by 8px to match ROAD_TOP=402 (originally bottom was 410)
# Transform skyline group by translate(0, -8) so buildings sit flush on ROAD_TOP=402!
skyline_group = f'<g transform="translate(0, -8)">{skyline_rects}</g>'

# 6. Street-level neon name board (y=266..348, only 54px above road at y=402!)
def make_street_pillar(cx):
    x1 = cx - 4.5
    x2 = cx + 4.5
    parts = [
        f'<rect x="{x1}" y="348" width="2.5" height="54" fill="#374151" stroke="#6b7280" stroke-width="0.5"/>',
        f'<rect x="{x2 - 2.5}" y="348" width="2.5" height="54" fill="#374151" stroke="#6b7280" stroke-width="0.5"/>',
        f'<line x1="{cx}" y1="350" x2="{cx}" y2="396" stroke="#f472b6" stroke-width="1.1" stroke-opacity="0.55"/>',
    ]
    for y in range(352, 396, 14):
        parts.append(f'<line x1="{x1+1}" y1="{y}" x2="{x2-1}" y2="{y+10}" stroke="#4b5563" stroke-width="1.2"/>')
        parts.append(f'<line x1="{x2-1}" y1="{y}" x2="{x1+1}" y2="{y+10}" stroke="#4b5563" stroke-width="1.2"/>')
    parts.append(f'<rect x="{cx - 11}" y="395" width="22" height="7" rx="1.5" fill="#1f2937" stroke="#6b7280" stroke-width="1"/>')
    parts.append(f'<rect x="{cx - 16}" y="400" width="32" height="3.5" rx="1" fill="#111827" stroke="#f472b6" stroke-opacity="0.7" stroke-width="0.8"/>')
    return "".join(parts)

neon_board_svg = f"""
    <g id="street-pillars">
      {make_street_pillar(235)}
      {make_street_pillar(645)}
    </g>
    <!-- Street-level Neon Name Board (y=266..348) -->
    <g id="neon-sign">
      <!-- Dark opaque backing plate so skyline behind stays clean -->
      <rect x="175" y="266" width="530" height="82" rx="12" fill="#090318" fill-opacity="0.92"/>
      <!-- Pulsing outer neon halo (glowing less then more) -->
      <g filter="url(#glow-strong)" class="neon-halo">
        <rect x="175" y="266" width="530" height="82" rx="12" fill="none" stroke="#f472b6" stroke-width="5"/>
        <text x="440" y="322.5" font-family="-apple-system,BlinkMacSystemFont,'Segoe UI','Helvetica Neue',sans-serif" font-size="44" font-weight="800" fill="none" stroke="#f472b6" stroke-width="3.2" text-anchor="middle">Ayush Kumar Singh</text>
      </g>
      <!-- Sharp glowing neon tube core with blink/flicker -->
      <g filter="url(#glow)" class="neon-core">
        <rect x="175" y="266" width="530" height="82" rx="12" fill="none" stroke="#f472b6" stroke-width="2.6"/>
        <text x="440" y="322.5" font-family="-apple-system,BlinkMacSystemFont,'Segoe UI','Helvetica Neue',sans-serif" font-size="44" font-weight="800" fill="#fdf2f8" fill-opacity="0.16" stroke="#fdf2f8" stroke-width="1.6" text-anchor="middle">Ayush Kumar Singh</text>
      </g>
    </g>
"""

# 7. Cyberpunk Highway & Timed Neon-City Cars
def cyber_car_right(body_col, neon_col, accent_col):
    # Centered facing right, length ~52px, height ~15px
    return f"""
      <!-- Underglow -->
      <ellipse cx="26" cy="14" rx="25" ry="3.5" fill="{neon_col}" opacity="0.45" filter="url(#glow)"/>
      <!-- Headlight beam -->
      <polygon points="50,6 92,1 92,14 50,11" fill="url(#headlight-r)" opacity="0.55"/>
      <!-- Tail-light streak -->
      <rect x="-26" y="7" width="26" height="2" rx="1" fill="{accent_col}" opacity="0.65"/>
      <!-- Chassis -->
      <path d="M2,11 L5,5 L16,1 L34,1 L48,6 L51,11 Z" fill="{body_col}" stroke="{neon_col}" stroke-width="1.1"/>
      <!-- Cockpit windshield -->
      <polygon points="15,2.5 32,2.5 39,6 13,6" fill="#090d1e" stroke="{neon_col}" stroke-width="0.6" stroke-opacity="0.7"/>
      <!-- Neon trim & lights -->
      <rect x="48" y="6.5" width="3" height="2.5" rx="0.8" fill="#e0f2fe"/>
      <rect x="1" y="7" width="3" height="2.2" rx="0.8" fill="{accent_col}"/>
      <!-- Wheels -->
      <circle cx="12" cy="12" r="3.4" fill="#090318" stroke="{neon_col}" stroke-width="1.2"/>
      <circle cx="40" cy="12" r="3.4" fill="#090318" stroke="{neon_col}" stroke-width="1.2"/>
    """

def cyber_car_left(body_col, neon_col, accent_col):
    # Centered facing left
    return f"""
      <ellipse cx="26" cy="14" rx="25" ry="3.5" fill="{neon_col}" opacity="0.45" filter="url(#glow)"/>
      <polygon points="2,6 -40,1 -40,14 2,11" fill="url(#headlight-l)" opacity="0.55"/>
      <rect x="52" y="7" width="28" height="2" rx="1" fill="{accent_col}" opacity="0.65"/>
      <path d="M1,11 L4,6 L18,1 L36,1 L47,5 L50,11 Z" fill="{body_col}" stroke="{neon_col}" stroke-width="1.1"/>
      <polygon points="20,2.5 37,2.5 39,6 13,6" fill="#090d1e" stroke="{neon_col}" stroke-width="0.6" stroke-opacity="0.7"/>
      <rect x="1" y="6.5" width="3" height="2.5" rx="0.8" fill="#fdf2f8"/>
      <rect x="48" y="7" width="3" height="2.2" rx="0.8" fill="{accent_col}"/>
      <circle cx="12" cy="12" r="3.4" fill="#090318" stroke="{neon_col}" stroke-width="1.2"/>
      <circle cx="40" cy="12" r="3.4" fill="#090318" stroke="{neon_col}" stroke-width="1.2"/>
    """

road_svg = f"""
    <!-- Cyberpunk Highway -->
    <rect x="0" y="{ROAD_TOP}" width="{W}" height="{ROAD_BOT - ROAD_TOP}" fill="#070312"/>
    <line x1="0" y1="{ROAD_TOP}" x2="{W}" y2="{ROAD_TOP}" stroke="#a855f7" stroke-width="1.6" stroke-opacity="0.85"/>
    <line x1="0" y1="{ROAD_TOP + 20}" x2="{W}" y2="{ROAD_TOP + 20}" stroke="#22d3ee" stroke-width="1" stroke-dasharray="16 14" stroke-opacity="0.38"/>
    <line x1="0" y1="{ROAD_BOT}" x2="{W}" y2="{ROAD_BOT}" stroke="#4c1d95" stroke-width="1.2" stroke-opacity="0.8"/>

    <!-- Timed Cyberpunk Vehicles -->
    <g class="car-r1" transform="translate(-120, {ROAD_TOP + 4})">
      {cyber_car_right("#172554", "#22d3ee", "#f472b6")}
    </g>
    <g class="car-r2" transform="translate(-120, {ROAD_TOP + 4})">
      {cyber_car_right("#1e1b4b", "#a855f7", "#22d3ee")}
    </g>
    <g class="car-l1" transform="translate(960, {ROAD_TOP + 24})">
      {cyber_car_left("#3b0764", "#f472b6", "#22d3ee")}
    </g>
    <g class="car-l2" transform="translate(960, {ROAD_TOP + 24})">
      {cyber_car_left("#0f172a", "#38bdf8", "#f472b6")}
    </g>

    <!-- Bottom HUD Strip -->
    <rect x="0" y="{ROAD_BOT}" width="{W}" height="{H - ROAD_BOT}" fill="#04020a"/>
    <text x="24" y="454" font-family="ui-monospace,SFMono-Regular,'SF Mono',Menlo,Consolas,monospace" font-size="10.5" fill="#c4b5fd">{contrib_label}</text>
"""

css = """
  .neon-halo {
    animation: neonPulse 3.6s ease-in-out infinite;
  }
  .neon-core {
    animation: neonFlicker 7s steps(1) infinite;
  }
  @keyframes neonPulse {
    0%, 100% { opacity: 0.22; }
    45% { opacity: 0.95; }
    55% { opacity: 1; }
    78% { opacity: 0.35; }
  }
  @keyframes neonFlicker {
    0%, 24%, 26%, 62%, 64%, 66%, 100% { opacity: 1; }
    25% { opacity: 0.35; }
    63% { opacity: 0.45; }
    65% { opacity: 0.25; }
  }
  .flick {
    animation: flick 2.4s steps(1) infinite;
  }
  @keyframes flick {
    50% { opacity: .12; }
  }
  .twk {
    animation: twk 3.6s ease-in-out infinite;
  }
  @keyframes twk {
    0%, 100% { opacity: 0.18; }
    50% { opacity: 0.95; }
  }
  .cloud-r {
    animation: cloudDrift 40s linear infinite;
  }
  @keyframes cloudDrift {
    from { transform: translateX(0px); }
    to { transform: translateX(1180px); }
  }
  .shoot1 {
    opacity: 0;
    animation: shootA 9s linear infinite;
  }
  @keyframes shootA {
    0%, 12% { opacity: 0; transform: translate(110px, 24px); }
    14% { opacity: 1; transform: translate(130px, 31px); }
    21% { opacity: 1; transform: translate(340px, 108px); }
    23%, 100% { opacity: 0; transform: translate(375px, 120px); }
  }
  .shoot2 {
    opacity: 0;
    animation: shootB 12s linear infinite -4.5s;
  }
  @keyframes shootB {
    0%, 18% { opacity: 0; transform: translate(520px, 16px); }
    20% { opacity: 1; transform: translate(540px, 23px); }
    27% { opacity: 1; transform: translate(730px, 92px); }
    29%, 100% { opacity: 0; transform: translate(760px, 103px); }
  }
  .shoot3 {
    opacity: 0;
    animation: shootC 15s linear infinite -9s;
  }
  @keyframes shootC {
    0%, 26% { opacity: 0; transform: translate(260px, 40px); }
    28% { opacity: 1; transform: translate(282px, 48px); }
    35% { opacity: 1; transform: translate(470px, 116px); }
    37%, 100% { opacity: 0; transform: translate(500px, 127px); }
  }
  /* Timed cyberpunk cars passing time to time */
  .car-r1 {
    animation: driveR1 11s linear infinite;
  }
  @keyframes driveR1 {
    0%, 8% { transform: translate(-120px, 406px); opacity: 0; }
    10% { opacity: 1; }
    42% { opacity: 1; }
    46%, 100% { transform: translate(980px, 406px); opacity: 0; }
  }
  .car-r2 {
    animation: driveR2 15s linear infinite -6s;
  }
  @keyframes driveR2 {
    0%, 14% { transform: translate(-120px, 406px); opacity: 0; }
    16% { opacity: 1; }
    48% { opacity: 1; }
    52%, 100% { transform: translate(980px, 406px); opacity: 0; }
  }
  .car-l1 {
    animation: driveL1 13s linear infinite -2s;
  }
  @keyframes driveL1 {
    0%, 10% { transform: translate(960px, 425px); opacity: 0; }
    12% { opacity: 1; }
    46% { opacity: 1; }
    50%, 100% { transform: translate(-140px, 425px); opacity: 0; }
  }
  .car-l2 {
    animation: driveL2 17s linear infinite -10s;
  }
  @keyframes driveL2 {
    0%, 15% { transform: translate(960px, 425px); opacity: 0; }
    17% { opacity: 1; }
    49% { opacity: 1; }
    53%, 100% { transform: translate(-140px, 425px); opacity: 0; }
  }
  @media (prefers-reduced-motion: reduce) {
    * { animation: none !important; }
  }
"""

svg = f'''<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="Ayush Kumar Singh&apos;s year as a cyberpunk neon skyline">
  <style>{css}</style>
  <defs>
    <linearGradient id="dusk" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0" stop-color="#050214"/>
      <stop offset="0.55" stop-color="#190733"/>
      <stop offset="1" stop-color="#3b0c42"/>
    </linearGradient>
    <radialGradient id="nebula" cx="35%" cy="28%" r="55%">
      <stop offset="0%" stop-color="#6d28d9" stop-opacity="0.22"/>
      <stop offset="55%" stop-color="#db2777" stop-opacity="0.08"/>
      <stop offset="100%" stop-color="#050214" stop-opacity="0"/>
    </radialGradient>
    <linearGradient id="shoot-grad" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="#ffffff" stop-opacity="0"/>
      <stop offset="70%" stop-color="#a5b4fc" stop-opacity="0.7"/>
      <stop offset="100%" stop-color="#ffffff" stop-opacity="1"/>
    </linearGradient>
    <linearGradient id="shoot-grad-cyan" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="#22d3ee" stop-opacity="0"/>
      <stop offset="75%" stop-color="#22d3ee" stop-opacity="0.8"/>
      <stop offset="100%" stop-color="#ffffff" stop-opacity="1"/>
    </linearGradient>
    <linearGradient id="shoot-grad-pink" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="#f472b6" stop-opacity="0"/>
      <stop offset="75%" stop-color="#f472b6" stop-opacity="0.8"/>
      <stop offset="100%" stop-color="#ffffff" stop-opacity="1"/>
    </linearGradient>
    <linearGradient id="headlight-r" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0%" stop-color="#bae6fd" stop-opacity="0.8"/>
      <stop offset="100%" stop-color="#bae6fd" stop-opacity="0"/>
    </linearGradient>
    <linearGradient id="headlight-l" x1="1" y1="0" x2="0" y2="0">
      <stop offset="0%" stop-color="#fbcfe8" stop-opacity="0.8"/>
      <stop offset="100%" stop-color="#fbcfe8" stop-opacity="0"/>
    </linearGradient>
    <mask id="moon-mask">
      <rect x="720" y="40" width="90" height="80" fill="#ffffff"/>
      <circle cx="772" cy="70" r="25" fill="#000000"/>
    </mask>
    <filter id="glow" x="-20%" y="-40%" width="140%" height="180%">
      <feGaussianBlur stdDeviation="2.5" result="b"/>
      <feMerge>
        <feMergeNode in="b"/>
        <feMergeNode in="SourceGraphic"/>
      </feMerge>
    </filter>
    <filter id="glow-strong" x="-30%" y="-60%" width="160%" height="220%">
      <feGaussianBlur stdDeviation="6.5" result="b"/>
      <feMerge>
        <feMergeNode in="b"/>
        <feMergeNode in="b"/>
      </feMerge>
    </filter>
    <clipPath id="city">
      <rect width="{W}" height="{H}" rx="18"/>
    </clipPath>
  </defs>
  <g clip-path="url(#city)">
    <rect width="{W}" height="{H}" fill="url(#dusk)"/>
    <rect width="{W}" height="{H}" fill="url(#nebula)"/>
    {"".join(stars_svg)}
    {shooting_stars_svg}
    {moon_svg}
    {"".join(clouds_svg)}
    {skyline_group}
    {neon_board_svg}
    {road_svg}
  </g>
</svg>'''

with open(src_path, "w", encoding="utf-8") as f:
    f.write(svg)

print("Upgraded neon-city.svg successfully, size:", len(svg))
