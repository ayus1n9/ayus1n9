#!/usr/bin/env python3
"""Generate upgraded pixel-room.svg (night/moonlight) and pixel-room-day.svg (daylight)."""

from datetime import datetime, timezone, timedelta
from pathlib import Path

FONT_5X7 = {
    "A": [".###.", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"],
    "Y": ["#...#", "#...#", ".#.#.", "..#..", "..#..", "..#..", "..#.."],
    "U": ["#...#", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."],
    "S": [".####", "#....", "#....", ".###.", "....#", "....#", "####."],
    "1": ["..#..", ".##..", "..#..", "..#..", "..#..", "..#..", ".###."],
    "N": ["#...#", "##..#", "#.#.#", "#..##", "#...#", "#...#", "#...#"],
    "9": [".###.", "#...#", "#...#", ".####", "....#", "....#", ".###."],
}


def render_pixel_text(text: str, start_x: int, start_y: int, color: str = "#2b2118") -> str:
    rects = []
    cx = start_x
    for ch in text:
        for r_idx, row in enumerate(FONT_5X7[ch]):
            for c_idx, cell in enumerate(row):
                if cell == "#":
                    rects.append(f'<rect x="{cx + c_idx}" y="{start_y + r_idx}" width="1" height="1" fill="{color}"/>')
        cx += 6
    return '<g shape-rendering="crispEdges">' + "".join(rects) + "</g>"


def build_svg(mode: str = "dark") -> str:
    is_day = mode == "day"
    clip_suffix = "day" if is_day else "dark"

    wall_bg = "#263044" if is_day else "#1c2130"
    wall_stripe = "#2f3b52" if is_day else "#232a3b"
    floor_bg = "#4b382d" if is_day else "#3a2c24"
    floor_plank = "#3f2f25" if is_day else "#33261f"
    win_sky = "#60a5fa" if is_day else "#141c2b"
    win_sky_hi = "#93c5fd" if is_day else "#141c2b"
    cloud_col = "#f8fafc" if is_day else "#5b6577"

    # Initial clock angles (IST / UTC+5:30)
    ist = timezone(timedelta(hours=5, minutes=30))
    now = datetime.now(ist)
    sec_deg = now.second * 6
    min_deg = now.minute * 6 + now.second * 0.1
    hr_deg = (now.hour % 12) * 30 + now.minute * 0.5

    css = f"""
    .cloud{{animation:drift linear infinite}}
    @keyframes drift{{from{{transform:translateX(-14px)}}to{{transform:translateX(50px)}}}}
    .flicker{{animation:fl 3.2s ease-in-out infinite}}
    @keyframes fl{{50%{{opacity:.11}}}}
    .tw{{animation:tw 2.4s ease-in-out infinite}}
    @keyframes tw{{50%{{opacity:.2}}}}
    .steam{{animation:steam 2.4s ease-out infinite}}
    @keyframes steam{{from{{transform:translateY(0);opacity:.6}}to{{transform:translateY(-6px);opacity:0}}}}
    .sway{{transform-origin:34px 78px;animation:sway 5s ease-in-out infinite}}
    @keyframes sway{{50%{{transform:rotate(2deg)}}}}
    .breathe{{transform-origin:184px 90px;animation:br 3.6s ease-in-out infinite}}
    @keyframes br{{50%{{transform:scaleY(1.06)}}}}
    .tail{{transform-origin:176px 87px;animation:tail 2.8s ease-in-out infinite}}
    @keyframes tail{{50%{{transform:rotate(-14deg)}}}}
    .zzz{{animation:zzz 3s ease-out infinite}}
    @keyframes zzz{{from{{transform:translate(0,0);opacity:0}}30%{{opacity:1}}to{{transform:translate(4px,-8px);opacity:0}}}}
    .blink{{animation:blink 1s step-end infinite}}
    @keyframes blink{{0%,49%{{opacity:1}}50%,100%{{opacity:0}}}}

    /* Ticking wall clock */
    .clk-sec{{transform-origin:192px 16px;animation:tickSec 60s steps(60) infinite}}
    .clk-min{{transform-origin:192px 16px;animation:tickMin 3600s linear infinite}}
    .clk-hr{{transform-origin:192px 16px;animation:tickHr 43200s linear infinite}}
    @keyframes tickSec{{from{{transform:rotate({sec_deg:.1f}deg)}}to{{transform:rotate({sec_deg+360:.1f}deg)}}}}
    @keyframes tickMin{{from{{transform:rotate({min_deg:.1f}deg)}}to{{transform:rotate({min_deg+360:.1f}deg)}}}}
    @keyframes tickHr{{from{{transform:rotate({hr_deg:.1f}deg)}}to{{transform:rotate({hr_deg+360:.1f}deg)}}}}

    /* Boy randomly appearing to code for 14s, 24s, and 18s (10s to 30s) in a 104s loop */
    .boy-move{{animation:boyVisit 104s linear infinite}}
    @keyframes boyVisit{{
      0%{{transform:translateX(115px) translateY(2px);opacity:0}}
      1.5%{{transform:translateX(115px) translateY(2px);opacity:1}}
      3.5%{{transform:translateX(0px) translateY(0px);opacity:1}}
      16.8%{{transform:translateX(0px) translateY(0px);opacity:1}}
      19.2%{{transform:translateX(-145px) translateY(2px);opacity:1}}
      20.0%{{transform:translateX(-145px) translateY(2px);opacity:0}}
      34.5%{{transform:translateX(-145px) translateY(2px);opacity:0}}
      35.2%{{transform:translateX(-145px) translateY(2px);opacity:1}}
      37.5%{{transform:translateX(0px) translateY(0px);opacity:1}}
      60.5%{{transform:translateX(0px) translateY(0px);opacity:1}}
      63.0%{{transform:translateX(115px) translateY(2px);opacity:1}}
      63.8%{{transform:translateX(115px) translateY(2px);opacity:0}}
      71.0%{{transform:translateX(115px) translateY(2px);opacity:0}}
      71.8%{{transform:translateX(115px) translateY(2px);opacity:1}}
      74.0%{{transform:translateX(0px) translateY(0px);opacity:1}}
      91.3%{{transform:translateX(0px) translateY(0px);opacity:1}}
      93.8%{{transform:translateX(115px) translateY(2px);opacity:1}}
      94.5%,100%{{transform:translateX(115px) translateY(2px);opacity:0}}
    }}
    .boy-type-l{{animation:typeL 0.34s steps(2) infinite}}
    .boy-type-r{{animation:typeR 0.34s steps(2) infinite 0.17s}}
    .boy-bob{{animation:bob 1.8s ease-in-out infinite}}
    @keyframes typeL{{0%{{transform:translateY(0)}}50%{{transform:translateY(-1px)}}100%{{transform:translateY(0)}}}}
    @keyframes typeR{{0%{{transform:translateY(0)}}50%{{transform:translateY(-1px)}}100%{{transform:translateY(0)}}}}
    @keyframes bob{{0%,100%{{transform:translateY(0)}}50%{{transform:translateY(0.6px)}}}}

    @media (prefers-reduced-motion: reduce){{
      *{{animation:none!important}}
      .boy-move{{opacity:1;transform:translateX(0px) translateY(0px)}}
    }}
    """

    stripes = "".join(f'<rect x="{x}" y="0" width="8" height="90" fill="{wall_stripe}" opacity=".35"/>' for x in range(0, 220, 16))

    planks = []
    for y, start in [(95, -2), (101, -6), (107, -10)]:
        for x in range(start, 200, 46):
            planks.append(f'<rect x="{x}" y="{y}" width="44" height="1" fill="{floor_plank}"/>')
    planks_svg = "".join(planks)

    if is_day:
        window_sky_content = f"""
        <rect x="8" y="14" width="46" height="19" fill="{win_sky}"/>
        <rect x="8" y="33" width="46" height="19" fill="{win_sky_hi}"/>
        <rect x="41" y="17" width="8" height="8" fill="#fde047"/>
        <rect x="42" y="16" width="6" height="10" fill="#fde047"/>
        <rect x="40" y="18" width="10" height="6" fill="#fef08a" opacity="0.6"/>
        <g class="cloud" style="animation-duration:24s;animation-delay:-2s">
          <rect x="10" y="21" width="13" height="3" fill="{cloud_col}" opacity="0.9"/>
          <rect x="12" y="19" width="8" height="2" fill="{cloud_col}" opacity="0.9"/>
        </g>
        <g class="cloud" style="animation-duration:34s;animation-delay:-12s">
          <rect x="12" y="37" width="12" height="3" fill="{cloud_col}" opacity="0.85"/>
          <rect x="14" y="35" width="7" height="2" fill="{cloud_col}" opacity="0.85"/>
        </g>
        """
        window_light_beam = '<polygon points="8,54 54,54 78,90 12,90" fill="#fef08a" opacity="0.09"/>'
        lamp_beam = ""
    else:
        window_sky_content = f"""
        <rect x="8" y="14" width="46" height="38" fill="{win_sky}"/>
        <rect x="14" y="20" width="1" height="1" fill="#ffffff" class="tw" style="animation-delay:0.0s"/>
        <rect x="37" y="18" width="1" height="1" fill="#ffffff" class="tw" style="animation-delay:0.6s"/>
        <rect x="48" y="28" width="1" height="1" fill="#ffffff" class="tw" style="animation-delay:1.2s"/>
        <rect x="25" y="32" width="1" height="1" fill="#ffffff" class="tw" style="animation-delay:1.8s"/>
        <rect x="17" y="40" width="1" height="1" fill="#ffffff" class="tw" style="animation-delay:2.4s"/>
        <rect x="44" y="42" width="1" height="1" fill="#ffffff" class="tw" style="animation-delay:3.0s"/>
        <rect x="42" y="19" width="6" height="6" fill="#f5f0d8"/>
        <rect x="44" y="19" width="4" height="4" fill="{win_sky}"/>
        <g class="cloud" style="animation-duration:22s;animation-delay:0s">
          <rect x="10" y="20" width="12" height="3" fill="{cloud_col}"/>
          <rect x="12" y="18" width="7" height="2" fill="{cloud_col}"/>
        </g>
        <g class="cloud" style="animation-duration:31s;animation-delay:-7s">
          <rect x="10" y="29" width="12" height="3" fill="{cloud_col}"/>
          <rect x="12" y="27" width="7" height="2" fill="{cloud_col}"/>
        </g>
        <g class="cloud" style="animation-duration:40s;animation-delay:-14s">
          <rect x="10" y="38" width="12" height="3" fill="{cloud_col}"/>
          <rect x="12" y="36" width="7" height="2" fill="{cloud_col}"/>
        </g>
        """
        window_light_beam = '<polygon points="8,54 54,54 70,90 10,90" fill="#93c5fd" opacity="0.04"/>'
        lamp_beam = '<polygon points="59,39 69,39 76,69 52,69" fill="#f2cc60" opacity=".08" class="flicker"/>'

    poster_glyphs = render_pixel_text("AYUS1N9", 91, 4, "#2b2118")

    # Chair + Coding boy rendered AFTER screen_overlay so boy's head sits cleanly in front of desk/monitor edge!
    foreground_chair_and_boy = """
    <g transform="scale(4)" shape-rendering="crispEdges">
      <!-- Desk Chair Seat & Post -->
      <rect x="106" y="76" width="18" height="3" fill="#30363d"/>
      <rect x="113" y="79" width="3" height="11" fill="#30363d"/>

      <!-- Coding Boy (sits on chair, types on keyboard, visits 14s / 24s / 18s) -->
      <g class="boy-move">
        <g class="boy-bob">
          <rect x="109" y="54" width="9" height="2" fill="#22d3ee"/>
          <rect x="108" y="56" width="2" height="4" fill="#22d3ee"/>
          <rect x="117" y="56" width="2" height="4" fill="#22d3ee"/>
          <rect x="110" y="55" width="7" height="3" fill="#1e1b2e"/>
          <rect x="110" y="58" width="7" height="4" fill="#f3c6a5"/>
          <rect x="111" y="56" width="5" height="2" fill="#2d2640"/>
          <rect x="108" y="62" width="11" height="12" fill="#4338ca"/>
          <rect x="109" y="62" width="9" height="2" fill="#312e81"/>
          <rect x="110" y="64" width="7" height="9" fill="#4f46e5"/>
          <g class="boy-type-l">
            <rect x="106" y="65" width="3" height="4" fill="#4338ca"/>
            <rect x="106" y="68" width="3" height="2" fill="#f3c6a5"/>
          </g>
          <g class="boy-type-r">
            <rect x="118" y="65" width="3" height="4" fill="#4338ca"/>
            <rect x="118" y="68" width="3" height="2" fill="#f3c6a5"/>
          </g>
          <rect x="109" y="74" width="9" height="3" fill="#1e293b"/>
          <rect x="109" y="77" width="3" height="10" fill="#1e293b"/>
          <rect x="115" y="77" width="3" height="10" fill="#1e293b"/>
          <rect x="108" y="87" width="4" height="3" fill="#e2e8f0"/>
          <rect x="115" y="87" width="4" height="3" fill="#e2e8f0"/>
          <rect x="108" y="89" width="4" height="1" fill="#22d3ee"/>
          <rect x="115" y="89" width="4" height="1" fill="#22d3ee"/>
        </g>
      </g>

      <!-- Chair Backrest Rim -->
      <rect x="121" y="65" width="3" height="14" fill="#30363d"/>
    </g>
    """

    # Larger, super clear monitor screen:
    # Monitor bezel: x=68..156 (w=88), y=15..57 (h=42)
    # Screen: x=70..154 (w=84), y=17..54 (h=37) -> root: x=280, y=68, w=336, h=148
    screen_overlay = f"""
  <defs>
    <clipPath id="scr-ayus-{clip_suffix}">
      <rect x="280" y="68" width="336" height="148"/>
    </clipPath>
  </defs>
  <g clip-path="url(#scr-ayus-{clip_suffix})" font-family="ui-monospace,SFMono-Regular,'SF Mono',Menlo,Consolas,monospace">
    <rect x="280" y="68" width="336" height="148" fill="#050505"/>
    <rect x="280" y="68" width="336" height="15" fill="#111111"/>
    <circle cx="290" cy="75.5" r="2.5" fill="#ff5f56"/>
    <circle cx="299" cy="75.5" r="2.5" fill="#ffbd2e"/>
    <circle cx="308" cy="75.5" r="2.5" fill="#27c93f"/>
    <text x="454" y="78.2" text-anchor="middle" font-size="8.0" fill="#888888">ayus1n9@github — ~/security</text>

    <text x="292" y="98" font-size="9.2" fill="#00ff41" font-weight="700">$ whoami</text>
    <text x="292" y="111" font-size="9.2" fill="#ffffff">cybersecurity enthusiast</text>

    <text x="292" y="128" font-size="9.2" fill="#00ff41" font-weight="700">$ cat interests.txt</text>
    <text x="292" y="141" font-size="8.2" fill="#ffffff">cloud-security   devsecops   penetration-testing</text>
    <text x="292" y="153" font-size="8.2" fill="#ffffff">ai-security   linux   network-security</text>
    <text x="292" y="165" font-size="8.2" fill="#ffffff">malware-analysis</text>

    <text x="292" y="182" font-size="9.2" fill="#00ff41" font-weight="700">$ systemctl status learning</text>
    <text x="292" y="195" font-size="8.3" fill="#ffffff">● learning.service - Continuous Learning</text>
    <text x="292" y="206" font-size="8.3" fill="#00ff41">Loaded: loaded  ·  Active: active (running)</text>
    <rect x="280" y="68" width="336" height="148" fill="#00ff41" opacity="0.025" class="flicker"/>
  </g>
    """

    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="880" height="448" viewBox="0 0 880 448" role="img" aria-label="Ayush Kumar Singh&apos;s pixel studio ({mode})">
  <style>{css}</style>
  <defs>
    <clipPath id="room-ayus-{clip_suffix}">
      <rect width="880" height="448" rx="12"/>
    </clipPath>
    <clipPath id="sky-ayus-{clip_suffix}">
      <rect x="8" y="14" width="46" height="38"/>
    </clipPath>
  </defs>
  <g clip-path="url(#room-ayus-{clip_suffix})">
    <g transform="scale(4)" shape-rendering="crispEdges">
      <rect x="0" y="0" width="220" height="90" fill="{wall_bg}"/>
      {stripes}
      <rect x="0" y="88" width="220" height="2" fill="#563a27"/>
      <rect x="0" y="90" width="220" height="22" fill="{floor_bg}"/>
      {planks_svg}

      <!-- Window (Daylight vs Moonlight) -->
      <rect x="6" y="12" width="50" height="42" fill="#11151d"/>
      <g clip-path="url(#sky-ayus-{clip_suffix})">
        {window_sky_content}
      </g>
      <rect x="30" y="14" width="2" height="38" fill="#11151d"/>
      <rect x="8" y="32" width="46" height="2" fill="#11151d"/>
      <rect x="4" y="54" width="54" height="3" fill="#6b4a32"/>
      {window_light_beam}

      <!-- Framed Name Plate (AYUS1N9) -->
      <rect x="78" y="1" width="67" height="12" fill="#11151d"/>
      <rect x="79" y="2" width="65" height="10" fill="#f4e9d4"/>
      {poster_glyphs}

      <!-- Ticking Wall Clock -->
      <circle cx="192" cy="16" r="7" fill="#f4e9d4"/>
      <circle cx="192" cy="16" r="7" fill="none" stroke="#11151d" stroke-width="1.2"/>
      <line x1="192" y1="16" x2="192" y2="12.2" stroke="#2b2118" stroke-width="1.1" stroke-linecap="round" class="clk-hr"/>
      <line x1="192" y1="16" x2="192" y2="10.8" stroke="#2b2118" stroke-width="0.8" stroke-linecap="round" class="clk-min"/>
      <line x1="192" y1="16" x2="192" y2="10.4" stroke="#dc2626" stroke-width="0.5" stroke-linecap="round" class="clk-sec"/>
      <circle cx="192" cy="16" r="0.8" fill="#11151d"/>

      <!-- Bookshelf & Trophies -->
      <rect x="170" y="44" width="44" height="2" fill="#6b4a32"/>
      <rect x="170" y="46" width="44" height="1" fill="#563a27"/>
      <rect x="170" y="62" width="44" height="2" fill="#6b4a32"/>
      <rect x="170" y="64" width="44" height="1" fill="#563a27"/>
      <rect x="171" y="33" width="7" height="11" fill="#3572A5"/>
      <rect x="171" y="35" width="7" height="1" fill="#204e81"/>
      <rect x="179" y="35" width="6" height="9" fill="#f1e05a"/>
      <rect x="179" y="37" width="6" height="1" fill="#9d923b"/>
      <rect x="186" y="34" width="4" height="10" fill="#41b883"/>
      <rect x="186" y="36" width="4" height="1" fill="#2a7855"/>
      <rect x="191" y="32" width="3" height="12" fill="#083fa1"/>
      <rect x="191" y="34" width="3" height="1" fill="#052969"/>
      <rect x="195" y="34" width="2" height="10" fill="#e34c26"/>
      <rect x="195" y="36" width="2" height="1" fill="#943119"/>
      <rect x="200" y="56" width="4" height="3" fill="#e3b341"/>
      <rect x="201" y="59" width="2" height="2" fill="#e3b341"/>
      <rect x="200" y="61" width="4" height="1" fill="#9e6a03"/>
      <rect x="205" y="56" width="4" height="3" fill="#e3b341"/>
      <rect x="206" y="59" width="2" height="2" fill="#e3b341"/>
      <rect x="205" y="61" width="4" height="1" fill="#9e6a03"/>
      <rect x="210" y="56" width="4" height="3" fill="#e3b341"/>
      <rect x="211" y="59" width="2" height="2" fill="#e3b341"/>
      <rect x="210" y="61" width="4" height="1" fill="#9e6a03"/>

      <!-- Desk Lamp -->
      <rect x="62" y="39" width="2" height="30" fill="#3b4252"/>
      <rect x="58" y="34" width="11" height="5" fill="#f2cc60"/>
      {lamp_beam}

      <!-- Larger Monitor Bezel & Stand -->
      <rect x="68" y="15" width="88" height="42" fill="#3b4252"/>
      <rect x="70" y="17" width="84" height="37" fill="#050505"/>
      <rect x="109" y="57" width="6" height="11" fill="#3b4252"/>
      <rect x="101" y="67" width="22" height="2" fill="#3b4252"/>

      <!-- Wide Desk -->
      <rect x="58" y="69" width="110" height="4" fill="#6b4a32"/>
      <rect x="58" y="73" width="110" height="2" fill="#563a27"/>
      <rect x="62" y="75" width="3" height="15" fill="#563a27"/>
      <rect x="160" y="75" width="3" height="15" fill="#563a27"/>

      <!-- Keyboard & Steaming Mug -->
      <rect x="98" y="67" width="30" height="2" fill="#3b4252"/>
      <rect x="99" y="67" width="28" height="1" fill="#626875"/>
      <rect x="157" y="61" width="6" height="8" fill="#d9d2c3"/>
      <rect x="163" y="63" width="2" height="3" fill="#d9d2c3"/>
      <rect x="158" y="57" width="1" height="3" fill="#c9d1d9" class="steam" style="animation-delay:0.0s" opacity=".6"/>
      <rect x="160" y="57" width="1" height="3" fill="#c9d1d9" class="steam" style="animation-delay:0.5s" opacity=".6"/>
      <rect x="162" y="57" width="1" height="3" fill="#c9d1d9" class="steam" style="animation-delay:1.0s" opacity=".6"/>

      <!-- Plant -->
      <rect x="28" y="78" width="12" height="12" fill="#9a5b3a"/>
      <rect x="27" y="78" width="14" height="2" fill="#7b492e"/>
      <rect x="33" y="62" width="2" height="16" fill="#2ea043" class="sway"/>
      <rect x="28" y="66" width="6" height="3" fill="#2ea043" class="sway"/>
      <rect x="35" y="64" width="7" height="3" fill="#2ea043" class="sway"/>
      <rect x="26" y="71" width="7" height="3" fill="#2ea043" class="sway"/>
      <rect x="36" y="70" width="6" height="3" fill="#2ea043" class="sway"/>

      <!-- Sleeping Cat -->
      <g class="breathe">
        <rect x="176" y="84" width="16" height="6" fill="#e8a65d"/>
        <rect x="188" y="81" width="6" height="5" fill="#e8a65d"/>
        <rect x="188" y="80" width="2" height="2" fill="#c47f3a"/>
        <rect x="192" y="80" width="2" height="2" fill="#c47f3a"/>
        <rect x="178" y="86" width="10" height="1" fill="#c47f3a"/>
      </g>
      <g class="tail">
        <rect x="170" y="86" width="7" height="2" fill="#c47f3a"/>
      </g>
      <g class="zzz">
        <g shape-rendering="crispEdges">
          <rect x="196" y="72" width="4" height="0.8" fill="#9198a1"/>
          <rect x="199.2" y="72.8" width="0.8" height="0.8" fill="#9198a1"/>
          <rect x="198.4" y="73.6" width="0.8" height="0.8" fill="#9198a1"/>
          <rect x="197.6" y="74.4" width="0.8" height="0.8" fill="#9198a1"/>
          <rect x="196.8" y="75.2" width="0.8" height="0.8" fill="#9198a1"/>
          <rect x="196" y="76" width="0.8" height="0.8" fill="#9198a1"/>
          <rect x="196" y="76.8" width="4" height="0.8" fill="#9198a1"/>
        </g>
      </g>
    </g>
    {screen_overlay}
    {foreground_chair_and_boy}
  </g>
</svg>'''
    return svg


def main():
    base = Path("/home/s1n9/.gemini/antigravity/scratch/ayus1n9/assets")
    for mode, fname in [("dark", "pixel-room.svg"), ("day", "pixel-room-day.svg")]:
        content = build_svg(mode)
        (base / fname).write_text(content, encoding="utf-8")
        print(f"Wrote {fname} ({len(content)} bytes)")


if __name__ == "__main__":
    main()
