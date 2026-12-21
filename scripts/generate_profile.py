#!/usr/bin/env python3
"""Generate self-contained animated SVG artwork for Haresh Sainaath's GitHub profile (Design v2: Editorial System Dossier)."""
import argparse
import base64
import json
import re
import urllib.request
from datetime import date, datetime, timedelta, timezone
from html.parser import HTMLParser
from math import hypot
from pathlib import Path
from xml.sax.saxutils import escape

ROOT = Path(__file__).resolve().parents[1]

THEMES = {
    "dark": {
        "bg": "#09090B",
        "surface": "#111115",
        "surface2": "#16161C",
        "console": "#0D0D11",
        "border": "#26262F",
        "border_strong": "#383846",
        "grid": "#17171E",
        "text": "#FAFAFA",
        "text2": "#D4D4D8",
        "muted": "#9A9AA6",
        "dim": "#636370",
        "accent": "#FF5A1F",
        "accent_soft": "#FF5A1F",
        "accent_bg": "#24130D",
        "accent_border": "#5C2614",
        "tag_bg": "#1A1A22",
        "tag_border": "#2B2B36",
        "tag_text": "#E4E4E7",
        "levels": ["#16161C", "#421D11", "#853114", "#CC4616", "#FF5A1F"],
        "snake": "#FAFAFA",
        "snake_glow": "#FF5A1F",
        "frame_bg": "#0E0E12",
    },
    "light": {
        "bg": "#F7F7F4",
        "surface": "#FFFFFF",
        "surface2": "#F0F0EC",
        "console": "#121216",
        "border": "#E0E0D9",
        "border_strong": "#C8C8BE",
        "grid": "#EAEAE3",
        "text": "#0B0B0E",
        "text2": "#27272A",
        "muted": "#5A5A64",
        "dim": "#858590",
        "accent": "#D93800",
        "accent_soft": "#E84C14",
        "accent_bg": "#FDECE6",
        "accent_border": "#F5B8A3",
        "tag_bg": "#F2F2EE",
        "tag_border": "#DFDFD6",
        "tag_text": "#18181B",
        "levels": ["#E8E8E2", "#F8D1C2", "#F29B79", "#E56535", "#D93800"],
        "snake": "#0B0B0E",
        "snake_glow": "#D93800",
        "frame_bg": "#FFFFFF",
    },
}

SANS = "system-ui,-apple-system,'Segoe UI',Helvetica,Arial,sans-serif"
MONO = "ui-monospace,SFMono-Regular,Menlo,Monaco,Consolas,monospace"


def svg_open(w, h, title, c, extra_css=""):
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="{escape(title)}">
<title>{escape(title)}</title>
<defs>
  <pattern id="dotgrid" width="24" height="24" patternUnits="userSpaceOnUse">
    <circle cx="1" cy="1" r="0.9" fill="{c['grid']}"/>
  </pattern>
  <linearGradient id="scanGrad" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0%" stop-color="{c['accent']}" stop-opacity="0"/>
    <stop offset="50%" stop-color="{c['accent']}" stop-opacity="0.32"/>
    <stop offset="100%" stop-color="{c['accent']}" stop-opacity="0"/>
  </linearGradient>
  <linearGradient id="accentSweep" x1="0" y1="0" x2="1" y2="0">
    <stop offset="0%" stop-color="{c['accent']}" stop-opacity="0"/>
    <stop offset="50%" stop-color="{c['accent']}" stop-opacity="0.9"/>
    <stop offset="100%" stop-color="{c['accent']}" stop-opacity="0"/>
  </linearGradient>
</defs>
<style>
  .sans {{ font-family: {SANS}; }}
  .mono {{ font-family: {MONO}; }}
  @keyframes pulse {{ 0%,100% {{ opacity: 1; }} 50% {{ opacity: 0.25; }} }}
  @keyframes blink {{ 0%,49% {{ opacity: 1; }} 50%,100% {{ opacity: 0; }} }}
  @keyframes scan {{ 0% {{ transform: translateY(-40px); opacity: 0; }} 10% {{ opacity: 1; }} 85% {{ opacity: 1; }} 100% {{ transform: translateY(310px); opacity: 0; }} }}
  @keyframes phaseA {{ 0%,28% {{ opacity: 1; }} 33%,95% {{ opacity: 0; }} 100% {{ opacity: 1; }} }}
  @keyframes phaseB {{ 0%,28% {{ opacity: 0; }} 33%,61% {{ opacity: 1; }} 66%,100% {{ opacity: 0; }} }}
  @keyframes phaseC {{ 0%,61% {{ opacity: 0; }} 66%,95% {{ opacity: 1; }} 100% {{ opacity: 0; }} }}
  @keyframes busMove {{ 0% {{ transform: translateX(-180px); opacity: 0; }} 12% {{ opacity: 1; }} 88% {{ opacity: 1; }} 100% {{ transform: translateX(1180px); opacity: 0; }} }}
  @keyframes orbitSpin {{ 0% {{ transform: rotate(0deg); }} 100% {{ transform: rotate(360deg); }} }}
  @keyframes orbitRev {{ 0% {{ transform: rotate(360deg); }} 100% {{ transform: rotate(0deg); }} }}
  @keyframes travel {{ from {{ stroke-dashoffset: var(--start); }} to {{ stroke-dashoffset: var(--end); }} }}
  .pulse {{ animation: pulse 2.4s ease-in-out infinite; }}
  .blink {{ animation: blink 1.1s steps(1) infinite; }}
  .scanline {{ animation: scan 6.5s ease-in-out infinite; }}
  .phase-a {{ animation: phaseA 12s ease-in-out infinite; }}
  .phase-b {{ animation: phaseB 12s ease-in-out infinite; }}
  .phase-c {{ animation: phaseC 12s ease-in-out infinite; }}
  .bus-pulse {{ animation: busMove 5.5s linear infinite; }}
  .orbit-cw {{ transform-origin: 966px 258px; animation: orbitSpin 28s linear infinite; }}
  .orbit-ccw {{ transform-origin: 966px 258px; animation: orbitRev 20s linear infinite; }}
  {extra_css}
  @media (prefers-reduced-motion: reduce) {{
    .pulse, .blink, .scanline, .phase-a, .phase-b, .phase-c, .bus-pulse, .orbit-cw, .orbit-ccw, .snake {{
      animation: none !important;
    }}
    .phase-b, .phase-c {{ opacity: 0 !important; }}
    .phase-a {{ opacity: 1 !important; }}
  }}
</style>
<rect width="{w}" height="{h}" rx="18" fill="{c['bg']}" stroke="{c['border']}" stroke-width="1.2"/>
<rect x="1" y="1" width="{w-2}" height="{h-2}" rx="17" fill="url(#dotgrid)"/>"""


def mono_label(x, y, s, fill, size=11, anchor="start", extra="", tracking=1.4):
    return f'<text class="mono" x="{x}" y="{y}" fill="{fill}" font-size="{size}" letter-spacing="{tracking}" text-anchor="{anchor}" {extra}>{escape(s)}</text>'


def sans_text(x, y, s, fill, size=16, weight=500, anchor="start", extra=""):
    return f'<text class="sans" x="{x}" y="{y}" fill="{fill}" font-size="{size}" font-weight="{weight}" text-anchor="{anchor}" {extra}>{escape(s)}</text>'


def load_portrait_data_uri():
    p = ROOT / "assets" / "portrait.png"
    b64 = base64.b64encode(p.read_bytes()).decode("ascii")
    return f"data:image/png;base64,{b64}"


def hero_desktop(profile, c, with_photo=True, total_contribs=None):
    w, h = 1200, 620
    first, last = profile["name"].split(" ", 1)
    phases = profile["phases"]
    title = f'{profile["name"]} — {profile["role_line"]}. {profile["line_one"]} {profile["line_two"]}'
    s = [svg_open(w, h, title, c)]

    # Top telemetry bar
    s += [
        f'<line x1="36" y1="54" x2="{w-36}" y2="54" stroke="{c["border"]}" stroke-width="1"/>',
        f'<rect x="36" y="21" width="10" height="10" rx="2" fill="{c["accent"]}"/>',
        mono_label(56, 30, profile["sys_id"], c["text"], 11, extra='font-weight="600"'),
        mono_label(236, 30, profile["location"], c["muted"], 11),
        f'<circle class="pulse" cx="944" cy="26" r="4" fill="{c["accent"]}"/>',
        mono_label(w - 36, 30, "STATUS: " + profile["status"], c["muted"], 10.5, anchor="end"),
    ]

    # Left Editorial Column (x=36..740)
    s += [
        mono_label(36, 98, profile["headline_kicker"], c["accent"], 11.5, extra='font-weight="600"'),
        sans_text(34, 174, first.upper(), c["text"], 76, 800, extra='letter-spacing="-2.5"'),
        sans_text(34, 248, last.upper(), c["text"], 76, 800, extra='letter-spacing="-2.5"'),
        # Role pill + degree
        f'<rect x="36" y="272" width="186" height="28" rx="6" fill="{c["accent_bg"]}" stroke="{c["accent_border"]}" stroke-width="1"/>',
        mono_label(129, 290, profile["role"], c["accent"], 11, anchor="middle", extra='font-weight="700"'),
        mono_label(238, 290, profile["school"], c["muted"], 11.5),
        # Tagline
        sans_text(36, 344, profile["line_one"] + " ", c["text"], 26, 700, extra='letter-spacing="-0.4"'),
        sans_text(244, 344, profile["line_two"], c["muted"], 26, 500, extra='letter-spacing="-0.4"'),
    ]

    # System Telemetry Console (always crisp dark terminal plate so it pops in both themes)
    con_y = 374
    con_w = 706
    con_h = 128
    s += [
        f'<rect x="36" y="{con_y}" width="{con_w}" height="{con_h}" rx="12" fill="{c["console"]}" stroke="{c["border_strong"]}" stroke-width="1"/>',
        f'<line x1="36" y1="{con_y+36}" x2="{36+con_w}" y2="{con_y+36}" stroke="#26262F" stroke-width="1"/>',
        f'<circle cx="56" cy="{con_y+18}" r="4" fill="#FF5A1F"/>',
        f'<circle cx="71" cy="{con_y+18}" r="4" fill="#3F3F46"/>',
        f'<circle cx="86" cy="{con_y+18}" r="4" fill="#3F3F46"/>',
        mono_label(104, con_y + 22, profile["terminal"], "#E4E4E7", 11.5),
        mono_label(36 + con_w - 18, con_y + 22, "LIVE", "#FF5A1F", 10, anchor="end"),
        f'<text class="mono" x="56" y="{con_y+72}" fill="#FF5A1F" font-size="14" font-weight="700">▸</text>',
        f'<g class="phase-a"><text class="mono" x="76" y="{con_y+72}" fill="#FAFAFA" font-size="14.5">{escape(phases[0])}</text></g>',
        f'<g class="phase-b"><text class="mono" x="76" y="{con_y+72}" fill="#FAFAFA" font-size="14.5">{escape(phases[1])}</text></g>',
        f'<g class="phase-c"><text class="mono" x="76" y="{con_y+72}" fill="#FAFAFA" font-size="14.5">{escape(phases[2])}</text></g>',
        f'<rect class="blink" x="{36+con_w-28}" y="{con_y+59}" width="8" height="15" rx="1" fill="#FF5A1F"/>',
        mono_label(56, con_y + 106, profile["stack_line"], "#8E8E9A", 11),
    ]

    # Bottom mini spec strip on left
    spec_y = 524
    s += [
        f'<line x1="36" y1="{spec_y}" x2="742" y2="{spec_y}" stroke="{c["border"]}" stroke-width="1"/>',
        mono_label(36, spec_y + 22, "MODE", c["dim"], 9.5),
        mono_label(36, spec_y + 40, profile["learning"], c["text2"], 10.5),
        f'<line x1="368" y1="{spec_y+10}" x2="368" y2="{spec_y+44}" stroke="{c["border"]}" stroke-width="1"/>',
        mono_label(388, spec_y + 22, "LOCATION", c["dim"], 9.5),
        mono_label(388, spec_y + 40, profile["school_detail"], c["text2"], 10.5),
    ]

    # Right Dossier Column (x=780..1164, width=384)
    rx, rw = 780, 384
    s += [
        f'<rect x="{rx}" y="78" width="{rw}" height="486" rx="14" fill="{c["surface"]}" stroke="{c["border"]}" stroke-width="1.2"/>',
        # Header bar inside right card
        mono_label(rx + 20, 106, "DOSSIER // 06" if with_photo else "TOPOLOGY // LIVE", c["muted"], 10),
        mono_label(rx + rw - 20, 106, "@" + profile["username"], c["accent"], 10, anchor="end", extra='font-weight="600"'),
        f'<line x1="{rx+20}" y1="118" x2="{rx+rw-20}" y2="118" stroke="{c["border"]}" stroke-width="1"/>',
    ]

    if with_photo:
        # Framed 296x296 square tile (native 400x400 -> downscaled, ultra sharp!)
        px, py, ps = rx + 44, 136, 296
        uri = load_portrait_data_uri()
        s += [
            f'<clipPath id="photoClip"><rect x="{px}" y="{py}" width="{ps}" height="{ps}" rx="12"/></clipPath>',
            f'<rect x="{px-4}" y="{py-4}" width="{ps+8}" height="{ps+8}" rx="15" fill="{c["frame_bg"]}" stroke="{c["border_strong"]}" stroke-width="1"/>',
            f'<image href="{uri}" x="{px}" y="{py}" width="{ps}" height="{ps}" preserveAspectRatio="xMidYMid slice" clip-path="url(#photoClip)"/>',
            # Subtle scanline sweep inside photo clip
            f'<g clip-path="url(#photoClip)"><rect class="scanline" x="{px}" y="{py}" width="{ps}" height="32" fill="url(#scanGrad)"/></g>',
            # Precision viewfinder corner brackets
            f'<path d="M{px+10},{py+24} L{px+10},{py+10} L{px+24},{py+10}" fill="none" stroke="{c["accent"]}" stroke-width="2" stroke-linecap="round"/>',
            f'<path d="M{px+ps-24},{py+10} L{px+ps-10},{py+10} L{px+ps-10},{py+24}" fill="none" stroke="{c["accent"]}" stroke-width="2" stroke-linecap="round"/>',
            f'<path d="M{px+10},{py+ps-24} L{px+10},{py+ps-10} L{px+24},{py+ps-10}" fill="none" stroke="{c["accent"]}" stroke-width="2" stroke-linecap="round"/>',
            f'<path d="M{px+ps-24},{py+ps-10} L{px+ps-10},{py+ps-10} L{px+ps-10},{py+ps-24}" fill="none" stroke="{c["accent"]}" stroke-width="2" stroke-linecap="round"/>',
            # Photo footer metadata strip
            f'<line x1="{rx+20}" y1="454" x2="{rx+rw-20}" y2="454" stroke="{c["border"]}" stroke-width="1"/>',
            sans_text(rx + 20, 484, profile["name"], c["text"], 19, 700),
            mono_label(rx + 20, 504, "APPLIED AI · MULTI-AGENT · FULL-STACK", c["muted"], 9.5),
            f'<rect x="{rx+20}" y="520" width="96" height="24" rx="5" fill="{c["tag_bg"]}" stroke="{c["tag_border"]}"/>',
            mono_label(rx + 68, 535, "COIMBATORE", c["tag_text"], 9.5, anchor="middle"),
            f'<rect x="{rx+124}" y="520" width="110" height="24" rx="5" fill="{c["tag_bg"]}" stroke="{c["tag_border"]}"/>',
            mono_label(rx + 179, 535, "SKCT · 2024–28", c["tag_text"], 9.5, anchor="middle"),
            f'<rect x="{rx+242}" y="520" width="122" height="24" rx="5" fill="{c["accent_bg"]}" stroke="{c["accent_border"]}"/>',
            mono_label(rx + 303, 535, "OPEN TO BUILD", c["accent"], 9.5, anchor="middle", extra='font-weight="600"'),
        ]
    else:
        # Alternate No-Photo Hero: Animated Architectural System Topology & Signal Radar
        cx, cy = rx + rw // 2, 276
        s += [
            f'<rect x="{rx+20}" y="134" width="{rw-40}" height="288" rx="12" fill="{c["surface2"]}" stroke="{c["border"]}" stroke-width="1"/>',
            # Crosshairs
            f'<line x1="{cx}" y1="150" x2="{cx}" y2="406" stroke="{c["border"]}" stroke-width="1" stroke-dasharray="3 4"/>',
            f'<line x1="{rx+38}" y1="{cy}" x2="{rx+rw-38}" y2="{cy}" stroke="{c["border"]}" stroke-width="1" stroke-dasharray="3 4"/>',
            # Concentric rings
            f'<circle cx="{cx}" cy="{cy}" r="112" fill="none" stroke="{c["border_strong"]}" stroke-width="1" stroke-dasharray="4 6"/>',
            f'<circle cx="{cx}" cy="{cy}" r="76" fill="none" stroke="{c["border_strong"]}" stroke-width="1.2"/>',
            f'<circle cx="{cx}" cy="{cy}" r="40" fill="{c["accent_bg"]}" stroke="{c["accent"]}" stroke-width="1.5"/>',
            # Animated rotating arcs & nodes
            f'<g class="orbit-cw" style="transform-origin:{cx}px {cy}px">',
            f'  <path d="M{cx},{cy-112} A112,112 0 0,1 {cx+97},{cy-56}" fill="none" stroke="{c["accent"]}" stroke-width="2.2" stroke-linecap="round"/>',
            f'  <circle cx="{cx+97}" cy="{cy-56}" r="4.5" fill="{c["accent"]}"/>',
            f'  <circle cx="{cx-97}" cy="{cy+56}" r="3.5" fill="{c["text"]}"/>',
            '</g>',
            f'<g class="orbit-ccw" style="transform-origin:{cx}px {cy}px">',
            f'  <path d="M{cx-76},{cy} A76,76 0 0,1 {cx},{cy-76}" fill="none" stroke="{c["text"]}" stroke-width="1.6" stroke-linecap="round" opacity="0.7"/>',
            f'  <circle cx="{cx-76}" cy="{cy}" r="4" fill="{c["accent"]}"/>',
            '</g>',
            # Center Monogram
            sans_text(cx, cy + 10, profile["monogram"], c["accent"], 28, 800, anchor="middle", extra='letter-spacing="1"'),
            # Corner node labels
            mono_label(rx + 32, 156, "AGENTS", c["muted"], 9.5),
            mono_label(rx + rw - 32, 156, "RAG", c["muted"], 9.5, anchor="end"),
            mono_label(rx + 32, 408, "MOBILE", c["muted"], 9.5),
            mono_label(rx + rw - 32, 408, "EDGE AI", c["muted"], 9.5, anchor="end"),
            # Bottom spec rows inside right card
            f'<line x1="{rx+20}" y1="444" x2="{rx+rw-20}" y2="444" stroke="{c["border"]}" stroke-width="1"/>',
            mono_label(rx + 20, 468, "ARCHITECTURE", c["dim"], 9.5),
            sans_text(rx + 20, 490, "End-to-End Applied AI & Full-Stack", c["text"], 15, 600),
            f'<rect x="{rx+20}" y="512" width="106" height="24" rx="5" fill="{c["tag_bg"]}" stroke="{c["tag_border"]}"/>',
            mono_label(rx + 73, 527, f"{total_contribs:,} CONTRIBS" if total_contribs else "ACTIVE BUILDER", c["tag_text"], 9.2, anchor="middle", tracking=0.5),
            f'<rect x="{rx+134}" y="512" width="106" height="24" rx="5" fill="{c["tag_bg"]}" stroke="{c["tag_border"]}"/>',
            mono_label(rx + 187, 527, "APP STORE", c["tag_text"], 9.5, anchor="middle"),
            f'<rect x="{rx+248}" y="512" width="116" height="24" rx="5" fill="{c["accent_bg"]}" stroke="{c["accent_border"]}"/>',
            mono_label(rx + 306, 527, "OPEN TO BUILD", c["accent"], 9.5, anchor="middle", extra='font-weight="600"'),
        ]

    # Bottom global footer rule
    s += [
        f'<line x1="36" y1="584" x2="{w-36}" y2="584" stroke="{c["border"]}" stroke-width="1"/>',
        mono_label(36, 605, profile["footer"], c["dim"], 10),
        mono_label(w - 36, 605, "@" + profile["username"] + " // 2026", c["muted"], 10, anchor="end"),
        "</svg>",
    ]
    return "\n".join(s)


def hero_mobile(profile, c):
    w, h = 480, 740
    first, last = profile["name"].split(" ", 1)
    phases = profile["phases"]
    uri = load_portrait_data_uri()
    title = f'{profile["name"]} — {profile["role_line"]}'
    s = [svg_open(w, h, title, c)]

    # Top bar
    s += [
        f'<rect x="24" y="20" width="9" height="9" rx="2" fill="{c["accent"]}"/>',
        mono_label(41, 28, profile["sys_id"], c["text"], 10.5, extra='font-weight="600"'),
        f'<circle class="pulse" cx="318" cy="24" r="3.5" fill="{c["accent"]}"/>',
        mono_label(329, 28, profile["status"], c["muted"], 9.5),
        f'<line x1="24" y1="46" x2="{w-24}" y2="46" stroke="{c["border"]}" stroke-width="1"/>',
    ]

    # Centered sharp 260x260 photo tile (well below 400x400 native!)
    px, py, ps = 110, 66, 260
    s += [
        f'<clipPath id="mPhotoClip"><rect x="{px}" y="{py}" width="{ps}" height="{ps}" rx="14"/></clipPath>',
        f'<rect x="{px-4}" y="{py-4}" width="{ps+8}" height="{ps+8}" rx="17" fill="{c["frame_bg"]}" stroke="{c["border_strong"]}" stroke-width="1.2"/>',
        f'<image href="{uri}" x="{px}" y="{py}" width="{ps}" height="{ps}" preserveAspectRatio="xMidYMid slice" clip-path="url(#mPhotoClip)"/>',
        f'<g clip-path="url(#mPhotoClip)"><rect class="scanline" x="{px}" y="{py}" width="{ps}" height="28" fill="url(#scanGrad)"/></g>',
        f'<path d="M{px+10},{py+22} L{px+10},{py+10} L{px+22},{py+10}" fill="none" stroke="{c["accent"]}" stroke-width="2" stroke-linecap="round"/>',
        f'<path d="M{px+ps-22},{py+10} L{px+ps-10},{py+10} L{px+ps-10},{py+22}" fill="none" stroke="{c["accent"]}" stroke-width="2" stroke-linecap="round"/>',
        f'<path d="M{px+10},{py+ps-22} L{px+10},{py+ps-10} L{px+22},{py+ps-10}" fill="none" stroke="{c["accent"]}" stroke-width="2" stroke-linecap="round"/>',
        f'<path d="M{px+ps-22},{py+ps-10} L{px+ps-10},{py+ps-10} L{px+ps-10},{py+ps-22}" fill="none" stroke="{c["accent"]}" stroke-width="2" stroke-linecap="round"/>',
    ]

    # Centered Big Editorial Name & Role
    s += [
        sans_text(w // 2, 378, f"{first.upper()} {last.upper()}", c["text"], 36, 800, anchor="middle", extra='letter-spacing="-1"'),
        f'<rect x="148" y="394" width="184" height="26" rx="6" fill="{c["accent_bg"]}" stroke="{c["accent_border"]}"/>',
        mono_label(w // 2, 411, profile["role"], c["accent"], 10.5, anchor="middle", extra='font-weight="700"'),
        sans_text(w // 2, 452, profile["line_one"] + " " + profile["line_two"], c["text2"], 18, 600, anchor="middle"),
        mono_label(w // 2, 478, profile["school"], c["muted"], 10.5, anchor="middle"),
    ]

    # Compact Console Box
    cy = 502
    s += [
        f'<rect x="24" y="{cy}" width="{w-48}" height="122" rx="12" fill="{c["console"]}" stroke="{c["border_strong"]}"/>',
        f'<line x1="24" y1="{cy+32}" x2="{w-24}" y2="{cy+32}" stroke="#26262F" stroke-width="1"/>',
        f'<circle cx="42" cy="{cy+16}" r="3.5" fill="#FF5A1F"/>',
        mono_label(56, cy + 20, "$ ./haresh --build", "#E4E4E7", 11),
        f'<g class="phase-a"><text class="mono" x="40" y="{cy+64}" fill="#FAFAFA" font-size="12.5">▸ Multi-agent systems &amp; hybrid RAG</text></g>',
        f'<g class="phase-b"><text class="mono" x="40" y="{cy+64}" fill="#FAFAFA" font-size="12.5">▸ Frontend, motion &amp; mobile apps</text></g>',
        f'<g class="phase-c"><text class="mono" x="40" y="{cy+64}" fill="#FAFAFA" font-size="12.5">▸ APIs, edge AI &amp; desktop tools</text></g>',
        mono_label(40, cy + 98, "Python · TypeScript · Next.js · FastAPI", "#8E8E9A", 10.5),
    ]

    # Bottom tags & footer
    s += [
        mono_label(w // 2, 662, profile["school_detail"], c["muted"], 10.5, anchor="middle"),
        f'<line x1="24" y1="692" x2="{w-24}" y2="692" stroke="{c["border"]}" stroke-width="1"/>',
        mono_label(24, 718, profile["footer"], c["dim"], 9.5),
        mono_label(w - 24, 718, "@" + profile["username"], c["accent"], 9.5, anchor="end"),
        "</svg>",
    ]
    return "\n".join(s)



# ---------------------------------------------------------------------------
# v2.1: logo icons, pictograms and extra motion
# ---------------------------------------------------------------------------
ICON_DIR = ROOT / "icons"

# key -> (file, display name, brand colour)
LOGOS = {
    "python": ("python.svg", "Python", "#3776AB"),
    "java": ("java.svg", "Java", "#E76F00"),
    "typescript": ("typescript.svg", "TypeScript", "#3178C6"),
    "javascript": ("javascript.svg", "JavaScript", "#F7DF1E"),
    "react": ("react.svg", "React", "#61DAFB"),
    "nextjs": ("nextdotjs.svg", "Next.js", "#A1A1AA"),
    "reactnative": ("dv-reactnative.svg", "React Native", "#61DAFB"),
    "expo": ("expo.svg", "Expo", "#A1A1AA"),
    "flutter": ("flutter.svg", "Flutter", "#54C5F8"),
    "dart": ("dart.svg", "Dart", "#0175C2"),
    "tailwind": ("tailwindcss.svg", "Tailwind", "#06B6D4"),
    "fastapi": ("fastapi.svg", "FastAPI", "#009688"),
    "nodejs": ("nodedotjs.svg", "Node.js", "#5FA04E"),
    "springboot": ("springboot.svg", "Spring Boot", "#6DB33F"),
    "supabase": ("supabase.svg", "Supabase", "#3FCF8E"),
    "postgresql": ("postgresql.svg", "PostgreSQL", "#4169E1"),
    "firebase": ("firebase.svg", "Firebase", "#FFCA28"),
    "sqlite": ("sqlite.svg", "SQLite", "#5B9BD5"),
    "prisma": ("prisma.svg", "Prisma", "#8B9BB4"),
    "qdrant": ("qdrant.svg", "Qdrant", "#DC244C"),
    "redis": ("redis.svg", "Redis", "#FF4438"),
    "docker": ("docker.svg", "Docker", "#2496ED"),
    "kubernetes": ("kubernetes.svg", "Kubernetes", "#326CE5"),
    "aws": ("amazonwebservices.svg", "AWS", "#FF9900"),
    "azure": ("microsoftazure.svg", "Azure", "#0078D4"),
    "gcp": ("googlecloud.svg", "GCP", "#4285F4"),
    "githubactions": ("githubactions.svg", "Actions", "#2088FF"),
    "git": ("git.svg", "Git", "#F05032"),
    "rust": ("rust.svg", "Rust", "#DEA584"),
    "tauri": ("tauri.svg", "Tauri", "#24C8D8"),
    "pytorch": ("pytorch.svg", "PyTorch", "#EE4C2C"),
    "tensorflow": ("tensorflow.svg", "TensorFlow", "#FF6F00"),
    "opencv": ("opencv.svg", "OpenCV", "#7B68EE"),
    "langchain": ("langchain.svg", "LangChain", "#3FCF8E"),
    "langgraph": ("langgraph.svg", "LangGraph", "#3FCF8E"),
    "onnx": ("onnx.svg", "ONNX", "#5B8DEF"),
    "ollama": ("ollama.svg", "Ollama", "#A1A1AA"),
    "mediapipe": ("mediapipe.svg", "MediaPipe", "#0097A7"),
    "playwright": ("playwright.svg", "Playwright", "#2EAD33"),
    "spark": ("apachespark.svg", "Spark", "#E25A1C"),
    "huggingface": ("huggingface.svg", "HF", "#FFD21E"),
}

_ICON_CACHE = {}


def _lum(hex_color):
    h = hex_color.lstrip("#")
    r, g, b = (int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def icon_theme_colors(c):
    return "dark" if c["bg"].lower() in ("#09090b",) else "light"


def logo_symbol(key):
    """Return (symbol_markup, viewbox_size) for a logo, defining it once per SVG via <symbol>."""
    if key in _ICON_CACHE:
        return _ICON_CACHE[key]
    fname = LOGOS[key][0]
    raw = (ICON_DIR / fname).read_text(encoding="utf-8")
    vb = re.search(r'viewBox="([^"]+)"', raw)
    size = float(vb.group(1).split()[2]) if vb else 24.0
    inner = re.sub(r"^.*?<svg[^>]*>", "", raw, count=1, flags=re.S)
    inner = re.sub(r"</svg>\s*$", "", inner, flags=re.S)
    inner = re.sub(r"<title>.*?</title>", "", inner, flags=re.S)
    _ICON_CACHE[key] = (inner.strip(), size)
    return _ICON_CACHE[key]


def logo_defs(keys):
    out = []
    for k in sorted(set(keys)):
        inner, size = logo_symbol(k)
        out.append(f'<symbol id="lg-{k}" viewBox="0 0 {size:g} {size:g}" overflow="visible">{inner}</symbol>')
    return "\n".join(out)


def logo_color(key, theme, c):
    col = LOGOS[key][2]
    l = _lum(col)
    if theme == "dark" and l < 0.16:
        return "#D4D4D8"
    if theme == "light" and l > 0.82:
        return "#52525B"
    if theme == "light" and l > 0.55:
        # light brand colours (yellow, cyan) get darkened slightly for contrast on white
        h = col.lstrip("#")
        return "#" + "".join(f"{int(int(h[i:i+2], 16) * 0.78):02X}" for i in (0, 2, 4))
    return col


def logo_use(key, x, y, size, theme, c, extra=""):
    """Place a logo with its top-left at (x, y)."""
    _, vbs = logo_symbol(key)
    fname = LOGOS[key][0]
    if fname.startswith("dv-"):
        # devicon keeps its own fills
        return f'<use href="#lg-{key}" x="{x:.1f}" y="{y:.1f}" width="{size}" height="{size}" {extra}/>'
    return (f'<use href="#lg-{key}" x="{x:.1f}" y="{y:.1f}" width="{size}" height="{size}" '
            f'fill="{logo_color(key, theme, c)}" {extra}/>')


# Hand-drawn line pictograms on a 24x24 grid (stroke-based).
PICTO = {
    "heart": '<path d="M12 20.5s-7.5-4.6-7.5-10A4.2 4.2 0 0 1 12 7.6a4.2 4.2 0 0 1 7.5 2.9c0 5.4-7.5 10-7.5 10z"/><path class="ecg" d="M6.5 12.4h2.6l1.3-2.6 2 4.6 1.4-2h3.7"/>',
    "car": '<path d="M4 16v-3.2l1.8-4.3A2 2 0 0 1 7.6 7h8.8a2 2 0 0 1 1.8 1.5L20 12.8V16"/><path d="M3 16h18v2.2h-2.4V16M5.4 18.2H3V16"/><circle cx="7" cy="16" r="1.3"/><circle cx="17" cy="16" r="1.3"/><path d="M5.2 12.6h13.6"/>',
    "shield": '<path d="M12 3.2 19 6v5.4c0 4.3-3 7.8-7 9.4-4-1.6-7-5.1-7-9.4V6z"/><path d="m8.8 12 2.2 2.2 4.3-4.4"/>',
    "docsearch": '<path d="M6 3.5h7.5L18 8v5"/><path d="M13.5 3.5V8H18"/><path d="M6 3.5v17h6"/><path d="M8.6 9.5h3M8.6 12.5h2.4"/><circle cx="15.6" cy="16" r="3"/><path d="m17.8 18.2 2.4 2.4"/>',
    "lifebuoy": '<circle cx="12" cy="12" r="8.5"/><circle cx="12" cy="12" r="3.4"/><path d="m6 6 3.6 3.6M18 6l-3.6 3.6M6 18l3.6-3.6M18 18l-3.6-3.6"/>',
    "eye": '<path d="M2.5 12S6 5.8 12 5.8 21.5 12 21.5 12 18 18.2 12 18.2 2.5 12 2.5 12z"/><circle cx="12" cy="12" r="3"/>',
    "plane": '<path d="M21 3 3.5 10.2l7 2.6 2.6 7z"/><path d="M21 3 10.5 12.8"/>',
    "play": '<rect x="3" y="4.5" width="12.5" height="15" rx="2.5"/><path d="m8 9 4 3-4 3z" /><path d="M18 8h3M18 12h3M18 16h3"/>',
    "calendar": '<rect x="3.5" y="5" width="17" height="15.5" rx="2.5"/><path d="M3.5 9.5h17M8 3v4M16 3v4"/><path d="M7.5 13h2M11 13h2M14.5 13h2M7.5 16.5h2M11 16.5h2"/>',
    "flame": '<path d="M12 3s1 3.2-1.2 5.4C8.6 10.6 7 12.2 7 15a5 5 0 0 0 10 0c0-2.2-1-3.6-2-4.6 0 1.6-.8 2.6-1.8 3 .8-3.4-.2-7.4-1.2-10.4z"/>',
    "bolt": '<path d="M13 2.5 4.5 13.5H11l-1 8 8.5-11H12z"/>',
    "layers": '<path d="m12 3.5 8.5 4.5-8.5 4.5L3.5 8z"/><path d="m3.5 12 8.5 4.5 8.5-4.5"/><path d="m3.5 16 8.5 4.5 8.5-4.5"/>',
    "chip": '<rect x="6" y="6" width="12" height="12" rx="2"/><rect x="9.5" y="9.5" width="5" height="5" rx="1"/><path d="M9 3v3M15 3v3M9 18v3M15 18v3M3 9h3M3 15h3M18 9h3M18 15h3"/>',
    "terminal": '<rect x="3" y="4.5" width="18" height="15" rx="2.5"/><path d="m7 9.5 3 2.5-3 2.5M12.5 14.5H17"/>',
}


def picto(name, x, y, size, color, sw=1.8, cls="", extra=""):
    s = size / 24
    return (f'<g transform="translate({x:.1f} {y:.1f}) scale({s:.4f})" fill="none" stroke="{color}" '
            f'stroke-width="{sw}" stroke-linecap="round" stroke-linejoin="round" class="{cls}" {extra}>'
            f'{PICTO[name]}</g>')


def stack_icons(keys, x, y, size, theme, c, gap=10, label=True):
    """Row of small logo icons with tiny names underneath. Returns markup."""
    out = []
    cx = x
    for k in keys:
        out.append(f'<rect x="{cx:.1f}" y="{y:.1f}" width="{size + 12}" height="{size + 12}" rx="8" fill="{c["tag_bg"]}" stroke="{c["tag_border"]}"/>')
        out.append(logo_use(k, cx + 6, y + 6, size, theme, c))
        if label:
            out.append(mono_label(cx + (size + 12) / 2, y + size + 26, LOGOS[k][1], c["muted"], 9, anchor="middle", tracking=0.3))
        cx += size + 12 + gap
    return out


EXTRA_CSS = """
  @keyframes marqL { from { transform: translateX(0); } to { transform: translateX(var(--mw)); } }
  @keyframes marqR { from { transform: translateX(var(--mw)); } to { transform: translateX(0); } }
  @keyframes floaty { 0%,100% { transform: translateY(0); } 50% { transform: translateY(-5px); } }
  @keyframes glowseq { 0%,100% { opacity: .0; } 6% { opacity: .9; } 14% { opacity: 0; } }
  @keyframes dashflow { to { stroke-dashoffset: -28; } }
  @keyframes ecgdraw { 0% { stroke-dashoffset: 26; } 60%,100% { stroke-dashoffset: 0; } }
  @keyframes ripple { 0% { transform: scale(.6); opacity: .8; } 100% { transform: scale(1.5); opacity: 0; } }
  @keyframes bob { 0%,100% { transform: translate(0,0); } 50% { transform: translate(4px,-4px); } }
  @keyframes sweepx { 0% { transform: translateX(-260px); } 100% { transform: translateX(1260px); } }
  @keyframes typer { 0% { width: 0; } 100% { width: 100%; } }
  @keyframes spin { to { transform: rotate(360deg); } }
  @keyframes pop { 0%,100% { transform: scale(1); } 50% { transform: scale(1.08); } }
  .marq-l { animation: marqL 46s linear infinite; }
  .marq-r { animation: marqR 52s linear infinite; }
  .floaty { animation: floaty 4.2s ease-in-out infinite; }
  .glowseq { opacity: 0; animation: glowseq 9s ease-in-out infinite; }
  .dashflow { stroke-dasharray: 6 8; animation: dashflow 1.6s linear infinite; }
  .ecg { stroke-dasharray: 26; animation: ecgdraw 2.4s ease-in-out infinite; }
  .ripple { animation: ripple 2.6s ease-out infinite; transform-box: fill-box; transform-origin: center; }
  .bob { animation: bob 3.6s ease-in-out infinite; }
  .sweepx { animation: sweepx 7s linear infinite; }
  .spin-slow { animation: spin 18s linear infinite; transform-box: fill-box; transform-origin: center; }
  @media (prefers-reduced-motion: reduce) {
    .marq-l, .marq-r, .floaty, .glowseq, .dashflow, .ecg, .ripple, .bob, .sweepx, .spin-slow { animation: none !important; }
    .glowseq { opacity: 0 !important; }
  }
"""


def inject_defs(svg, defs_markup, css):
    svg = svg.replace("</defs>", defs_markup + "\n</defs>", 1)
    svg = svg.replace("</style>", css + "\n</style>", 1)
    return svg


PROJECT_VIS = {
    "Manastej": {"icon": "heart", "stack": ["nextjs", "reactnative", "expo", "supabase"], "desc": "Mental-health platform: web, mobile, admin & hiring apps."},
    "Nexa Ride": {"icon": "car", "stack": ["reactnative", "aws"], "desc": "Ride-hailing app across 15+ screens, on the Apple App Store."},
    "Phalanx": {"icon": "shield", "stack": ["langgraph", "playwright"], "desc": "Multi-persona agents test app flows & flag security issues."},
    "DocPilot": {"icon": "docsearch", "stack": ["langgraph", "qdrant", "fastapi"], "desc": "FastAPI docs Q&A with hybrid search, reranking & citations."},
    "ReliefStream": {"icon": "lifebuoy", "stack": ["fastapi", "ollama"], "desc": "Social rescue posts turned into a live flood-rescue map."},
    "AURA": {"icon": "eye", "stack": ["mediapipe", "onnx", "fastapi"], "desc": "On-device driver-safety copilot with local RAG alerts."},
    "AeroOps": {"icon": "plane", "stack": ["spark", "springboot", "redis"], "desc": "Flight-delay & engine-life models on 1.66M flights."},
    "REEL2Notes": {"icon": "play", "stack": ["python", "ollama", "fastapi", "docker"], "desc": "Tech reels turned into structured study notes, locally."},
}


def icon_badge(name, cx, cy, r, c, anim=""):
    """Circular badge with a pictogram, plus a soft animated ring."""
    return [
        f'<circle class="ripple" cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="{c["accent"]}" stroke-width="1.2" style="animation-delay:{anim}"/>',
        f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{c["accent_bg"]}" stroke="{c["accent_border"]}" stroke-width="1.2"/>',
        picto(name, cx - r * 0.58, cy - r * 0.58, r * 1.16, c["accent"], sw=1.9),
    ]


def projects_bento(profile, c):
    theme = icon_theme_colors(c)
    w, h = 1200, 720
    all_keys = [k for v in PROJECT_VIS.values() for k in v["stack"]]
    s = [svg_open(w, h, "Selected builds: Manastej, Nexa Ride, Phalanx, DocPilot, ReliefStream, AURA, AeroOps, REEL2Notes", c)]
    s = [inject_defs(s[0], logo_defs(all_keys), EXTRA_CSS)]

    s += [
        f'<rect x="36" y="34" width="12" height="12" rx="3" fill="{c["accent"]}"/>',
        sans_text(60, 48, profile["projects_title"], c["text"], 28, 800, extra='letter-spacing="-0.6"'),
        mono_label(w - 36, 47, "08", c["accent"], 14, anchor="end", extra='font-weight="700"'),
        f'<line x1="36" y1="70" x2="{w-36}" y2="70" stroke="{c["border"]}" stroke-width="1"/>',
    ]

    # Flagship row
    for i, fp in enumerate(profile["flagships"]):
        vis = PROJECT_VIS[fp["name"]]
        x = 36 + i * 574
        y, cw, ch = 92, 554, 190
        s += [
            f'<rect x="{x}" y="{y}" width="{cw}" height="{ch}" rx="14" fill="{c["surface"]}" stroke="{c["border_strong"]}" stroke-width="1.2"/>',
            f'<rect x="{x}" y="{y+22}" width="3.5" height="146" rx="2" fill="{c["accent"]}"/>',
        ]
        s += icon_badge(vis["icon"], x + 66, y + 70, 32, c, f"{i * 0.8}s")
        s += [
            sans_text(x + 116, y + 64, fp["name"], c["text"], 26, 800, extra='letter-spacing="-0.4"'),
            mono_label(x + 117, y + 88, fp["badge"], c["accent"], 10, extra='font-weight="600"'),
            sans_text(x + 116, y + 118, vis["desc"], c["text2"], 14, 400),
            mono_label(x + cw - 22, y + 30, fp["meta"], c["dim"], 9.2, anchor="end", tracking=0.5),
        ]
        s += stack_icons(vis["stack"], x + 116, y + 132, 24, theme, c, gap=44, label=True)
        # animated connector dots from badge to stack
        s.append(f'<path class="dashflow" d="M{x+66},{y+104} L{x+66},{y+150} L{x+108},{y+150}" fill="none" stroke="{c["accent"]}" stroke-width="1.4" opacity="0.7"/>')

    # 3x2 grid
    for idx, p in enumerate(profile["projects"]):
        vis = PROJECT_VIS[p["name"]]
        col, row = idx % 3, idx // 3
        cw, ch = 362, 192
        x = 36 + col * 383
        y = 302 + row * 208
        s += [
            f'<rect x="{x}" y="{y}" width="{cw}" height="{ch}" rx="13" fill="{c["surface"]}" stroke="{c["border"]}" stroke-width="1"/>',
        ]
        s += icon_badge(vis["icon"], x + 44, y + 46, 24, c, f"{(idx + 2) * 0.45}s")
        s += [
            sans_text(x + 82, y + 44, p["name"], c["text"], 21, 800, extra='letter-spacing="-0.3"'),
            mono_label(x + 83, y + 63, p["category"], c["muted"], 9.2, tracking=0.8),
            sans_text(x + 20, y + 98, vis["desc"], c["text2"], 13.2, 400),
            f'<line x1="{x+20}" y1="{y+114}" x2="{x+cw-20}" y2="{y+114}" stroke="{c["border"]}" stroke-width="1"/>',
        ]
        s += stack_icons(vis["stack"], x + 20, y + 126, 22, theme, c, gap=40, label=True)

    s += [
        f'<line x1="36" y1="694" x2="{w-36}" y2="694" stroke="{c["border"]}" stroke-width="1"/>',
        mono_label(36, 710, profile["projects_footer"], c["dim"], 10),
        mono_label(w - 36, 710, "↓", c["accent"], 14, anchor="end"),
        "</svg>",
    ]
    return "\n".join(s)


TOOLKIT_ROWS = [
    ["python", "java", "typescript", "javascript", "pytorch", "tensorflow", "langchain", "langgraph", "opencv", "onnx", "ollama", "huggingface", "mediapipe", "playwright"],
    ["nextjs", "react", "reactnative", "expo", "flutter", "dart", "tailwind", "fastapi", "nodejs", "springboot", "supabase", "postgresql", "firebase", "sqlite", "prisma", "qdrant", "redis", "docker", "kubernetes", "aws", "azure", "gcp", "githubactions", "git", "rust", "tauri", "spark"],
]
TOOLKIT_GROUPS = [
    ("chip", ["python", "pytorch", "langchain", "langgraph", "opencv"]),
    ("layers", ["nextjs", "react", "reactnative", "flutter", "typescript"]),
    ("bolt", ["fastapi", "nodejs", "supabase", "postgresql", "qdrant"]),
    ("terminal", ["rust", "tauri", "docker", "aws", "githubactions"]),
]


def toolkit_matrix(profile, c):
    theme = icon_theme_colors(c)
    w, h = 1200, 520
    keys = [k for r in TOOLKIT_ROWS for k in r] + [k for _, ks in TOOLKIT_GROUPS for k in ks]
    s = [inject_defs(svg_open(w, h, "Tech stack: animated logo strips for Python, Java, TypeScript, React, Next.js, React Native, Flutter, FastAPI, Node.js, Spring Boot, Supabase, PostgreSQL, Docker, AWS and more", c),
                     logo_defs(keys), EXTRA_CSS)]
    s += [
        f'<rect x="36" y="34" width="12" height="12" rx="3" fill="{c["accent"]}"/>',
        sans_text(60, 48, profile["toolkit_title"], c["text"], 28, 800, extra='letter-spacing="-0.6"'),
        f'<line x1="36" y1="70" x2="{w-36}" y2="70" stroke="{c["border"]}" stroke-width="1"/>',
    ]

    # Two scrolling logo strips, opposite directions
    tile_w, gap, tile_h = 104, 14, 108
    step = tile_w + gap
    clip_x, clip_w = 20, w - 40
    s.append(f'<clipPath id="stripClip"><rect x="{clip_x}" y="80" width="{clip_w}" height="250"/></clipPath>')
    s.append('<g clip-path="url(#stripClip)">')
    for ri, row in enumerate(TOOLKIT_ROWS):
        y = 88 + ri * 122
        n = len(row)
        loop_w = n * step
        cls = "marq-l" if ri == 0 else "marq-r"
        s.append(f'<g class="{cls}" style="--mw:-{loop_w}px">')
        for rep in range(3):
            for j, k in enumerate(row):
                x = 36 + rep * loop_w + j * step - (loop_w if ri == 1 else 0)
                delay = (j % 7) * 1.25 + ri * 0.6
                float_delay = ((j * 0.37 + ri * 0.9) % 4.2)
                s.append(f'<g class="floaty" style="animation-delay:-{float_delay:.2f}s">')
                s.append(f'<rect x="{x}" y="{y}" width="{tile_w}" height="{tile_h}" rx="14" fill="{c["surface"]}" stroke="{c["border"]}" stroke-width="1"/>')
                s.append(f'<rect class="glowseq" x="{x}" y="{y}" width="{tile_w}" height="{tile_h}" rx="14" fill="none" stroke="{c["accent"]}" stroke-width="2" style="animation-delay:{delay:.2f}s"/>')
                s.append(logo_use(k, x + (tile_w - 50) / 2, y + 16, 50, theme, c))
                s.append(mono_label(x + tile_w / 2, y + 92, LOGOS[k][1], c["text2"], 11, anchor="middle", tracking=0.2))
                s.append('</g>')
        s.append('</g>')
    s.append('</g>')
    # edge fades
    s.append(f'<defs><linearGradient id="fadeL" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="{c["bg"]}"/><stop offset="1" stop-color="{c["bg"]}" stop-opacity="0"/></linearGradient>'
             f'<linearGradient id="fadeR" x1="1" y1="0" x2="0" y2="0"><stop offset="0" stop-color="{c["bg"]}"/><stop offset="1" stop-color="{c["bg"]}" stop-opacity="0"/></linearGradient></defs>')
    s.append(f'<rect x="1" y="80" width="70" height="252" fill="url(#fadeL)"/>')
    s.append(f'<rect x="{w-71}" y="80" width="70" height="252" fill="url(#fadeR)"/>')

    # Four category clusters with pictogram + animated connecting bus
    bus_y = 356
    s += [
        f'<line x1="36" y1="{bus_y}" x2="{w-36}" y2="{bus_y}" stroke="{c["border_strong"]}" stroke-width="1.5"/>',
        f'<line class="dashflow" x1="36" y1="{bus_y}" x2="{w-36}" y2="{bus_y}" stroke="{c["accent"]}" stroke-width="1.5" opacity="0.8"/>',
    ]
    for i, (pic, ks) in enumerate(TOOLKIT_GROUPS):
        cw = 266
        x = 36 + i * 287
        mid = x + cw // 2
        y = 378
        s += [
            f'<line x1="{mid}" y1="{bus_y}" x2="{mid}" y2="{y}" stroke="{c["border_strong"]}" stroke-width="1.2"/>',
            f'<circle cx="{mid}" cy="{bus_y}" r="4.5" fill="{c["bg"]}" stroke="{c["accent"]}" stroke-width="2"/>',
            f'<rect x="{x}" y="{y}" width="{cw}" height="104" rx="13" fill="{c["surface"]}" stroke="{c["border"]}" stroke-width="1"/>',
            f'<circle cx="{x+34}" cy="{y+30}" r="17" fill="{c["accent_bg"]}" stroke="{c["accent_border"]}"/>',
            picto(pic, x + 23, y + 19, 22, c["accent"], sw=1.9),
            mono_label(x + 60, y + 34, f"0{i+1}", c["muted"], 11),
        ]
        ix = x + 18
        for k in ks:
            s.append(logo_use(k, ix, y + 60, 30, theme, c))
            ix += 47

    s += [
        f'<line x1="36" y1="498" x2="{w-36}" y2="498" stroke="{c["border"]}" stroke-width="1"/>',
        "</svg>",
    ]
    return "\n".join(s)


# --- GitHub Contribution Calendar Parser & Refresh (identical contract to live repo) ---
class CalendarParser(HTMLParser):
    def __init__(self):
        super().__init__()
        self._days = {}
        self._id_to_date = {}
        self._current_tip_for = None
        self._tip_buf = []

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == "td" and "data-date" in a:
            d = a["data-date"]
            lvl = int(a.get("data-level", "0"))
            self._days[d] = {"date": d, "count": 0, "level": lvl}
            if "id" in a:
                self._id_to_date[a["id"]] = d
        elif tag == "tool-tip" and a.get("for") in self._id_to_date:
            self._current_tip_for = self._id_to_date[a["for"]]
            self._tip_buf = []

    def handle_data(self, data):
        if self._current_tip_for is not None:
            self._tip_buf.append(data)

    def handle_endtag(self, tag):
        if tag == "tool-tip" and self._current_tip_for is not None:
            txt = "".join(self._tip_buf).strip()
            m = re.search(r"(\d+)\s+contribution", txt)
            if m:
                self._days[self._current_tip_for]["count"] = int(m.group(1))
            self._current_tip_for = None
            self._tip_buf = []

    def days(self):
        return [self._days[k] for k in sorted(self._days)]


def validate_days(days):
    if not days:
        raise ValueError("Contribution calendar is empty")
    for d in days:
        date.fromisoformat(d["date"])
        if not isinstance(d["count"], int) or d["count"] < 0:
            raise ValueError(f"Invalid contribution count: {d}")
        if not isinstance(d["level"], int) or not 0 <= d["level"] <= 4:
            raise ValueError(f"Invalid contribution level: {d}")


def refresh(username):
    request = urllib.request.Request(
        f"https://github.com/users/{username}/contributions",
        headers={"User-Agent": "GitHub-profile-artwork", "Accept": "text/html"},
    )
    with urllib.request.urlopen(request, timeout=30) as response:
        html = response.read().decode("utf-8")
    parser = CalendarParser()
    parser.feed(html)
    days = parser.days()
    validate_days(days)
    today = datetime.now(timezone.utc).date()
    if not 365 <= len(days) <= 372:
        raise ValueError(f"Expected a full contribution year, got {len(days)} days")
    if not today - timedelta(days=1) <= date.fromisoformat(days[-1]["date"]) <= today:
        raise ValueError("GitHub returned an outdated or future calendar")
    return {"username": username, "updated": today.isoformat(), "days": days}


def metrics(days):
    streak = longest = 0
    for day in days:
        streak = streak + 1 if day["count"] else 0
        longest = max(longest, streak)
    return sum(d["count"] for d in days), sum(d["count"] > 0 for d in days), longest


def activity_heatmap(snapshot, c):
    days = snapshot["days"]
    validate_days(days)
    total, active, longest = metrics(days)
    w, h = 1200, 415
    s = [inject_defs(svg_open(w, h, f'Public contribution activity for {snapshot["username"]}, updated {snapshot["updated"]}', c), logo_defs(["githubactions"]), EXTRA_CSS)]

    # Header
    s += [
        picto("calendar", 34, 26, 22, c["accent"], sw=1.9), mono_label(66, 42, "GITHUB ACTIVITY", c["accent"], 11, extra='font-weight="600"'),
        mono_label(w - 36, 42, "SNAPSHOT // " + snapshot["updated"], c["muted"], 10.5, anchor="end"),
    ]

    # 3 KPI blocks
    kpis = [
        (36, f"{total:,}", "CONTRIBUTIONS", "bolt"),
        (340, f"{active:,}", "ACTIVE DAYS", "calendar"),
        (644, f"{longest:,}", "LONGEST STREAK", "flame"),
    ]
    for x, val, lbl, pic in kpis:
        vw = len(val) * 23
        s += [
            sans_text(x, 100, val, c["text"], 38, 800, extra='letter-spacing="-1"'),
            picto(pic, x + vw + 10, 74, 24, c["accent"], sw=1.9),
            mono_label(x, 122, lbl, c["muted"], 10),
        ]

    # Heatmap plate
    s.append(f'<rect x="36" y="146" width="{w-72}" height="214" rx="14" fill="{c["surface"]}" stroke="{c["border"]}" stroke-width="1"/>')

    first = date.fromisoformat(days[0]["date"])
    origin = first - timedelta(days=(first.weekday() + 1) % 7)
    positions = []
    for day in days:
        offset = (date.fromisoformat(day["date"]) - origin).days
        week, row = divmod(offset, 7)
        x, y = 78 + week * 20, 174 + row * 20
        positions.append((week, row, x + 7, y + 7))
        s.append(
            f'<rect x="{x}" y="{y}" width="14" height="14" rx="3" '
            f'fill="{c["levels"][day["level"]]}"><title>{day["date"]}: '
            f'{day["count"]} contributions</title></rect>'
        )

    for row, name in [(1, "M"), (3, "W"), (5, "F")]:
        s.append(mono_label(54, 185 + row * 20, name, c["dim"], 10))

    # Animated signal-tracer snake
    positions.sort(key=lambda p: (p[0], p[1] if p[0] % 2 == 0 else -p[1]))
    path = "M" + " L".join(f"{p[2]},{p[3]}" for p in positions)
    length = sum(hypot(b[2] - a[2], b[3] - a[3]) for a, b in zip(positions, positions[1:]))
    tail = length * 0.018
    s.append(
        f'<path class="snake" d="{path}" fill="none" '
        f'stroke="{c["snake_glow"]}" stroke-width="11" stroke-linecap="round" opacity="0.35" '
        f'stroke-linejoin="round" stroke-dasharray="{tail:.2f} {length + tail:.2f}" '
        f'style="--start:{tail:.2f};--end:{-length:.2f};animation:travel 30s linear infinite"/>'
    )
    s.append(
        f'<path class="snake" d="{path}" fill="none" '
        f'stroke="{c["snake"]}" stroke-width="5.5" stroke-linecap="round" '
        f'stroke-linejoin="round" stroke-dasharray="{tail:.2f} {length + tail:.2f}" '
        f'style="--start:{tail:.2f};--end:{-length:.2f};animation:travel 30s linear infinite"/>'
    )

    # Legend inside heatmap plate
    s += [
        mono_label(78, 342, days[0]["date"] + " → " + days[-1]["date"], c["muted"], 10.5),
        mono_label(930, 342, "LESS", c["dim"], 9.5),
        mono_label(1108, 342, "MORE", c["dim"], 9.5),
    ]
    for i, color in enumerate(c["levels"]):
        s.append(f'<rect x="{972 + i * 25}" y="330" width="15" height="15" rx="3" fill="{color}"/>')

    # Footer
    s += [
        
        logo_use("githubactions", w - 58, 376, 18, icon_theme_colors(c), c), mono_label(w - 66, 390, "AUTO-REFRESH · DAILY", c["muted"], 10, anchor="end"),
        "</svg>",
    ]
    return "\n".join(s)


def projects_mobile(profile, c):
    theme = icon_theme_colors(c)
    w = 480
    items = [(fp["name"], fp.get("badge", ""), fp["meta"]) for fp in profile["flagships"]] + \
            [(p["name"], p["category"], "") for p in profile["projects"]]
    ch, gap = 150, 14
    top = 64
    h = top + len(items) * (ch + gap) + 12
    all_keys = [k for v in PROJECT_VIS.values() for k in v["stack"]]
    s = [inject_defs(svg_open(w, h, "Selected builds: " + ", ".join(n for n, _, _ in items), c), logo_defs(all_keys), EXTRA_CSS)]
    s += [
        f'<rect x="22" y="26" width="11" height="11" rx="3" fill="{c["accent"]}"/>',
        sans_text(44, 38, profile["projects_title"], c["text"], 22, 800, extra='letter-spacing="-0.5"'),
    ]
    for i, (name, sub, meta) in enumerate(items):
        vis = PROJECT_VIS[name]
        x, y, cw = 16, top + i * (ch + gap), w - 32
        s += [
            f'<rect x="{x}" y="{y}" width="{cw}" height="{ch}" rx="14" fill="{c["surface"]}" stroke="{c["border"]}" stroke-width="1.2"/>',
            f'<rect x="{x}" y="{y+18}" width="3.5" height="44" rx="2" fill="{c["accent"]}"/>',
        ]
        s += icon_badge(vis["icon"], x + 44, y + 40, 24, c, f"{i * 0.4}s")
        s += [
            sans_text(x + 80, y + 38, name, c["text"], 22, 800, extra='letter-spacing="-0.3"'),
            mono_label(x + 81, y + 57, sub, c["accent"] if i < 2 else c["muted"], 10, tracking=0.6),
            sans_text(x + 20, y + 88, vis["desc"], c["text2"], 14, 400),
        ]
        # stack logos, no tiny labels needed? keep small labels for recognition
        ix = x + 20
        for k in vis["stack"]:
            s.append(logo_use(k, ix, y + 102, 28, theme, c))
            s.append(mono_label(ix + 14, y + 144, LOGOS[k][1], c["muted"], 9.5, anchor="middle", tracking=0.2))
            ix += 62
    s.append("</svg>")
    return "\n".join(s)


def toolkit_mobile(profile, c):
    theme = icon_theme_colors(c)
    w, h = 480, 560
    keys = [k for r in TOOLKIT_ROWS for k in r] + [k for _, ks in TOOLKIT_GROUPS for k in ks]
    s = [inject_defs(svg_open(w, h, "Tech stack logos", c), logo_defs(keys), EXTRA_CSS)]
    s += [
        f'<rect x="22" y="26" width="11" height="11" rx="3" fill="{c["accent"]}"/>',
        sans_text(44, 38, profile["toolkit_title"], c["text"], 22, 800, extra='letter-spacing="-0.5"'),
    ]
    tile_w, gap, tile_h = 100, 12, 104
    step = tile_w + gap
    s.append(f'<clipPath id="mStripClip"><rect x="8" y="56" width="{w-16}" height="236"/></clipPath>')
    s.append('<g clip-path="url(#mStripClip)">')
    for ri, row in enumerate(TOOLKIT_ROWS):
        y = 62 + ri * 116
        loop_w = len(row) * step
        cls = "marq-l" if ri == 0 else "marq-r"
        s.append(f'<g class="{cls}" style="--mw:-{loop_w}px">')
        for rep in range(3):
            for j, k in enumerate(row):
                x = 16 + rep * loop_w + j * step - (loop_w if ri == 1 else 0)
                delay = (j % 7) * 1.25 + ri * 0.6
                fd = (j * 0.37 + ri * 0.9) % 4.2
                s.append(f'<g class="floaty" style="animation-delay:-{fd:.2f}s">')
                s.append(f'<rect x="{x}" y="{y}" width="{tile_w}" height="{tile_h}" rx="14" fill="{c["surface"]}" stroke="{c["border"]}"/>')
                s.append(f'<rect class="glowseq" x="{x}" y="{y}" width="{tile_w}" height="{tile_h}" rx="14" fill="none" stroke="{c["accent"]}" stroke-width="2" style="animation-delay:{delay:.2f}s"/>')
                s.append(logo_use(k, x + (tile_w - 50) / 2, y + 14, 50, theme, c))
                s.append(mono_label(x + tile_w / 2, y + 88, LOGOS[k][1], c["text2"], 12, anchor="middle", tracking=0.2))
                s.append('</g>')
        s.append('</g>')
    s.append('</g>')
    s.append(f'<defs><linearGradient id="mFadeL" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="{c["bg"]}"/><stop offset="1" stop-color="{c["bg"]}" stop-opacity="0"/></linearGradient>'
             f'<linearGradient id="mFadeR" x1="1" y1="0" x2="0" y2="0"><stop offset="0" stop-color="{c["bg"]}"/><stop offset="1" stop-color="{c["bg"]}" stop-opacity="0"/></linearGradient></defs>')
    s.append(f'<rect x="1" y="56" width="36" height="238" fill="url(#mFadeL)"/>')
    s.append(f'<rect x="{w-37}" y="56" width="36" height="238" fill="url(#mFadeR)"/>')

    # 2x2 category clusters
    for i, (pic, ks) in enumerate(TOOLKIT_GROUPS):
        col, rowi = i % 2, i // 2
        cw, chh = 216, 108
        x = 16 + col * 232
        y = 312 + rowi * 120
        s += [
            f'<rect x="{x}" y="{y}" width="{cw}" height="{chh}" rx="13" fill="{c["surface"]}" stroke="{c["border"]}"/>',
            f'<circle cx="{x+26}" cy="{y+26}" r="15" fill="{c["accent_bg"]}" stroke="{c["accent_border"]}"/>',
            picto(pic, x + 16.5, y + 16.5, 19, c["accent"], sw=1.9),
            mono_label(x + 50, y + 30, f"0{i+1}", c["muted"], 11),
        ]
        ix = x + 14
        for k in ks:
            s.append(logo_use(k, ix, y + 58, 30, theme, c))
            ix += 38
    s.append("</svg>")
    return "\n".join(s)


def activity_mobile(snapshot, c):
    days = snapshot["days"]
    validate_days(days)
    total, active, longest = metrics(days)
    w = 480
    cell, pitch = 11, 15
    first = date.fromisoformat(days[0]["date"])
    origin = first - timedelta(days=(first.weekday() + 1) % 7)
    nweeks = max((date.fromisoformat(d["date"]) - origin).days for d in days) // 7 + 1
    half = (nweeks + 1) // 2
    block_h = 7 * pitch
    top1 = 118
    top2 = top1 + block_h + 34
    h = top2 + block_h + 44
    s = [inject_defs(svg_open(w, h, f'Public contribution activity for {snapshot["username"]}, updated {snapshot["updated"]}', c), logo_defs(["githubactions"]), EXTRA_CSS)]
    s += [
        picto("calendar", 20, 20, 20, c["accent"], sw=1.9),
        mono_label(48, 35, "GITHUB ACTIVITY", c["accent"], 11, extra='font-weight="600"'),
        mono_label(w - 20, 35, snapshot["updated"], c["muted"], 10.5, anchor="end"),
    ]
    kpis = [(20, f"{total:,}", "CONTRIBUTIONS", "bolt"), (190, f"{active:,}", "ACTIVE DAYS", "calendar"), (330, f"{longest:,}", "LONGEST STREAK", "flame")]
    for x, val, lbl, pic in kpis:
        vw = len(val) * 18
        s += [
            sans_text(x, 86, val, c["text"], 30, 800, extra='letter-spacing="-1"'),
            picto(pic, x + vw + 8, 66, 20, c["accent"], sw=1.9),
            mono_label(x, 104, lbl, c["muted"], 9.5),
        ]
    gx = (w - half * pitch) / 2 + 2
    positions = [[], []]
    for day in days:
        offset = (date.fromisoformat(day["date"]) - origin).days
        week, row = divmod(offset, 7)
        blk = 0 if week < half else 1
        wk = week - (half if blk else 0)
        x = gx + wk * pitch
        y = (top1 if blk == 0 else top2) + row * pitch
        positions[blk].append((wk, row, x + cell / 2, y + cell / 2))
        s.append(f'<rect x="{x:.1f}" y="{y}" width="{cell}" height="{cell}" rx="2.5" fill="{c["levels"][day["level"]]}"><title>{day["date"]}: {day["count"]} contributions</title></rect>')
    pts = []
    for blk in (0, 1):
        pp = sorted(positions[blk], key=lambda p: (p[0], p[1] if p[0] % 2 == 0 else -p[1]))
        pts += [(p[2], p[3]) for p in pp]
    path = "M" + " L".join(f"{x:.1f},{y:.1f}" for x, y in pts)
    length = sum(hypot(b[0] - a[0], b[1] - a[1]) for a, b in zip(pts, pts[1:]))
    tail = length * 0.02
    for stroke, sw, op in ((c["snake_glow"], 9, 0.35), (c["snake"], 4.5, 1)):
        s.append(f'<path class="snake" d="{path}" fill="none" stroke="{stroke}" stroke-width="{sw}" opacity="{op}" stroke-linecap="round" stroke-linejoin="round" '
                 f'stroke-dasharray="{tail:.2f} {length + tail:.2f}" style="--start:{tail:.2f};--end:{-length:.2f};animation:travel 30s linear infinite"/>')
    fy = h - 18
    s += [
        mono_label(20, fy, days[0]["date"] + " → " + days[-1]["date"], c["muted"], 10),
        mono_label(w - 178, fy, "LESS", c["dim"], 9),
        mono_label(w - 20, fy, "MORE", c["dim"], 9, anchor="end"),
    ]
    for i, color in enumerate(c["levels"]):
        s.append(f'<rect x="{w - 150 + i * 18}" y="{fy - 11}" width="13" height="13" rx="3" fill="{color}"/>')
    s.append("</svg>")
    return "\n".join(s)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--refresh", action="store_true", help="Fetch the public GitHub contribution calendar")
    args = parser.parse_args()
    profile = json.loads((ROOT / "profile" / "profile.json").read_text(encoding="utf-8"))
    snapshot_path = ROOT / "profile" / "contributions.json"
    snapshot = refresh(profile["username"]) if args.refresh else json.loads(snapshot_path.read_text(encoding="utf-8"))
    if snapshot["username"] != profile["username"]:
        raise ValueError("Contribution snapshot belongs to another account; run with --refresh")
    validate_days(snapshot["days"])

    output = {}
    for theme, colors in THEMES.items():
        total_c = sum(d["count"] for d in snapshot["days"])
        output[f"hero-{theme}.svg"] = hero_desktop(profile, colors, with_photo=True, total_contribs=total_c)
        output[f"hero-no-photo-{theme}.svg"] = hero_desktop(profile, colors, with_photo=False, total_contribs=total_c)
        output[f"hero-mobile-{theme}.svg"] = hero_mobile(profile, colors)
        output[f"projects-{theme}.svg"] = projects_bento(profile, colors)
        output[f"toolkit-{theme}.svg"] = toolkit_matrix(profile, colors)
        output[f"activity-{theme}.svg"] = activity_heatmap(snapshot, colors)
        output[f"projects-mobile-{theme}.svg"] = projects_mobile(profile, colors)
        output[f"toolkit-mobile-{theme}.svg"] = toolkit_mobile(profile, colors)
        output[f"activity-mobile-{theme}.svg"] = activity_mobile(snapshot, colors)

    assets = ROOT / "assets"
    assets.mkdir(exist_ok=True)
    for filename, svg in output.items():
        (assets / filename).write_text(svg + "\n", encoding="utf-8")
    if args.refresh:
        snapshot_path.write_text(json.dumps(snapshot, indent=2) + "\n", encoding="utf-8")
    print(f"Generated {len(output)} SVGs; activity snapshot: {snapshot['updated']}")


if __name__ == "__main__":
    main()
