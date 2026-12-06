#!/usr/bin/env python3
"""
Deterministic artwork generator for the still-soundscapes GitHub organization.

Faithfully reproduces Still's Light & Dark palettes, editorial typography,
and procedural vector artwork from Sources/Still/SceneArtwork.swift and site/index.html.
"""

from __future__ import annotations

import math
import os
import subprocess
import tempfile
from dataclasses import dataclass
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ASSETS_DIR = ROOT / "assets"
BRAND_DIR = ROOT / "brand"
PREVIEW_DIR = ROOT / ".previews"

SERIF = "Georgia, 'New York', 'Iowan Old Style', 'Times New Roman', serif"
SANS = "-apple-system, BlinkMacSystemFont, 'SF Pro Text', 'Segoe UI', Helvetica, Arial, sans-serif"


def rgb(r: float, g: float, b: float) -> str:
    return f"#{round(r * 255):02x}{round(g * 255):02x}{round(b * 255):02x}"


@dataclass(frozen=True)
class Surface:
    canvas: str
    card: str
    tint: str
    border: str
    ink: str
    muted: str
    divider: str


@dataclass(frozen=True)
class ScenePalette:
    key: str
    name: str
    subtitle: str
    controls: str
    accent: str
    accent_ink: str
    badge_bg: str
    hero_top: str
    hero_bottom: str
    layer1: str
    layer2: str
    layer3: str
    highlight: str
    hero_ink: str
    hero_subtle: str


SURFACES = {
    "light": Surface(
        canvas="#f5f2eb",
        card="#fcfbf7",
        tint="#f0ebe1",
        border="#dcd7cd",
        ink="#242926",
        muted="#5e635b",
        divider="#e4dfd5",
    ),
    "dark": Surface(
        canvas="#14171c",
        card="#1d2128",
        tint="#282d37",
        border="#2e3440",
        ink="#f5f2ed",
        muted="#a8acb3",
        divider="#2b303a",
    ),
}


def get_palettes(scheme: str) -> list[ScenePalette]:
    dark = scheme == "dark"
    btn_ink = rgb(0.08, 0.09, 0.11) if dark else "#ffffff"
    return [
        ScenePalette(
            key="veil",
            name="Veil",
            subtitle="Soft drifting noise",
            controls="Shade · Drift",
            accent=rgb(0.56, 0.64, 0.88) if dark else rgb(0.31, 0.38, 0.60),
            accent_ink=btn_ink,
            badge_bg=rgb(0.22, 0.26, 0.40) if dark else rgb(0.88, 0.90, 0.96),
            hero_top=rgb(0.13, 0.15, 0.25) if dark else rgb(0.83, 0.86, 0.93),
            hero_bottom=rgb(0.22, 0.25, 0.39) if dark else rgb(0.69, 0.74, 0.85),
            layer1=rgb(0.45, 0.52, 0.76) if dark else rgb(0.39, 0.46, 0.68),
            layer2=rgb(0.62, 0.68, 0.88) if dark else rgb(0.50, 0.57, 0.77),
            layer3=rgb(0.78, 0.83, 0.96) if dark else rgb(0.96, 0.97, 1.00),
            highlight="#ffffff",
            hero_ink=rgb(0.94, 0.95, 0.99) if dark else rgb(0.13, 0.16, 0.27),
            hero_subtle=rgb(0.76, 0.80, 0.92) if dark else rgb(0.24, 0.29, 0.44),
        ),
        ScenePalette(
            key="cabin",
            name="Cabin",
            subtitle="Rain on a quiet roof",
            controls="Weather · Room",
            accent=rgb(0.78, 0.58, 0.42) if dark else rgb(0.54, 0.36, 0.23),
            accent_ink=btn_ink,
            badge_bg=rgb(0.30, 0.23, 0.18) if dark else rgb(0.94, 0.89, 0.84),
            hero_top=rgb(0.14, 0.17, 0.20) if dark else rgb(0.82, 0.85, 0.87),
            hero_bottom=rgb(0.25, 0.20, 0.16) if dark else rgb(0.89, 0.81, 0.73),
            layer1=rgb(0.36, 0.27, 0.20) if dark else rgb(0.62, 0.47, 0.35),
            layer2=rgb(0.52, 0.39, 0.28) if dark else rgb(0.76, 0.60, 0.46),
            layer3=rgb(0.65, 0.74, 0.82) if dark else rgb(0.36, 0.45, 0.53),
            highlight=rgb(0.96, 0.80, 0.58) if dark else rgb(0.99, 0.93, 0.84),
            hero_ink=rgb(0.96, 0.93, 0.89) if dark else rgb(0.18, 0.15, 0.13),
            hero_subtle=rgb(0.80, 0.76, 0.72) if dark else rgb(0.32, 0.27, 0.23),
        ),
        ScenePalette(
            key="ember",
            name="Ember",
            subtitle="Warm hearth glow",
            controls="Flicker · Warmth",
            accent=rgb(0.88, 0.52, 0.34) if dark else rgb(0.66, 0.30, 0.18),
            accent_ink=btn_ink,
            badge_bg=rgb(0.35, 0.20, 0.15) if dark else rgb(0.96, 0.88, 0.83),
            hero_top=rgb(0.20, 0.12, 0.10) if dark else rgb(0.94, 0.85, 0.78),
            hero_bottom=rgb(0.37, 0.19, 0.13) if dark else rgb(0.85, 0.64, 0.51),
            layer1=rgb(0.68, 0.32, 0.19) if dark else rgb(0.78, 0.47, 0.34),
            layer2=rgb(0.84, 0.46, 0.27) if dark else rgb(0.71, 0.38, 0.26),
            layer3=rgb(0.95, 0.68, 0.42) if dark else rgb(0.95, 0.78, 0.61),
            highlight=rgb(1.0, 0.88, 0.68),
            hero_ink=rgb(0.98, 0.93, 0.88) if dark else rgb(0.24, 0.13, 0.10),
            hero_subtle=rgb(0.86, 0.75, 0.67) if dark else rgb(0.40, 0.22, 0.17),
        ),
        ScenePalette(
            key="canopy",
            name="Canopy",
            subtitle="Wind in the trees",
            controls="Breeze · Leaves",
            accent=rgb(0.48, 0.72, 0.55) if dark else rgb(0.23, 0.45, 0.31),
            accent_ink=btn_ink,
            badge_bg=rgb(0.17, 0.27, 0.20) if dark else rgb(0.87, 0.93, 0.88),
            hero_top=rgb(0.11, 0.18, 0.14) if dark else rgb(0.84, 0.90, 0.85),
            hero_bottom=rgb(0.18, 0.29, 0.22) if dark else rgb(0.67, 0.79, 0.70),
            layer1=rgb(0.24, 0.41, 0.30) if dark else rgb(0.34, 0.52, 0.40),
            layer2=rgb(0.36, 0.56, 0.42) if dark else rgb(0.47, 0.64, 0.52),
            layer3=rgb(0.62, 0.80, 0.66) if dark else rgb(0.94, 0.97, 0.93),
            highlight=rgb(0.92, 0.98, 0.92),
            hero_ink=rgb(0.93, 0.97, 0.93) if dark else rgb(0.12, 0.21, 0.15),
            hero_subtle=rgb(0.74, 0.84, 0.76) if dark else rgb(0.22, 0.35, 0.26),
        ),
        ScenePalette(
            key="undertow",
            name="Undertow",
            subtitle="Ocean swells &amp; mist",
            controls="Swell · Spray",
            accent=rgb(0.44, 0.72, 0.78) if dark else rgb(0.18, 0.45, 0.53),
            accent_ink=btn_ink,
            badge_bg=rgb(0.15, 0.26, 0.30) if dark else rgb(0.86, 0.92, 0.94),
            hero_top=rgb(0.10, 0.17, 0.22) if dark else rgb(0.82, 0.89, 0.92),
            hero_bottom=rgb(0.15, 0.28, 0.35) if dark else rgb(0.62, 0.77, 0.83),
            layer1=rgb(0.21, 0.39, 0.47) if dark else rgb(0.28, 0.51, 0.59),
            layer2=rgb(0.31, 0.54, 0.63) if dark else rgb(0.42, 0.64, 0.72),
            layer3=rgb(0.68, 0.85, 0.90) if dark else rgb(0.93, 0.97, 0.98),
            highlight=rgb(0.94, 0.99, 1.0),
            hero_ink=rgb(0.92, 0.97, 0.98) if dark else rgb(0.10, 0.21, 0.26),
            hero_subtle=rgb(0.72, 0.84, 0.88) if dark else rgb(0.20, 0.35, 0.42),
        ),
    ]


def rotated_ellipse_path(cx: float, cy: float, rx: float, ry: float, angle_rad: float, steps: int = 96) -> str:
    pts = []
    ca, sa = math.cos(angle_rad), math.sin(angle_rad)
    for i in range(steps + 1):
        a = (i / steps) * 2.0 * math.pi
        lx = rx * math.cos(a)
        ly = ry * math.sin(a)
        px = cx + lx * ca - ly * sa
        py = cy + lx * sa + ly * ca
        cmd = "M" if i == 0 else "L"
        pts.append(f"{cmd}{px:.2f},{py:.2f}")
    return " ".join(pts) + " Z"


def ellipse_point(cx: float, cy: float, rx: float, ry: float, angle_rad: float, node_angle: float) -> tuple[float, float]:
    ca, sa = math.cos(angle_rad), math.sin(angle_rad)
    nx = rx * math.cos(node_angle)
    ny = ry * math.sin(node_angle)
    return (cx + nx * ca - ny * sa, cy + nx * sa + ny * ca)


def render_scene_artwork(
    scene: ScenePalette,
    w: float,
    h: float,
    uid: str,
    primary: float = 0.5,
    secondary: float = 0.5,
    phase: float = 0.35,
) -> tuple[str, str]:
    """Returns (defs_svg, group_svg) faithfully matching SceneArtwork.swift."""
    defs: list[str] = []
    els: list[str] = []

    defs.append(
        f'<linearGradient id="{uid}_bg" x1="15%" y1="0%" x2="85%" y2="100%">'
        f'<stop offset="0%" stop-color="{scene.hero_top}"/>'
        f'<stop offset="100%" stop-color="{scene.hero_bottom}"/>'
        f"</linearGradient>"
    )
    els.append(f'<rect x="0" y="0" width="{w}" height="{h}" fill="url(#{uid}_bg)"/>')

    if scene.key == "veil":
        shade, drift, t = primary, secondary, phase
        cx, cy = w * 0.5, h * 0.52
        aura_r = max(w, h) * (0.48 + 0.12 * shade)
        defs.append(
            f'<radialGradient id="{uid}_aura" cx="50%" cy="50%" r="50%">'
            f'<stop offset="0%" stop-color="{scene.layer3}" stop-opacity="{0.18 + 0.24 * shade:.3f}"/>'
            f'<stop offset="55%" stop-color="{scene.layer2}" stop-opacity="0.10"/>'
            f'<stop offset="100%" stop-color="{scene.layer2}" stop-opacity="0"/>'
            f"</radialGradient>"
        )
        els.append(
            f'<ellipse cx="{cx:.1f}" cy="{cy:.1f}" rx="{aura_r:.1f}" ry="{aura_r * 0.78:.1f}" fill="url(#{uid}_aura)"/>'
        )
        rings = [
            (w * 0.44, h * 0.22, -0.14, 1.0, scene.layer1, 1.9, 0.46),
            (w * 0.36, h * 0.36, 0.28, -0.75, scene.layer2, 1.5, 0.52),
            (w * 0.24, h * 0.44, -0.45, 0.55, scene.layer3, 1.35, 0.30 + 0.38 * shade),
        ]
        for idx, (rx, ry, tilt, speed, color, lw, op) in enumerate(rings):
            ang = tilt + math.sin(t * speed + idx * 1.3) * 0.18 * (0.3 + drift)
            d = rotated_ellipse_path(cx, cy, rx, ry, ang)
            els.append(
                f'<path d="{d}" fill="none" stroke="{color}" stroke-opacity="{op:.3f}" stroke-width="{lw}"/>'
            )
            node_ang = t * speed * 1.35 + idx * 2.1
            px, py = ellipse_point(cx, cy, rx, ry, ang, node_ang)
            dot_r = 4.2 if idx == 2 else 3.2
            els.append(
                f'<circle cx="{px:.2f}" cy="{py:.2f}" r="{dot_r * 2.2:.2f}" fill="{scene.highlight}" fill-opacity="0.18"/>'
            )
            els.append(
                f'<circle cx="{px:.2f}" cy="{py:.2f}" r="{dot_r:.2f}" fill="{scene.highlight}" fill-opacity="{0.52 + 0.30 * shade:.3f}"/>'
            )

    elif scene.key == "cabin":
        weather, room = primary, secondary
        rain_count = int(14 + weather * 26)
        rain_op = 0.12 + weather * 0.34
        g1 = 0.7548776662466927
        g2 = 0.5698402909980532
        for i in range(rain_count):
            u = ((i + 1) * g1 + 0.17) % 1.0
            v = ((i + 1) * g2 + 0.31) % 1.0
            speed = 0.30 + (i % 5) * 0.06
            travel = (phase * speed + v) % 1.0
            sx = w * (u * 1.12 - 0.04)
            sy = -22 + travel * (h * 0.76)
            length = 16.0 + (i % 4) * 6.0
            ex = sx - length * 0.24
            ey = sy + length
            op = rain_op * (0.45 + 0.55 * math.sin(u * math.pi))
            els.append(
                f'<line x1="{sx:.1f}" y1="{sy:.1f}" x2="{ex:.1f}" y2="{ey:.1f}" '
                f'stroke="{scene.layer3}" stroke-opacity="{op:.3f}" stroke-width="1.2" stroke-linecap="round"/>'
            )

        apex_y = h * (0.24 - 0.04 * room)
        eave_y = h * (0.64 - 0.04 * room)
        wall_inset = w * (0.04 * (1 - room))
        shelter_d = (
            f"M -4,{h:.1f} L -4,{eave_y + 4:.1f} L {wall_inset:.1f},{eave_y:.1f} "
            f"L {w * 0.5:.1f},{apex_y:.1f} L {w - wall_inset:.1f},{eave_y:.1f} "
            f"L {w + 4:.1f},{eave_y + 4:.1f} L {w + 4:.1f},{h:.1f} Z"
        )
        defs.append(
            f'<linearGradient id="{uid}_shelter" x1="0%" y1="0%" x2="0%" y2="100%">'
            f'<stop offset="0%" stop-color="{scene.hero_bottom}"/>'
            f'<stop offset="100%" stop-color="{scene.layer1}" stop-opacity="0.92"/>'
            f"</linearGradient>"
        )
        defs.append(
            f'<radialGradient id="{uid}_lamp" cx="50%" cy="94%" r="58%">'
            f'<stop offset="0%" stop-color="{scene.highlight}" stop-opacity="{0.26 + 0.16 * room:.3f}"/>'
            f'<stop offset="100%" stop-color="{scene.highlight}" stop-opacity="0"/>'
            f"</radialGradient>"
        )
        els.append(f'<path d="{shelter_d}" fill="url(#{uid}_shelter)"/>')
        els.append(f'<path d="{shelter_d}" fill="url(#{uid}_lamp)"/>')
        els.append(
            f'<path d="M -6,{eave_y + 6:.1f} L {w * 0.5:.1f},{apex_y:.1f} L {w + 6:.1f},{eave_y + 6:.1f}" '
            f'fill="none" stroke="{scene.layer2}" stroke-opacity="0.82" stroke-width="2.1" '
            f'stroke-linecap="round" stroke-linejoin="round"/>'
        )

    elif scene.key == "ember":
        flicker, warmth, t = primary, secondary, phase
        plumes = [
            (0.26, 0.34 + 0.10 * warmth, 1.02, 0.65, scene.layer1, 0.36 + 0.16 * warmth),
            (0.74, 0.32 + 0.10 * warmth, 1.00, -0.55, scene.layer2, 0.32 + 0.16 * warmth),
            (0.50, 0.42 + 0.14 * warmth, 0.98, 0.80, scene.layer3, 0.28 + 0.20 * warmth),
        ]
        for idx, (xf, rf, yf, spd, col, alpha) in enumerate(plumes):
            sway_x = math.sin(t * spd + idx * 1.9) * (5 + 8 * flicker)
            lift_y = math.cos(t * 0.5 + idx * 1.3) * (3 + 5 * flicker)
            cx = w * xf + sway_x
            cy = h * yf + lift_y
            rx = w * rf
            ry = h * (0.58 + 0.12 * warmth)
            defs.append(
                f'<radialGradient id="{uid}_p{idx}" cx="50%" cy="50%" r="50%">'
                f'<stop offset="0%" stop-color="{scene.highlight}" stop-opacity="{alpha * 0.65:.3f}"/>'
                f'<stop offset="48%" stop-color="{col}" stop-opacity="{alpha:.3f}"/>'
                f'<stop offset="100%" stop-color="{col}" stop-opacity="0"/>'
                f"</radialGradient>"
            )
            els.append(
                f'<ellipse cx="{cx:.1f}" cy="{cy:.1f}" rx="{rx:.1f}" ry="{ry:.1f}" fill="url(#{uid}_p{idx})"/>'
            )

        bed_y = h * 0.80
        pts = [f"M 0,{h:.1f}", f"L 0,{bed_y:.1f}"]
        for step in range(49):
            u = step / 48.0
            x = w * u
            arch = -math.sin(u * math.pi) * h * (0.06 + 0.04 * warmth)
            ripple = math.sin(u * 6.5 + t * 0.7) * h * (0.012 + 0.012 * flicker)
            pts.append(f"L {x:.1f},{bed_y + arch + ripple:.1f}")
        pts.append(f"L {w:.1f},{h:.1f} Z")
        defs.append(
            f'<linearGradient id="{uid}_bed" x1="0%" y1="0%" x2="0%" y2="100%">'
            f'<stop offset="0%" stop-color="{scene.layer2}" stop-opacity="{0.44 + 0.18 * warmth:.3f}"/>'
            f'<stop offset="100%" stop-color="{scene.accent}" stop-opacity="0.65"/>'
            f"</linearGradient>"
        )
        els.append(f'<path d="{" ".join(pts)}" fill="url(#{uid}_bed)"/>')

        mote_count = int(8 + flicker * 14)
        g1 = 0.7548776662466927
        g2 = 0.5698402909980532
        for i in range(mote_count):
            u = ((i + 1) * g1 + 0.09) % 1.0
            v = ((i + 1) * g2 + 0.23) % 1.0
            rise = (phase * 0.14 + v) % 1.0
            x = w * (0.12 + 0.76 * u) + math.sin(t * 0.9 + i * 1.7) * 6
            y = h * (0.94 - rise * 0.68)
            excl = math.hypot((x - w * 0.5) / (w * 0.28), (y - h * 0.42) / (h * 0.22))
            fade = math.sin(rise * math.pi) * min(1.0, max(0.0, (excl - 0.72) * 1.4))
            r = 1.5 + (i % 3) * 0.8
            if fade > 0.06:
                els.append(
                    f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r * 2.2:.1f}" '
                    f'fill="{scene.highlight}" fill-opacity="{0.20 * fade * (0.5 + 0.5 * warmth):.3f}"/>'
                )
                els.append(
                    f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r:.1f}" '
                    f'fill="{scene.highlight}" fill-opacity="{0.68 * fade:.3f}"/>'
                )

    elif scene.key == "canopy":
        breeze, leaves, t = primary, secondary, phase
        cl_x, cl_y = w * 0.5, h * 0.34
        cl_r = max(w, h) * (0.38 + 0.10 * leaves)
        defs.append(
            f'<radialGradient id="{uid}_clr" cx="50%" cy="50%" r="50%">'
            f'<stop offset="0%" stop-color="{scene.highlight}" stop-opacity="{0.15 + 0.14 * leaves:.3f}"/>'
            f'<stop offset="100%" stop-color="{scene.highlight}" stop-opacity="0"/>'
            f"</radialGradient>"
        )
        els.append(
            f'<ellipse cx="{cl_x:.1f}" cy="{cl_y:.1f}" rx="{cl_r:.1f}" ry="{cl_r * 0.75:.1f}" fill="url(#{uid}_clr)"/>'
        )

        defs.append(
            f'<linearGradient id="{uid}_wind" x1="0%" y1="0%" x2="100%" y2="0%">'
            f'<stop offset="0%" stop-color="{scene.layer3}" stop-opacity="0"/>'
            f'<stop offset="25%" stop-color="{scene.layer3}" stop-opacity="{0.22 + 0.30 * leaves:.3f}"/>'
            f'<stop offset="75%" stop-color="{scene.layer3}" stop-opacity="{0.22 + 0.30 * leaves:.3f}"/>'
            f'<stop offset="100%" stop-color="{scene.layer3}" stop-opacity="0"/>'
            f"</linearGradient>"
        )
        for idx, (yf, curve, d_sign) in enumerate([(0.13, -7, 1.0), (0.20, -4, -1.0), (0.67, 6, 1.0)]):
            base_y = h * yf
            pts = []
            for step in range(49):
                u = step / 48.0
                x = w * (0.04 + 0.92 * u)
                arch = math.sin(u * math.pi) * curve
                wave = math.sin(u * 4.8 + d_sign * t + idx * 1.6) * (2.5 + 4.0 * breeze)
                cmd = "M" if step == 0 else "L"
                pts.append(f"{cmd}{x:.1f},{base_y + arch + wave:.1f}")
            els.append(
                f'<path d="{" ".join(pts)}" fill="none" stroke="url(#{uid}_wind)" stroke-width="1.3" stroke-linecap="round"/>'
            )

        back_crowns = [
            (0.06, 0.78, 0.18, 0.24),
            (0.24, 0.84, 0.17, 0.21),
            (0.45, 0.90, 0.19, 0.18),
            (0.66, 0.86, 0.18, 0.20),
            (0.84, 0.80, 0.19, 0.23),
            (0.98, 0.74, 0.17, 0.25),
        ]
        for idx, (xf, yf, rxf, ryf) in enumerate(back_crowns):
            sway = math.sin(t * 0.55 + idx * 1.1) * (2.0 + 4.0 * breeze)
            els.append(
                f'<ellipse cx="{w * xf + sway:.1f}" cy="{h * yf:.1f}" rx="{w * rxf:.1f}" ry="{h * ryf:.1f}" '
                f'fill="{scene.layer2}" fill-opacity="0.38"/>'
            )

        mid_crowns = [
            (-0.02, 0.88, 0.20, 0.24),
            (0.16, 0.92, 0.18, 0.20),
            (0.37, 0.96, 0.18, 0.17),
            (0.58, 0.95, 0.19, 0.18),
            (0.79, 0.91, 0.19, 0.21),
            (0.99, 0.86, 0.20, 0.25),
        ]
        for idx, (xf, yf, rxf, ryf) in enumerate(mid_crowns):
            sway = math.cos(t * 0.65 + idx * 1.4) * (1.8 + 3.5 * breeze)
            els.append(
                f'<ellipse cx="{w * xf + sway:.1f}" cy="{h * yf:.1f}" rx="{w * rxf:.1f}" ry="{h * ryf:.1f}" '
                f'fill="{scene.layer1}" fill-opacity="0.56"/>'
            )

        front_crowns = [
            (0.05, 1.00, 0.21, 0.20),
            (0.28, 1.03, 0.20, 0.17),
            (0.54, 1.04, 0.22, 0.16),
            (0.80, 1.02, 0.21, 0.19),
            (0.98, 0.98, 0.19, 0.21),
        ]
        for idx, (xf, yf, rxf, ryf) in enumerate(front_crowns):
            sway = math.sin(t * 0.75 + idx * 1.9) * (1.5 + 3.2 * breeze)
            els.append(
                f'<ellipse cx="{w * xf + sway:.1f}" cy="{h * yf:.1f}" rx="{w * rxf:.1f}" ry="{h * ryf:.1f}" '
                f'fill="{scene.accent}" fill-opacity="0.64"/>'
            )

    elif scene.key == "undertow":
        swell, spray, t = primary, secondary, phase
        bands = [
            (0.66, 3.6, 0.7, scene.layer2, 0.36),
            (0.76, 4.4, -0.55, scene.layer1, 0.50),
            (0.87, 5.1, 0.85, scene.accent, 0.62),
        ]
        for idx, (yf, freq, spd, col, op) in enumerate(bands):
            base_y = h * yf
            amp = h * (0.026 + 0.036 * swell)
            fill_pts = [f"M 0,{h:.1f}"]
            crest_pts = []
            for step in range(65):
                u = step / 64.0
                x = w * u
                y = (
                    base_y
                    + math.sin(u * freq + t * spd + idx * 1.5) * amp
                    + math.cos(u * (freq * 1.8) - t * 0.4) * amp * 0.30
                )
                fill_pts.append(f"L {x:.1f},{y:.1f}")
                crest_pts.append(f"{'M' if step == 0 else 'L'}{x:.1f},{y:.1f}")
            fill_pts.append(f"L {w:.1f},{h:.1f} Z")
            els.append(f'<path d="{" ".join(fill_pts)}" fill="{col}" fill-opacity="{op:.3f}"/>')
            els.append(
                f'<path d="{" ".join(crest_pts)}" fill="none" stroke="{scene.layer3}" '
                f'stroke-opacity="{0.22 + 0.48 * spray:.3f}" stroke-width="{1.4 + spray * 1.1:.2f}" stroke-linecap="round"/>'
            )

    return ("\n".join(defs), "\n".join(els))


def render_app_icon_mark(
    x: float,
    y: float,
    size: float,
    rx: float,
    scheme: str,
    uid: str,
    shadow: bool = True,
) -> tuple[str, str]:
    """Crisp vector Still app icon faithful to AppIcon-Light.png & AppIcon-Dark.png."""
    dark = scheme == "dark"
    bg_top = "#21273a" if dark else "#354373"
    bg_bot = "#131724" if dark else "#212a4a"
    ring_a = "#7c8dc7" if dark else "#95a5d4"
    ring_b = "#aebce6" if dark else "#bcc8e6"
    ring_c = "#dce4fb" if dark else "#f2f1e9"
    node_col = "#f5f8ff" if dark else "#fcfbf2"

    cx = x + size * 0.5
    cy = y + size * 0.5
    s = size / 1024.0

    defs = [
        f'<linearGradient id="{uid}_bg" x1="12%" y1="8%" x2="88%" y2="92%">'
        f'<stop offset="0%" stop-color="{bg_top}"/>'
        f'<stop offset="100%" stop-color="{bg_bot}"/>'
        f"</linearGradient>",
        f'<radialGradient id="{uid}_glow" cx="50%" cy="50%" r="48%">'
        f'<stop offset="0%" stop-color="{ring_b}" stop-opacity="0.22"/>'
        f'<stop offset="100%" stop-color="{ring_b}" stop-opacity="0"/>'
        f"</radialGradient>",
        f'<radialGradient id="{uid}_ng" cx="50%" cy="50%" r="50%">'
        f'<stop offset="0%" stop-color="{node_col}" stop-opacity="0.46"/>'
        f'<stop offset="42%" stop-color="{node_col}" stop-opacity="0.16"/>'
        f'<stop offset="100%" stop-color="{node_col}" stop-opacity="0"/>'
        f"</radialGradient>",
    ]
    if shadow:
        defs.append(
            f'<filter id="{uid}_sh" x="-20%" y="-15%" width="140%" height="145%">'
            f'<feDropShadow dx="0" dy="{8 * s:.2f}" stdDeviation="{14 * s:.2f}" '
            f'flood-color="#000000" flood-opacity="{"0.42" if dark else "0.18"}"/>'
            f"</filter>"
        )

    els = []
    sh_attr = f' filter="url(#{uid}_sh)"' if shadow else ""
    if rx > 0:
        els.append(f'<rect x="{x:.1f}" y="{y:.1f}" width="{size:.1f}" height="{size:.1f}" rx="{rx:.1f}" fill="url(#{uid}_bg)"{sh_attr}/>')
        els.append(f'<rect x="{x + 0.5:.1f}" y="{y + 0.5:.1f}" width="{size - 1:.1f}" height="{size - 1:.1f}" rx="{rx - 0.5:.1f}" fill="none" stroke="#ffffff" stroke-opacity="{"0.10" if dark else "0.14"}" stroke-width="1"/>')
    else:
        els.append(f'<rect x="{x:.1f}" y="{y:.1f}" width="{size:.1f}" height="{size:.1f}" fill="url(#{uid}_bg)"/>')

    els.append(f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{size * 0.42:.1f}" fill="url(#{uid}_glow)"/>')

    # Three iconic interlocking tilted orbital ellipses matching AppIcon-Light.png
    rings = [
        (378 * s, 174 * s, -0.34, ring_a, 17 * s, 0.74, -0.22),
        (334 * s, 250 * s, 0.44, ring_b, 17 * s, 0.82, 2.75),
        (244 * s, 336 * s, -0.58, ring_c, 19 * s, 0.94, -1.78),
    ]
    for rx_r, ry_r, tilt, col, lw, op, _ in rings:
        d = rotated_ellipse_path(cx, cy, rx_r, ry_r, tilt, steps=110)
        els.append(f'<path d="{d}" fill="none" stroke="{col}" stroke-opacity="{op}" stroke-width="{lw:.2f}"/>')

    # Soft luminous glow + crisp dot for the 3 orbiting nodes + center listener
    nodes = [
        ellipse_point(cx, cy, rings[0][0], rings[0][1], rings[0][2], rings[0][6]),
        ellipse_point(cx, cy, rings[1][0], rings[1][1], rings[1][2], rings[1][6]),
        ellipse_point(cx, cy, rings[2][0], rings[2][1], rings[2][2], rings[2][6]),
        (cx, cy),
    ]
    radii = [25 * s, 26 * s, 30 * s, 27 * s]
    for (nx, ny), nr in zip(nodes, radii):
        els.append(
            f'<circle cx="{nx:.2f}" cy="{ny:.2f}" r="{nr * 3.1:.2f}" fill="url(#{uid}_ng)"/>'
        )
        els.append(
            f'<circle cx="{nx:.2f}" cy="{ny:.2f}" r="{nr:.2f}" fill="{node_col}"/>'
        )

    return ("\n".join(defs), "\n".join(els))


def render_spatial_orbital_sculpture(
    cx: float,
    cy: float,
    scale: float,
    scheme: str,
    palettes: list[ScenePalette],
    uid: str,
) -> tuple[str, str]:
    """Large editorial 3D orbital emblem with 5 scene-colored spatial nodes orbiting the listener."""
    dark = scheme == "dark"
    veil = palettes[0]

    defs = [
        f'<radialGradient id="{uid}_aura" cx="50%" cy="50%" r="50%">'
        f'<stop offset="0%" stop-color="{veil.accent}" stop-opacity="{"0.24" if dark else "0.18"}"/>'
        f'<stop offset="55%" stop-color="{veil.layer2}" stop-opacity="{"0.09" if dark else "0.07"}"/>'
        f'<stop offset="100%" stop-color="{veil.layer2}" stop-opacity="0"/>'
        f"</radialGradient>",
        f'<filter id="{uid}_blur" x="-120%" y="-120%" width="340%" height="340%">'
        f'<feGaussianBlur stdDeviation="{5 * scale:.2f}"/>'
        f"</filter>",
    ]
    els = [
        f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{210 * scale:.1f}" fill="url(#{uid}_aura)"/>',
        # Subtle acoustic horizon reference circle
        f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{158 * scale:.1f}" fill="none" '
        f'stroke="{veil.accent}" stroke-opacity="{"0.12" if dark else "0.14"}" '
        f'stroke-width="{1.0 * scale:.2f}" stroke-dasharray="{3 * scale:.1f} {6 * scale:.1f}"/>',
    ]

    ring_specs = [
        (192 * scale, 82 * scale, -0.26, veil.layer1, 2.2 * scale, 0.45 if dark else 0.36),
        (162 * scale, 126 * scale, 0.40, veil.layer2, 2.0 * scale, 0.56 if dark else 0.44),
        (114 * scale, 162 * scale, -0.58, veil.layer3 if dark else veil.accent, 2.1 * scale, 0.65 if dark else 0.48),
    ]
    for rx, ry, tilt, col, lw, op in ring_specs:
        d = rotated_ellipse_path(cx, cy, rx, ry, tilt, steps=120)
        els.append(f'<path d="{d}" fill="none" stroke="{col}" stroke-opacity="{op:.3f}" stroke-width="{lw:.2f}"/>')

    # Five scene nodes placed in a balanced constellation across the three 3D orbital bands
    node_placements = [
        (2, -1.78, palettes[0]),  # Veil (top-left zenith)
        (0, -0.32, palettes[1]),  # Cabin (upper-right horizon)
        (1, 0.52, palettes[2]),   # Ember (lower-right)
        (1, 3.05, palettes[3]),   # Canopy (mid-left)
        (0, 2.02, palettes[4]),   # Undertow (lower-left-center)
    ]
    for ring_idx, angle, pal in node_placements:
        rx, ry, tilt, _, _, _ = ring_specs[ring_idx]
        nx, ny = ellipse_point(cx, cy, rx, ry, tilt, angle)
        r_core = 6.2 * scale
        els.append(
            f'<circle cx="{nx:.1f}" cy="{ny:.1f}" r="{r_core * 2.5:.1f}" fill="{pal.accent}" '
            f'fill-opacity="{"0.34" if dark else "0.26"}" filter="url(#{uid}_blur)"/>'
        )
        els.append(
            f'<circle cx="{nx:.1f}" cy="{ny:.1f}" r="{r_core + 2.0 * scale:.1f}" '
            f'fill="{SURFACES[scheme].canvas}" fill-opacity="0.92"/>'
        )
        els.append(
            f'<circle cx="{nx:.1f}" cy="{ny:.1f}" r="{r_core:.1f}" fill="{pal.accent}"/>'
        )
        els.append(
            f'<circle cx="{nx - r_core * 0.25:.1f}" cy="{ny - r_core * 0.25:.1f}" r="{r_core * 0.32:.1f}" '
            f'fill="#ffffff" fill-opacity="{"0.55" if dark else "0.45"}"/>'
        )

    # Central listener node
    center_col = "#f5f6fb" if dark else veil.accent
    els.append(
        f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{18 * scale:.1f}" fill="{center_col}" '
        f'fill-opacity="{"0.24" if dark else "0.18"}" filter="url(#{uid}_blur)"/>'
    )
    els.append(
        f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{9.5 * scale:.1f}" fill="none" '
        f'stroke="{center_col}" stroke-opacity="0.35" stroke-width="{1.2 * scale:.2f}"/>'
    )
    els.append(
        f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{5.5 * scale:.1f}" fill="{center_col}"/>'
    )

    return ("\n".join(defs), "\n".join(els))


def build_org_banner(scheme: str) -> str:
    w, h = 1280, 360
    surf = SURFACES[scheme]
    palettes = get_palettes(scheme)
    dark = scheme == "dark"

    sc_defs, sc_els = render_spatial_orbital_sculpture(972, 182, 0.96, scheme, palettes, f"orb_{scheme}")

    bg_grad_end = "#1a1f2b" if dark else "#eee9de"

    # Bottom-left 5-scene palette legend
    legend_els = []
    lx = 68
    for pal in palettes:
        legend_els.append(
            f'<circle cx="{lx + 4.5:.1f}" cy="304" r="4.5" fill="{pal.accent}"/>'
        )
        legend_els.append(
            f'<text x="{lx + 15:.1f}" y="308.5" font-family="{SANS}" font-size="13" '
            f'font-weight="500" fill="{surf.muted}">{pal.name}</text>'
        )
        lx += 34 + len(pal.name) * 7.8 + 14

    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" aria-label="Still Soundscapes — Some space for yourself.">
  <defs>
    <clipPath id="clip_{scheme}">
      <rect x="0.5" y="0.5" width="{w - 1}" height="{h - 1}" rx="22"/>
    </clipPath>
    <linearGradient id="bg_{scheme}" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="{surf.canvas}"/>
      <stop offset="100%" stop-color="{bg_grad_end}"/>
    </linearGradient>
    {sc_defs}
  </defs>

  <g clip-path="url(#clip_{scheme})">
    <rect x="0" y="0" width="{w}" height="{h}" fill="url(#bg_{scheme})"/>
    {sc_els}

    <!-- Left Editorial Typography -->
    <text x="68" y="84" font-family="{SANS}" font-size="12" font-weight="600" letter-spacing="2.8" fill="{palettes[0].accent}">STILL SOUNDSCAPES</text>
    <text x="66" y="162" font-family="{SERIF}" font-size="76" font-weight="400" letter-spacing="-2.0" fill="{surf.ink}">still</text>
    <text x="68" y="210" font-family="{SERIF}" font-size="23" font-weight="400" letter-spacing="-0.3" fill="{surf.ink}" fill-opacity="0.88">Some space for yourself.</text>
    <text x="68" y="246" font-family="{SANS}" font-size="15.5" font-weight="400" fill="{surf.muted}">Five gentle 3D soundscapes for iPhone, iPad, and Mac — generated live so you never hear a loop.</text>

    <!-- Hairline divider above scene legend -->
    <line x1="68" y1="278" x2="548" y2="278" stroke="{surf.divider}" stroke-width="1"/>
    {"".join(legend_els)}
  </g>

  <rect x="0.5" y="0.5" width="{w - 1}" height="{h - 1}" rx="22" fill="none" stroke="{surf.border}" stroke-width="1"/>
</svg>
'''


def build_soundscapes_strip(scheme: str) -> str:
    w, h = 1280, 260
    surf = SURFACES[scheme]
    palettes = get_palettes(scheme)
    card_w = 244
    gap = 15
    art_h = 192
    foot_h = h - art_h

    all_defs: list[str] = []
    all_cards: list[str] = []

    for idx, pal in enumerate(palettes):
        x = idx * (card_w + gap)
        uid = f"sc_{scheme}_{pal.key}"
        art_defs, art_els = render_scene_artwork(pal, card_w, art_h, uid)
        all_defs.append(art_defs)
        all_defs.append(
            f'<clipPath id="{uid}_card"><rect x="0.5" y="0.5" width="{card_w - 1}" height="{h - 1}" rx="18"/></clipPath>'
        )
        all_defs.append(
            f'<clipPath id="{uid}_art"><rect x="0" y="0" width="{card_w}" height="{art_h}"/></clipPath>'
        )

        # Match vertical title placement to SceneArtworkRenderer so foliage/waves stay clear
        title_y = 90 if pal.key in ("veil", "cabin") else 78
        sub_y = title_y + 22
        pill_widths = {
            "veil": 118,
            "cabin": 134,
            "ember": 140,
            "canopy": 136,
            "undertow": 122,
        }
        pill_w = pill_widths[pal.key]
        pill_x = (card_w - pill_w) / 2
        pill_y = art_h + (foot_h - 30) / 2

        card_svg = f'''  <g transform="translate({x}, 0)">
    <g clip-path="url(#{uid}_card)">
      <rect x="0" y="0" width="{card_w}" height="{h}" fill="{surf.card}"/>
      <g clip-path="url(#{uid}_art)">
        {art_els}
        <text x="{card_w / 2:.1f}" y="{title_y}" text-anchor="middle" font-family="{SERIF}" font-size="28" font-weight="400" letter-spacing="-0.5" fill="{pal.hero_ink}">{pal.name}</text>
        <text x="{card_w / 2:.1f}" y="{sub_y}" text-anchor="middle" font-family="{SANS}" font-size="12.5" font-weight="400" fill="{pal.hero_subtle}">{pal.subtitle}</text>
      </g>
      <line x1="0" y1="{art_h}" x2="{card_w}" y2="{art_h}" stroke="{surf.divider}" stroke-width="1"/>
      <rect x="{pill_x:.1f}" y="{pill_y:.1f}" width="{pill_w}" height="30" rx="15" fill="{surf.tint}"/>
      <circle cx="{pill_x + 15:.1f}" cy="{pill_y + 15:.1f}" r="4" fill="{pal.accent}"/>
      <text x="{pill_x + 26:.1f}" y="{pill_y + 19.2:.1f}" text-anchor="start" font-family="{SANS}" font-size="12" font-weight="500" fill="{surf.muted}">{pal.controls}</text>
    </g>
    <rect x="0.5" y="0.5" width="{card_w - 1}" height="{h - 1}" rx="18" fill="none" stroke="{surf.border}" stroke-width="1"/>
  </g>'''
        all_cards.append(card_svg)

    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" aria-label="Five Still soundscapes: Veil, Cabin, Ember, Canopy, and Undertow">
  <defs>
    {"".join(all_defs)}
  </defs>
{chr(10).join(all_cards)}
</svg>
'''


def build_repo_banner(scheme: str) -> str:
    """Compact adaptive hero banner for still-soundscapes/still/README.md."""
    w, h = 1280, 280
    surf = SURFACES[scheme]
    palettes = get_palettes(scheme)
    dark = scheme == "dark"

    icon_defs, icon_els = render_app_icon_mark(56, 76, 112, 26, scheme, f"rico_{scheme}", shadow=True)
    bg_grad_end = "#191e29" if dark else "#eee9de"

    # Subtle ambient orbital arcs on the right side
    veil = palettes[0]
    cx, cy = 1060, 140
    arcs = []
    for rx, ry, tilt, col, lw, op in [
        (216, 86, -0.20, veil.layer1, 1.8, 0.30 if dark else 0.25),
        (178, 122, 0.34, veil.layer2, 1.6, 0.36 if dark else 0.30),
        (118, 152, -0.50, veil.layer3 if dark else veil.accent, 1.6, 0.42 if dark else 0.30),
    ]:
        d = rotated_ellipse_path(cx, cy, rx, ry, tilt, steps=110)
        arcs.append(f'<path d="{d}" fill="none" stroke="{col}" stroke-opacity="{op:.3f}" stroke-width="{lw}"/>')

    # Five subtle scene-colored spatial dots well inside the frame
    dot_specs = [
        (118, 152, -0.50, -1.78, palettes[0]),  # Veil (upper-left)
        (216, 86, -0.20, -0.28, palettes[1]),   # Cabin (upper-right)
        (178, 122, 0.34, 0.58, palettes[2]),    # Ember (lower-right)
        (178, 122, 0.34, 2.95, palettes[3]),    # Canopy (mid-left)
        (216, 86, -0.20, 2.15, palettes[4]),    # Undertow (lower-left)
    ]
    dots = []
    for rx, ry, tilt, ang, pal in dot_specs:
        px, py = ellipse_point(cx, cy, rx, ry, tilt, ang)
        dots.append(f'<circle cx="{px:.1f}" cy="{py:.1f}" r="11" fill="{pal.accent}" fill-opacity="0.18"/>')
        dots.append(f'<circle cx="{px:.1f}" cy="{py:.1f}" r="4.8" fill="{pal.accent}"/>')

    # Delicate 5-segment bottom atmospheric bar
    seg_w = w / 5.0
    bar_els = []
    for idx, pal in enumerate(palettes):
        bar_els.append(
            f'<rect x="{idx * seg_w:.1f}" y="{h - 5}" width="{seg_w + 0.5:.1f}" height="5" fill="{pal.accent}" fill-opacity="{"0.75" if dark else "0.68"}"/>'
        )

    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" aria-label="Still — Some space for yourself.">
  <defs>
    <clipPath id="rclip_{scheme}">
      <rect x="0.5" y="0.5" width="{w - 1}" height="{h - 1}" rx="20"/>
    </clipPath>
    <linearGradient id="rbg_{scheme}" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="{surf.canvas}"/>
      <stop offset="100%" stop-color="{bg_grad_end}"/>
    </linearGradient>
    <radialGradient id="raura_{scheme}" cx="82%" cy="50%" r="36%">
      <stop offset="0%" stop-color="{veil.accent}" stop-opacity="{"0.20" if dark else "0.14"}"/>
      <stop offset="100%" stop-color="{veil.accent}" stop-opacity="0"/>
    </radialGradient>
    {icon_defs}
  </defs>

  <g clip-path="url(#rclip_{scheme})">
    <rect x="0" y="0" width="{w}" height="{h}" fill="url(#rbg_{scheme})"/>
    <rect x="0" y="0" width="{w}" height="{h}" fill="url(#raura_{scheme})"/>
    {"".join(arcs)}
    {"".join(dots)}
    {icon_els}

    <text x="198" y="122" font-family="{SERIF}" font-size="60" font-weight="400" letter-spacing="-1.6" fill="{surf.ink}">still</text>
    <text x="200" y="162" font-family="{SERIF}" font-size="22" font-weight="400" letter-spacing="-0.2" fill="{surf.ink}" fill-opacity="0.88">Some space for yourself.</text>
    <text x="200" y="196" font-family="{SANS}" font-size="15.5" font-weight="400" fill="{surf.muted}">Five gentle 3D soundscapes for iPhone, iPad, and Mac — generated live so you never hear a loop.</text>

    {"".join(bar_els)}
  </g>
  <rect x="0.5" y="0.5" width="{w - 1}" height="{h - 1}" rx="20" fill="none" stroke="{surf.border}" stroke-width="1"/>
</svg>
'''


def build_org_avatar(scheme: str) -> str:
    """1024x1024 square org avatar faithful to Still's indigo orbital icon."""
    size = 1024
    icon_defs, icon_els = render_app_icon_mark(0, 0, size, 0, scheme, f"av_{scheme}", shadow=False)
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {size} {size}" width="{size}" height="{size}">
  <defs>
    {icon_defs}
  </defs>
  {icon_els}
</svg>
'''


def build_social_preview(variant: str) -> str:
    """1280x640 GitHub OpenGraph social preview card for `still` (dark) or `site` (light)."""
    w, h = 1280, 640
    scheme = "dark" if variant == "still" else "light"
    surf = SURFACES[scheme]
    palettes = get_palettes(scheme)
    dark = scheme == "dark"

    bg_end = "#1b202d" if dark else "#ebe5d8"
    icon_defs, icon_els = render_app_icon_mark(72, 68, 84, 20, scheme, f"spico_{variant}", shadow=True)
    orb_defs, orb_els = render_spatial_orbital_sculpture(1048, 198, 0.92, scheme, palettes, f"sporb_{variant}")

    # Five miniature procedural soundscape cards along the bottom (safe 72px horizontal margins)
    # 1280 - 144 = 1136; 5 * 216 + 4 * 14 = 1080 + 56 = 1136 exact!
    card_w = 216
    card_h = 166
    gap = 14
    start_x = 72
    start_y = 406

    tile_defs = []
    tile_els = []
    for idx, pal in enumerate(palettes):
        tx = start_x + idx * (card_w + gap)
        uid = f"sp_{variant}_{pal.key}"
        ad, ae = render_scene_artwork(pal, card_w, card_h, uid)
        tile_defs.append(ad)
        tile_defs.append(
            f'<clipPath id="{uid}_c"><rect x="0.5" y="0.5" width="{card_w - 1}" height="{card_h - 1}" rx="16"/></clipPath>'
        )
        title_y = 78 if pal.key in ("veil", "cabin") else 68
        tile_els.append(f'''  <g transform="translate({tx}, {start_y})">
    <g clip-path="url(#{uid}_c)">
      {ae}
      <text x="{card_w / 2:.1f}" y="{title_y}" text-anchor="middle" font-family="{SERIF}" font-size="25" font-weight="400" letter-spacing="-0.4" fill="{pal.hero_ink}">{pal.name}</text>
      <text x="{card_w / 2:.1f}" y="{title_y + 20}" text-anchor="middle" font-family="{SANS}" font-size="11.5" font-weight="400" fill="{pal.hero_subtle}">{pal.subtitle}</text>
    </g>
    <rect x="0.5" y="0.5" width="{card_w - 1}" height="{card_h - 1}" rx="16" fill="none" stroke="{surf.border}" stroke-opacity="0.85" stroke-width="1"/>
  </g>''')

    if variant == "still":
        eyebrow = "GITHUB.COM/STILL-SOUNDSCAPES/STILL"
        headline = "Some space for yourself."
        sub1 = "Five procedural 3D soundscapes for iPhone, iPad, and Mac."
        sub2 = "SwiftUI + C++17 DSP  ·  Apple Spatial Audio  ·  Offline &amp; Private"
    else:
        eyebrow = "STILL-SOUNDSCAPES.GITHUB.IO"
        headline = "Some space for yourself."
        sub1 = "Five gentle 3D soundscapes that move softly around your ears"
        sub2 = "and keep changing on their own — so you never hear a loop."

    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}">
  <defs>
    <linearGradient id="spbg_{variant}" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="{surf.canvas}"/>
      <stop offset="100%" stop-color="{bg_end}"/>
    </linearGradient>
    {icon_defs}
    {orb_defs}
    {"".join(tile_defs)}
  </defs>

  <rect x="0" y="0" width="{w}" height="{h}" fill="url(#spbg_{variant})"/>
  {orb_els}
  {icon_els}

  <!-- Brand Lockup -->
  <text x="178" y="102" font-family="{SANS}" font-size="12.5" font-weight="600" letter-spacing="2.4" fill="{palettes[0].accent}">{eyebrow}</text>
  <text x="176" y="148" font-family="{SERIF}" font-size="52" font-weight="400" letter-spacing="-1.4" fill="{surf.ink}">still</text>

  <!-- Main Copy -->
  <text x="72" y="236" font-family="{SERIF}" font-size="44" font-weight="400" letter-spacing="-0.9" fill="{surf.ink}">{headline}</text>
  <text x="72" y="284" font-family="{SANS}" font-size="19" font-weight="400" fill="{surf.muted}">{sub1}</text>
  <text x="72" y="314" font-family="{SANS}" font-size="16.5" font-weight="400" fill="{surf.muted}" fill-opacity="0.82">{sub2}</text>

  <!-- Subtle section divider -->
  <line x1="72" y1="370" x2="{w - 72}" y2="370" stroke="{surf.divider}" stroke-width="1"/>

  <!-- Five Soundscape Tiles -->
  {"".join(tile_els)}
</svg>
'''


def render_svg_to_png(svg_path: Path, png_path: Path, width: int, height: int, scale: int = 1) -> None:
    """Renders an SVG file to crisp PNG using headless Google Chrome (accurate macOS typography + SVG filters)."""
    chrome = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
    svg_content = svg_path.read_text(encoding="utf-8")
    html = f"""<!DOCTYPE html>
<html>
<head>
<meta charset="utf-8">
<style>
  html, body {{
    margin: 0;
    padding: 0;
    width: {width}px;
    height: {height}px;
    overflow: hidden;
    background: transparent;
  }}
  svg {{
    display: block;
    width: {width}px;
    height: {height}px;
  }}
</style>
</head>
<body>{svg_content}</body>
</html>"""
    with tempfile.NamedTemporaryFile("w", suffix=".html", delete=False, encoding="utf-8") as tf:
        tf.write(html)
        html_path = Path(tf.name)
    try:
        cmd = [
            chrome,
            "--headless=new",
            "--disable-gpu",
            "--no-sandbox",
            "--hide-scrollbars",
            "--default-background-color=00000000",
            f"--force-device-scale-factor={scale}",
            f"--window-size={width},{height}",
            f"--screenshot={png_path}",
            f"file://{html_path}",
        ]
        subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    finally:
        html_path.unlink(missing_ok=True)


def main() -> None:
    ASSETS_DIR.mkdir(parents=True, exist_ok=True)
    BRAND_DIR.mkdir(parents=True, exist_ok=True)
    PREVIEW_DIR.mkdir(parents=True, exist_ok=True)

    svg_outputs: list[tuple[Path, str, int, int]] = [
        (ASSETS_DIR / "org-banner-light.svg", build_org_banner("light"), 1280, 360),
        (ASSETS_DIR / "org-banner-dark.svg", build_org_banner("dark"), 1280, 360),
        (ASSETS_DIR / "soundscapes-strip-light.svg", build_soundscapes_strip("light"), 1280, 260),
        (ASSETS_DIR / "soundscapes-strip-dark.svg", build_soundscapes_strip("dark"), 1280, 260),
        (ASSETS_DIR / "repo-banner-light.svg", build_repo_banner("light"), 1280, 280),
        (ASSETS_DIR / "repo-banner-dark.svg", build_repo_banner("dark"), 1280, 280),
    ]

    for path, content, w, h in svg_outputs:
        path.write_text(content, encoding="utf-8")
        preview_png = PREVIEW_DIR / f"{path.stem}.png"
        render_svg_to_png(path, preview_png, w, h, scale=1)
        print(f"Generated {path.relative_to(ROOT)} + preview")

    brand_outputs: list[tuple[Path, Path, str, int, int]] = [
        (PREVIEW_DIR / "org-avatar.svg", BRAND_DIR / "org-avatar.png", build_org_avatar("light"), 1024, 1024),
        (PREVIEW_DIR / "org-avatar-dark.svg", BRAND_DIR / "org-avatar-dark.png", build_org_avatar("dark"), 1024, 1024),
        (PREVIEW_DIR / "social-preview-still.svg", BRAND_DIR / "social-preview-still.png", build_social_preview("still"), 1280, 640),
        (PREVIEW_DIR / "social-preview-site.svg", BRAND_DIR / "social-preview-site.png", build_social_preview("site"), 1280, 640),
    ]

    for svg_tmp, png_out, content, w, h in brand_outputs:
        svg_tmp.write_text(content, encoding="utf-8")
        render_svg_to_png(svg_tmp, png_out, w, h, scale=1)
        print(f"Generated {png_out.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
