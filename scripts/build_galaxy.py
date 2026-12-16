#!/usr/bin/env python3
"""Rebuild assets/galaxy.svg focused on DevSecOps, Cloud Sec, AI Sec/Red Teaming, and Offensive Red Team."""

import random
import re

src_path = "/home/s1n9/.gemini/antigravity/scratch/ayus1n9/assets/galaxy.svg"
with open(src_path, "r", encoding="utf-8") as f:
    raw = f.read()

# Keep <defs> and <style> and background + ambient stars up to the rotating spiral group
# Notice in existing galaxy.svg, the rotating group is:
# <g><animateTransform attributeName="transform" type="rotate" from="0 560 196" to="360 560 196" dur="240s" repeatCount="indefinite"/> ... </g>
rot_marker = '<animateTransform attributeName="transform" type="rotate" from="0 560 196" to="360 560 196" dur="240s" repeatCount="indefinite"/>'
core_marker = '<circle cx="560" cy="196" r="3.5" fill="#ffffff" opacity="0.9"/>'
border_marker = '<rect x="0.5" y="0.5" width="859" height="379" rx="19.5" fill="none" stroke="#818cf8" stroke-opacity="0.62"/>'

assert rot_marker in raw and core_marker in raw and border_marker in raw, "Markers not found"

# Extract everything before the rotating galaxy <g>
before_rot = raw.split("<g>\n      \n      \n      " + rot_marker)[0]
if before_rot == raw:
    # fallback if whitespace differs
    idx = raw.index(rot_marker)
    g_start = raw.rindex("<g>", 0, idx)
    before_rot = raw[:g_start]

# Remove avatar clipPath since avatar is removed
before_rot = before_rot.replace('<clipPath id="ayus-avatar-clip"><circle cx="54" cy="56" r="20"/></clipPath>', '')

suffix = border_marker + raw.split(border_marker)[1]

# Generate a wider, richer rotating spiral galaxy centered at (480, 196)
# 4 spiral arms with colors: #4789d1 (DevSecOps), #53c693 (Cloud Sec), #c084fc (AI Sec / Red Team), #f1e05a (Offensive Red Team)
rng = random.Random(77)
CX, CY = 480, 196
arm_colors = ["#4789d1", "#53c693", "#c084fc", "#f1e05a"]
spiral_stars = []
import math
for arm_idx, col in enumerate(arm_colors):
    base_angle = arm_idx * (math.pi / 2)
    for j in range(65):
        t = j / 65.0
        r = 18 + t * 235
        angle = base_angle + t * 2.75 + rng.uniform(-0.32, 0.32)
        sx = CX + r * math.cos(angle)
        sy = CY + r * math.sin(angle) * 0.62
        sr = rng.uniform(0.7, 2.0)
        op = max(0.22, 0.78 - t * 0.48)
        spiral_stars.append(f'<circle cx="{sx:.1f}" cy="{sy:.1f}" r="{sr:.1f}" fill="{col}" opacity="{op:.2f}"/>')

galaxy_core_and_arms = f"""
  <g>
    <animateTransform attributeName="transform" type="rotate" from="0 {CX} {CY}" to="360 {CX} {CY}" dur="240s" repeatCount="indefinite"/>
    {"".join(spiral_stars)}
  </g>
  <ellipse cx="{CX}" cy="{CY}" rx="48" ry="25" fill="#7884f7" opacity="0.09"/>
  <ellipse cx="{CX}" cy="{CY}" rx="20" ry="11" fill="#7884f7" opacity="0.24">
    <animate attributeName="opacity" values="0.16;0.32;0.16" dur="4s" repeatCount="indefinite"/>
  </ellipse>
  <circle cx="{CX}" cy="{CY}" r="3.8" fill="#ffffff" opacity="0.92"/>
"""

# 17 DevSecOps, Cloud Security, AI Security/Red Teaming, and Offensive Red Team nodes
planets = [
    # Inner core pillars
    (542, 196, 8.4, "#f1e05a", "3.8s", "Python · Exploit Dev", "start", 557, 200),
    (418, 196, 8.2, "#53c693", "4.1s", "AWS · IAM Security", "end", 403, 200),
    (480, 138, 8.0, "#c084fc", "3.6s", "LLM Red Teaming", "middle", 480, 120),
    (480, 254, 8.0, "#4789d1", "4.0s", "Docker · Kubernetes", "middle", 480, 276),

    # Upper bands
    (618, 92, 6.8, "#f1e05a", "4.3s", "Nmap · BloodHound", "start", 631, 96),
    (342, 96, 6.5, "#c084fc", "4.5s", "Prompt Injection", "end", 329, 100),
    (586, 144, 6.8, "#c084fc", "3.9s", "Garak · PyRIT", "start", 599, 148),
    (376, 144, 7.6, "#f1e05a", "3.5s", "Burp Suite", "end", 362, 148),

    # Outer horizontal wings
    (242, 196, 6.4, "#53c693", "4.6s", "Prowler · ScoutSuite", "end", 229, 200),
    (712, 196, 6.6, "#f1e05a", "3.7s", "Metasploit · Impacket", "start", 725, 200),

    # Lower bands
    (374, 248, 7.2, "#4789d1", "4.2s", "Trivy · Bandit", "end", 360, 252),
    (588, 248, 7.2, "#4789d1", "4.4s", "CodeQL · CI/CD", "start", 601, 252),
    (214, 272, 6.2, "#c084fc", "4.8s", "AI / RAG Security", "end", 201, 276),
    (332, 312, 6.4, "#53c693", "4.7s", "GuardDuty · CloudTrail", "end", 319, 316),
    (636, 306, 6.4, "#4789d1", "4.3s", "Terraform · IaC Sec", "start", 649, 310),
    (406, 346, 6.2, "#4789d1", "4.5s", "Linux · Suricata · Wazuh", "end", 393, 350),
    (544, 346, 6.0, "#53c693", "4.9s", "GCP · Azure Sec", "start", 557, 350),
]

planet_svg = ["<g>"]
for cx, cy, r, col, dur, label, anchor, lx, ly in planets:
    halo = round(r * 2.5, 1)
    pulse = round(r * 1.18, 1)
    core_r = round(r * 0.42, 1)
    planet_svg.append(
        f'<g>'
        f'<circle cx="{cx}" cy="{cy}" r="{halo}" fill="{col}" opacity="0.16"/>'
        f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{col}">'
        f'<animate attributeName="r" values="{r};{pulse};{r}" dur="{dur}" repeatCount="indefinite"/>'
        f'</circle>'
        f'<circle cx="{cx}" cy="{cy}" r="{core_r}" fill="#ffffff" opacity="0.88"/>'
        f'<text x="{lx}" y="{ly}" text-anchor="{anchor}" font-family="-apple-system,BlinkMacSystemFont,\'Segoe UI\',sans-serif" font-size="11.2" font-weight="700" fill="#e0e7ff">{label}</text>'
        f'</g>'
    )
planet_svg.append("</g>")

# Only keep "Security Toolmaker · Red & Blue Ops" from the top-left header
role_header = """
  <text x="34" y="46" font-family="-apple-system,BlinkMacSystemFont,'Segoe UI',sans-serif" font-size="14" font-weight="700" letter-spacing="0.3" fill="#a5b4fc">Security Toolmaker · Red &amp; Blue Ops</text>
"""

out = before_rot + galaxy_core_and_arms + "".join(planet_svg) + role_header + suffix

with open(src_path, "w", encoding="utf-8") as f:
    f.write(out)

print("Rebuilt galaxy.svg successfully, size:", len(out))
