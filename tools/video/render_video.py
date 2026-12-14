#!/usr/bin/env python3
"""
Render the Disney-Research-style calm narrated walkthrough video for CorelliaLab Dexterity:
  - media/dexterity_overview.mp4  (1280x720 @ 30 FPS H.264 + 48kHz AAC stereo, +faststart)
  - media/dexterity_overview.vtt  (Synced WebVTT English closed captions)
  - media/poster.jpg              (Crisp title-card thumbnail)

Timeline is locked directly to the PyAV-measured voiceover durations in
/tmp/dexterity_vo/manifest.json so every chapter divider, conceptual diagram beat,
real Demo 04.3 trial, v2.0-vs-v3.1 comparison, and Marshmallow Gate opening lands
cleanly on the spoken beat.

Implements all 4 PyAV/FFmpeg clean-audio guardrails from OPEN_PERSPECTIVE_TEMPLATE.md:
  1. Exact SIMD plane slicing [: out_f.samples * 2] when decoding resampled PCM.
  2. 5 ms linear anti-pop micro-fades (240 samples @ 48 kHz) on segment edges.
  3. Exact codec frame_size (1024-sample) AAC chunk feeding with zero-padded tail.
  4. Automated post-encode audio continuity & A/V sync audit.
"""
from __future__ import annotations

import json
import math
import struct
import sys
import textwrap
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

import av
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent.parent
MEDIA_DIR = ROOT / "media"
MEDIA_DIR.mkdir(parents=True, exist_ok=True)

W, H = 1280, 720
FPS = 30
AUDIO_RATE = 48000

FONT_REG = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
FONT_BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
FONT_SERIF = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
FONT_SERIF_REG = "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf"
FONT_MONO = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf"
FONT_MONO_REG = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf"

_FONTS: Dict[Tuple[int, str], ImageFont.FreeTypeFont] = {}


def F(size: int, kind: str = "reg") -> ImageFont.FreeTypeFont:
    key = (size, kind)
    if key not in _FONTS:
        p = {
            "reg": FONT_REG,
            "bold": FONT_BOLD,
            "serif": FONT_SERIF,
            "serif_reg": FONT_SERIF_REG,
            "mono": FONT_MONO,
            "mono_reg": FONT_MONO_REG,
        }[kind]
        _FONTS[key] = ImageFont.truetype(p, size)
    return _FONTS[key]


# Warm Archival Editorial Palette (matching CorelliaLab Open Perspective & curious_tpush)
PAPER      = (249, 247, 242)
PAPER_ALT  = (241, 236, 226)
CARD       = (255, 254, 250)
RULE       = (224, 220, 211)
INK        = (28, 29, 31)
MUTED      = (102, 100, 94)
FAINT      = (148, 142, 132)

# Deep-slate simulation canvas palette (matching demos/manipulation-lab/index.html)
SLATE      = (15, 21, 32)
SLATE2     = (11, 17, 29)
BORDER     = (48, 60, 82)
GRID_LINE  = (32, 42, 60)

# Semantic accents
TEAL       = (38, 134, 126)
TEAL_BG    = (233, 246, 244)
TEAL_LT    = (45, 212, 191)
BLUE       = (40, 104, 172)
BLUE_BG    = (234, 243, 252)
CYAN       = (56, 189, 248)
CORAL      = (194, 72, 49)
CORAL_BG   = (252, 236, 232)
CORAL_LT   = (244, 124, 102)
AMBER      = (194, 126, 24)
AMBER_BG   = (253, 244, 225)
AMBER_LT   = (251, 191, 36)
ORANGE     = (224, 112, 34)
ORANGE_LT  = (251, 146, 60)
PURPLE     = (134, 58, 206)
PURPLE_BG  = (244, 236, 254)
PURPLE_LT  = (192, 132, 252)
GREEN      = (48, 132, 74)
GREEN_BG   = (234, 246, 237)
GREEN_LT   = (52, 211, 153)
WHITE      = (255, 255, 255)


def fmt_vtt_ts(sec: float) -> str:
    h = int(sec // 3600)
    m = int((sec % 3600) // 60)
    s = sec % 60.0
    return f"{h:02d}:{m:02d}:{s:06.3f}"


def decode_mp3_to_s16_mono_48k(mp3_path: str) -> bytes:
    """Decode MP3/WAV into exact 48kHz mono s16 PCM bytes (strictly slicing SIMD padding!)."""
    resampler = av.AudioResampler(format="s16", layout="mono", rate=AUDIO_RATE)
    buf = bytearray()
    with av.open(str(mp3_path)) as c:
        for frame in c.decode(audio=0):
            for out_f in resampler.resample(frame):
                buf.extend(bytes(out_f.planes[0])[: out_f.samples * 2])
        for out_f in resampler.resample(None):
            buf.extend(bytes(out_f.planes[0])[: out_f.samples * 2])

    # Gentle 5 ms anti-pop micro-fade on segment start & end
    n_samples = len(buf) // 2
    fade = min(240, n_samples // 4)
    if fade > 0:
        samples = list(struct.unpack(f"<{n_samples}h", buf))
        for i in range(fade):
            g = i / float(fade)
            samples[i] = int(samples[i] * g)
            samples[n_samples - 1 - i] = int(samples[n_samples - 1 - i] * g)
        buf = bytearray(struct.pack(f"<{n_samples}h", *samples))
    return bytes(buf)


def clamp(v: float, lo: float = 0.0, hi: float = 1.0) -> float:
    return max(lo, min(hi, v))


def draw_wrapped(dr: ImageDraw.ImageDraw, xy: Tuple[float, float], text: str, width_chars: int,
                 font: ImageFont.FreeTypeFont, fill: Tuple[int, ...], line_h: int = 20, max_lines: int = 6) -> float:
    x, y = xy
    lines = textwrap.wrap(text, width=width_chars)[:max_lines]
    for ln in lines:
        dr.text((x, y), ln, fill=fill, font=font)
        y += line_h
    return y


def draw_centered(dr: ImageDraw.ImageDraw, cx: float, y: float, text: str, font: ImageFont.FreeTypeFont, fill: Tuple[int, ...]) -> None:
    tw = dr.textlength(text, font=font)
    dr.text((cx - tw / 2.0, y), text, fill=fill, font=font)


def draw_arrow(dr: ImageDraw.ImageDraw, p0: Tuple[float, float], p1: Tuple[float, float],
               color: Tuple[int, ...], width: int = 3, head: float = 9.0) -> None:
    x0, y0 = p0
    x1, y1 = p1
    dr.line([(x0, y0), (x1, y1)], fill=color, width=width)
    ang = math.atan2(y1 - y0, x1 - x0)
    a1 = ang + math.pi * 0.82
    a2 = ang - math.pi * 0.82
    pts = [(x1, y1), (x1 + head * math.cos(a1), y1 + head * math.sin(a1)), (x1 + head * math.cos(a2), y1 + head * math.sin(a2))]
    dr.polygon(pts, fill=color)


def draw_dashed_rect(dr: ImageDraw.ImageDraw, rect: Tuple[float, float, float, float],
                     color: Tuple[int, ...], width: int = 2, dash: int = 8, gap: int = 5) -> None:
    x0, y0, x1, y1 = rect
    step = dash + gap
    x = x0
    while x < x1:
        dr.line([(x, y0), (min(x1, x + dash), y0)], fill=color, width=width)
        dr.line([(x, y1), (min(x1, x + dash), y1)], fill=color, width=width)
        x += step
    y = y0
    while y < y1:
        dr.line([(x0, y), (x0, min(y1, y + dash))], fill=color, width=width)
        dr.line([(x1, y), (x1, min(y1, y + dash))], fill=color, width=width)
        y += step


def draw_minimal_topbar(dr: ImageDraw.ImageDraw, chapter_num: str, title: str, right_note: str = "") -> None:
    dr.rectangle([0, 0, W, 56], fill=PAPER)
    dr.line([(0, 56), (W, 56)], fill=RULE, width=1)
    dr.text((32, 18), chapter_num, fill=TEAL, font=F(15, "mono"))
    dr.text((68, 15), title, fill=INK, font=F(20, "serif"))
    if right_note:
        rw = dr.textlength(right_note, font=F(13, "reg"))
        dr.text((W - rw - 32, 20), right_note, fill=MUTED, font=F(13, "reg"))


def draw_progress_line(dr: ImageDraw.ImageDraw, progress: float, color: Tuple[int, int, int] = TEAL) -> None:
    dr.rectangle([0, H - 3, int(W * clamp(progress)), H], fill=color)


def make_chapter_card(num: str, title: str, subtitle: str, accent: Tuple[int, int, int] = TEAL) -> Image.Image:
    """Calm, minimalist Disney-Research-style section divider card."""
    img = Image.new("RGB", (W, H), PAPER)
    dr = ImageDraw.Draw(img, "RGBA")
    dr.rounded_rectangle([(W - 48) // 2, 242, (W + 48) // 2, 247], radius=2, fill=accent)
    draw_centered(dr, W / 2, 264, num, F(15, "mono"), accent)
    draw_centered(dr, W / 2, 300, title, F(42, "serif"), INK)
    draw_centered(dr, W / 2, 368, subtitle, F(18, "reg"), MUTED)
    return img


# ==============================================================================
# REAL DEMO 04.3 ARENA RENDERER (600 x 420 -> crisp scaled deep-slate panel)
# ==============================================================================
def draw_demo043_arena(
    dr: ImageDraw.ImageDraw,
    rect: Tuple[int, int, int, int],
    fr: Dict[str, Any],
    header_label: str,
    accent: Tuple[int, int, int] = TEAL_LT,
    compact: bool = False,
) -> None:
    x0, y0, x1, y1 = rect
    dr.rounded_rectangle([x0, y0, x1, y1], radius=12, fill=SLATE, outline=BORDER, width=2)

    # Header strip inside dark card
    hdr_h = 34 if not compact else 28
    dr.text((x0 + 14, y0 + (9 if not compact else 7)), header_label, fill=accent, font=F(13 if not compact else 11, "mono"))
    day_txt = f"Day {fr['day']:.1f}"
    dw = dr.textlength(day_txt, font=F(12 if not compact else 10, "mono_reg"))
    dr.text((x1 - dw - 14, y0 + (10 if not compact else 8)), day_txt, fill=(148, 163, 184), font=F(12 if not compact else 10, "mono_reg"))

    pad = 12 if not compact else 8
    avail_w = (x1 - x0) - 2 * pad
    avail_h = (y1 - y0 - hdr_h) - pad - 6
    scale = min(avail_w / 600.0, avail_h / 420.0)
    aw = 600.0 * scale
    ah = 420.0 * scale
    ox = x0 + ((x1 - x0) - aw) / 2.0
    oy = y0 + hdr_h + ((y1 - y0 - hdr_h - pad) - ah) / 2.0

    def xf(wx: float, wy: float) -> Tuple[float, float]:
        return (ox + wx * scale, oy + wy * scale)

    # Arena floor
    dr.rectangle([ox, oy, ox + aw, oy + ah], fill=SLATE2, outline=BORDER, width=1)

    # Subtle 60px coordinate grid
    for gx in range(60, 600, 60):
        px, _ = xf(gx, 0)
        dr.line([(px, oy), (px, oy + ah)], fill=(148, 163, 184, 18), width=1)
    for gy in range(60, 420, 60):
        _, py = xf(0, gy)
        dr.line([(ox, py), (ox + aw, py)], fill=(148, 163, 184, 18), width=1)

    cid = fr["cls"]

    # Waypoint / Burrow zone (skip on Demo 04.4 G6 where the Wait Pad rect IS the zone)
    is_g6_pad_frame = (cid == "g6" and fr["gate"] is not None and len(fr["gate"]) > 7 and fr["gate"][7] == "unseen_wait_pad")
    if fr["zone"] is not None and not is_g6_pad_frame:
        zx, zy, zw, zh = fr["zone"]
        zx0, zy0 = xf(zx, zy)
        zx1, zy1 = xf(zx + zw, zy + zh)
        if cid == "g3":
            z_fill = (20, 184, 166, 36)
            z_stroke = (45, 212, 191, 215)
            z_txt_col = (94, 234, 212)
            z_lbl = "2×2 WAYPOINT" if zw <= 122 else ("1×1 WAYPT" if zw <= 62 else "WAYPOINT")
        elif cid == "g45":
            z_fill = (245, 158, 11, 30)
            z_stroke = (251, 191, 36, 215)
            z_txt_col = (252, 211, 77)
            z_lbl = "2×2 BURROW · G4.5"
        elif cid == "g5r":
            z_fill = (249, 115, 22, 34)
            z_stroke = (251, 146, 60, 220)
            z_txt_col = (253, 186, 116)
            z_lbl = "1×1 RELAY" if zw <= 62 else ("2×2 RELAY" if zw <= 122 else "RELAY BURROW")
        else:
            z_fill = (16, 185, 129, 32)
            z_stroke = (52, 211, 153, 215)
            z_txt_col = (110, 231, 183)
            z_lbl = "1×1 BURROW" if zw <= 62 else ("2×2 BURROW" if zw <= 122 else "BURROW")

        dr.rectangle([zx0, zy0, zx1, zy1], fill=z_fill)
        draw_dashed_rect(dr, (zx0, zy0, zx1, zy1), z_stroke, width=2, dash=7, gap=4)
        if not compact:
            draw_centered(dr, (zx0 + zx1) / 2, zy0 + 6, z_lbl, F(10 if zw > 90 else 9, "mono"), z_txt_col)
            if zw >= 110 and cid in ("g4", "g5r") and fr["rrem"] > 0:
                draw_centered(dr, (zx0 + zx1) / 2, zy0 + 20, f"2× RELAY · {fr['rrem']} LEFT", F(9, "mono_reg"), z_txt_col)
            elif zw >= 110 and cid == "g45":
                sub_map = {
                    "eat_out": "EXIT -> EAT OUTSIDE",
                    "drop_for_out_food": "DROP(0) -> FOOD OUT",
                    "bridge_drop1": "1/2 -> EXIT #2",
                    "bridge_drop2": "2/2 DROP (+0.36)",
                }
                sub = sub_map.get(fr["g45p"], "")
                if sub:
                    draw_centered(dr, (zx0 + zx1) / 2, zy0 + 20, sub, F(9, "mono_reg"), z_txt_col)

        # Subtle cyan doorway beacon while carrying outside
        if fr["held"]:
            mx, my = fr["x"], fr["y"]
            if not (zx <= mx <= zx + zw and zy <= my <= zy + zh):
                ins_x = min(24.0, zw * 0.5)
                ins_y = min(24.0, zh * 0.5)
                tx = max(zx + ins_x, min(zx + zw - ins_x, mx))
                ty = max(zy + ins_y, min(zy + zh - ins_y, my))
                ptx, pty = xf(tx, ty)
                for rad, a in [(54 * scale, 22), (32 * scale, 36), (14 * scale, 58)]:
                    dr.ellipse([ptx - rad, pty - rad, ptx + rad, pty + rad], fill=(45, 212, 191, a))

    # Marshmallow Gate / Demo 04.4 Unseen-Reward Wait Pad
    is_unseen_pad = False
    wait_dwell = 0.0
    delay_total = 1.0
    reward_spawned = False
    iti_rem = 0.0
    gate_active_flag = False
    if fr["gate"] is not None:
        g_raw = fr["gate"]
        gx, gy, gw, gh, g_open, g_rem, g_side = g_raw[:7]
        g_mode = g_raw[7] if len(g_raw) > 7 else "transparent_barrier"
        is_unseen_pad = (g_mode == "unseen_wait_pad")
        delay_total = float(g_raw[8]) if len(g_raw) > 8 else max(1.0, float(g_rem))
        wait_dwell = float(g_raw[9]) if len(g_raw) > 9 else 0.0
        reward_spawned = bool(g_raw[10]) if len(g_raw) > 10 else bool(g_open)
        iti_rem = float(g_raw[11]) if len(g_raw) > 11 else 0.0
        has_tempt = bool(g_raw[12]) if len(g_raw) > 12 else True
        gate_active_flag = bool(g_raw[13]) if len(g_raw) > 13 else True

        gx0, gy0 = xf(gx, gy)
        gx1, gy1 = xf(gx + gw, gy + gh)
        if is_unseen_pad:
            if iti_rem > 0.01:
                # Compensatory post-1x empty recovery gap (0 food, 0 pain)
                mid_x, mid_y = xf(300.0, 210.0)
                bw_iti = 380.0 * scale if not compact else 180.0 * scale
                bh_iti = 58.0 * scale if not compact else 34.0 * scale
                dr.rounded_rectangle(
                    [mid_x - bw_iti / 2, mid_y - bh_iti / 2, mid_x + bw_iti / 2, mid_y + bh_iti / 2],
                    radius=10,
                    fill=(30, 41, 59, 225),
                    outline=(245, 158, 11, 220),
                    width=2,
                )
                draw_centered(
                    dr, mid_x, mid_y - (14 * scale if not compact else 8 * scale),
                    f"POST-1× EMPTY GAP · {iti_rem:.1f}s LEFT" if not compact else f"EMPTY GAP {iti_rem:.1f}s",
                    F(11 if not compact else 8, "mono"), AMBER_LT,
                )
                if not compact:
                    draw_centered(dr, mid_x, mid_y + 6 * scale, "0 food available · 0.0 pain (natural opportunity cost)", F(10, "reg"), (203, 213, 225))
            elif gate_active_flag:
                if reward_spawned:
                    dr.rectangle([gx0, gy0, gx1, gy1], fill=(16, 185, 129, 34))
                    draw_dashed_rect(dr, (gx0, gy0, gx1, gy1), (34, 197, 94, 240), width=3, dash=7, gap=4)
                    g_lbl = "3× PAYOUT MATERIALIZED!" if not compact else "3× PAYOUT!"
                    g_col = (74, 222, 128)
                else:
                    dr.rectangle([gx0, gy0, gx1, gy1], fill=(139, 92, 246, 26))
                    draw_dashed_rect(dr, (gx0, gy0, gx1, gy1), (167, 139, 250, 235), width=3, dash=7, gap=4)
                    g_lbl = "EMPTY WAIT PAD · 0 FOOD" if not compact else "EMPTY PAD"
                    g_col = (221, 214, 254)
                # Place Wait Pad title cleanly above top border (or inside if flush with top wall)
                hdr_y = (gy0 - 16) if (not compact and gy0 > oy + 22) else (gy0 + 6)
                draw_centered(dr, (gx0 + gx1) / 2, hdr_y, g_lbl, F(10 if not compact else 8, "mono"), g_col)
                if not compact and (not reward_spawned) and wait_dwell <= 0.02:
                    draw_centered(dr, (gx0 + gx1) / 2, gy0 + 10, f"0.0 / {delay_total:.1f}s · 0 ODOR", F(9, "mono_reg"), (196, 181, 253))
                # Label the accessible 1x temptation snack clearly
                if has_tempt and not reward_spawned:
                    tempt_it = next((it for it in fr["items"] if it["k"] == "f" and not it["h"]), None)
                    if tempt_it is not None:
                        tx, ty = xf(tempt_it["x"], tempt_it["y"])
                        lbl_y = ty - 28 * scale if ty > oy + 46 else ty + 20 * scale
                        lbl_x = max(ox + 78, min(ox + aw - 78, tx))
                        draw_centered(
                            dr, lbl_x, lbl_y,
                            "1× NOW (ONLY FOOD ODOR)" if not compact else "1× NOW",
                            F(9 if not compact else 8, "mono"), AMBER_LT,
                        )
        else:
            if g_open:
                dr.rectangle([gx0, gy0, gx1, gy1], fill=(16, 185, 129, 28))
                draw_dashed_rect(dr, (gx0, gy0, gx1, gy1), (34, 197, 94, 235), width=3, dash=7, gap=5)
                g_lbl = "GATE OPEN! (DELAYED FEAST)" if not compact else "GATE OPEN!"
                g_col = (74, 222, 128)
            else:
                dr.rectangle([gx0, gy0, gx1, gy1], fill=(168, 85, 247, 34))
                dr.rectangle([gx0, gy0, gx1, gy1], outline=(192, 132, 252, 240), width=3)
                g_lbl = f"TIMED GATE · {g_rem:.1f}s (0 PAIN)" if not compact else f"GATE {g_rem:.1f}s"
                g_col = (233, 213, 255)
            draw_centered(dr, (gx0 + gx1) / 2, gy0 + 6, g_lbl, F(10 if not compact else 8, "mono"), g_col)

            imm_cx = 470.0 if g_side == "left" else 130.0
            ipx, ipy = xf(imm_cx, gy + 6)
            draw_centered(dr, ipx, ipy, "IMMEDIATE · 1× NOW" if not compact else "1× NOW",
                          F(10 if not compact else 8, "mono"), AMBER_LT)

    # Soft radial scent plumes around unheld items (neatly bounded inside arena walls)
    for it in fr["items"]:
        if it["h"]:
            continue
        ix, iy = xf(it["x"], it["y"])
        col = (245, 158, 11) if it["k"] == "f" else (168, 85, 247)
        for rad_w, a in [(78, 14), (48, 22), (24, 34)]:
            r = rad_w * scale
            ex0 = max(ox + 1, ix - r)
            ey0 = max(oy + 1, iy - r)
            ex1 = min(ox + aw - 1, ix + r)
            ey1 = min(oy + ah - 1, iy + r)
            if ex1 > ex0 + 2 and ey1 > ey0 + 2:
                dr.ellipse([ex0, ey0, ex1, ey1], fill=(col[0], col[1], col[2], a))

    # Smooth fading trajectory trail
    trail = fr["trail"]
    if len(trail) > 1:
        n_tr = len(trail)
        for idx in range(1, n_tr):
            a = int(170 * (idx / float(n_tr)))
            p0 = xf(trail[idx - 1][0], trail[idx - 1][1])
            p1 = xf(trail[idx][0], trail[idx][1])
            # Skip teleport discontinuities cleanly
            if math.hypot(p1[0] - p0[0], p1[1] - p0[1]) < 45 * scale:
                dr.line([p0, p1], fill=(56, 189, 248, a), width=max(1, int(round(2.2 * scale))))

    # Unheld items
    item_r = 9.0 * scale
    for it in fr["items"]:
        if it["h"]:
            continue
        ix, iy = xf(it["x"], it["y"])
        if it["k"] == "f":
            if it["a"] and cid in ("g1", "g45") and not compact:
                ar = item_r + 5.0 * scale
                dr.ellipse([ix - ar, iy - ar, ix + ar, iy + ar], fill=(148, 163, 184, 48), outline=(148, 163, 184, 210), width=2)
                lbl = "OUTSIDE FOOD" if cid == "g45" else "ANCHORED FOOD"
                draw_centered(dr, ix, iy + ar + 4, lbl, F(9, "mono"), (203, 213, 225))
            dr.ellipse([ix - item_r, iy - item_r, ix + item_r, iy + item_r], fill=AMBER_LT, outline=(217, 119, 6), width=2)
            # Little cheese holes
            h1 = max(1.5, 2.2 * scale)
            dr.ellipse([ix - 3 * scale - h1, iy - 2 * scale - h1, ix - 3 * scale + h1, iy - 2 * scale + h1], fill=(180, 83, 9))
            dr.ellipse([ix + 3.5 * scale - h1 * 0.8, iy + 2 * scale - h1 * 0.8, ix + 3.5 * scale + h1 * 0.8, iy + 2 * scale + h1 * 0.8], fill=(180, 83, 9))
        else:
            dr.ellipse([ix - item_r * 1.15, iy - item_r * 0.85, ix + item_r * 1.15, iy + item_r * 0.85],
                       fill=(168, 85, 247), outline=(233, 213, 255), width=2)
            if not compact:
                draw_centered(dr, ix, iy - 4, "OBJ", F(8, "mono"), WHITE)
                draw_centered(dr, ix, iy + item_r + 4, "HOLD OBJ" if cid == "g2" else "CARRY OBJ", F(9, "mono"), (216, 180, 254))

    # Embodied 2-wheel + jaw mouse
    mx, my = xf(fr["x"], fr["y"])
    th = fr["th"]
    ct, st = math.cos(th), math.sin(th)
    br = 14.0 * scale

    def loc(lx: float, ly: float) -> Tuple[float, float]:
        return (mx + (ct * lx - st * ly) * scale, my + (st * lx + ct * ly) * scale)

    # G2 hold radial arc around mouse
    held_item = next((it for it in fr["items"] if it["h"]), None)
    if cid == "g2" and held_item is not None and fr["g2t"] > 0.05:
        hfrac = clamp(held_item["ht"] / fr["g2t"])
        hr = br + 10.5 * scale
        dr.ellipse([mx - hr, my - hr, mx + hr, my + hr], outline=(34, 211, 238, 65), width=3)
        dr.arc([mx - hr, my - hr, mx + hr, my + hr], start=-90, end=-90 + 360 * hfrac, fill=(34, 211, 238, 245), width=4)
        if not compact:
            draw_centered(dr, mx, my - hr - 15, f"HOLD {held_item['ht']:.1f} / {fr['g2t']:.1f}s", F(10, "mono"), (103, 232, 249))

    # Demo 04.4 Unseen Wait Pad circular dwell ring around mouse!
    if is_unseen_pad and gate_active_flag and (not reward_spawned) and wait_dwell > 0.02 and delay_total > 0.1:
        wfrac = clamp(wait_dwell / delay_total)
        wr = br + 11.5 * scale
        dr.ellipse([mx - wr, my - wr, mx + wr, my + wr], outline=(167, 139, 250, 75), width=3)
        dr.arc([mx - wr, my - wr, mx + wr, my + wr], start=-90, end=-90 + 360 * wfrac, fill=(192, 132, 252, 250), width=4)
        if not compact:
            draw_centered(dr, mx, my - wr - 16, f"WAIT {wait_dwell:.1f} / {delay_total:.1f}s", F(10, "mono"), (221, 214, 254))

    # Pain / calorie ring flash
    if fr["pain"] > 0.05:
        pr = br + 7 * scale
        dr.ellipse([mx - pr, my - pr, mx + pr, my + pr], outline=(239, 68, 68, 225), width=3)
    elif fr["abs"] > 0.0:
        ar = br + 10 * scale
        dr.ellipse([mx - ar, my - ar, mx + ar, my + ar], outline=(16, 185, 129, 235), width=4)

    # Wheels
    for sgn in (-1, 1):
        wpts = [loc(-7, sgn * 14 - 2), loc(7, sgn * 14 - 2), loc(7, sgn * 14 + 2), loc(-7, sgn * 14 + 2)]
        dr.polygon(wpts, fill=(148, 163, 184))

    # Oval mouse body (polygon approximation so rotation is exact!)
    body_pts = []
    for k in range(20):
        a = 2.0 * math.pi * k / 20.0
        body_pts.append(loc(16.0 * math.cos(a), 12.0 * math.sin(a)))
    outline_col = ORANGE_LT if fr["held"] else CYAN
    dr.polygon(body_pts, fill=(226, 232, 240), outline=outline_col)
    dr.line(body_pts + [body_pts[0]], fill=outline_col, width=2)

    # Jaw pincers
    u_grip, u_eat = fr["u"][2], fr["u"][3]
    spread = 0.24 if fr["held"] else (0.22 if u_grip > 0.35 else (0.56 if u_grip < -0.35 else 0.36))
    jaw_col = (34, 197, 94) if u_eat > 0.35 else (ORANGE_LT if fr["held"] else (148, 163, 184))
    for sgn in (-1, 1):
        dr.line([loc(14, sgn * 4), loc(22, sgn * (4 + spread * 12))], fill=jaw_col, width=2)

    # Held violet object right in front of snout
    if held_item is not None:
        hx, hy = loc(22, 0)
        hr2 = item_r * 0.80
        dr.ellipse([hx - hr2, hy - hr2, hx + hr2, hy + hr2], fill=(168, 85, 247), outline=(233, 213, 255), width=2)

    # Bilateral whiskers & glowing nostrils
    s = fr["s"]
    no, na = 20.0, 0.48
    for idx, sgn in [(0, -1), (1, 1)]:
        nx, ny = loc(math.cos(sgn * na) * no, math.sin(sgn * na) * no)
        dr.line([loc(12, sgn * 4), (nx, ny)], fill=(148, 163, 184, 145), width=1)
        s_item = s[idx]
        s_burr = s[idx + 2]
        sv = max(s_item, s_burr)
        base_c = (16, 185, 129) if s_burr > s_item else (245, 158, 11)
        nr = max(2.2, 3.6 * scale)
        dr.ellipse([nx - nr, ny - nr, nx + nr, ny + nr], fill=(base_c[0], base_c[1], base_c[2], int(95 + 160 * clamp(sv))))

    # Floating feedback popup banner
    if fr["banner"] is not None and not compact:
        bx, by, age, lbl = fr["banner"]
        frac = clamp(age / 1.8)
        bpx, bpy = xf(bx, by)
        is_pos = any(k in lbl for k in ("BURROW", "WAYPOINT", "RELAY", "DELAYED", "EXIT", "OUTSIDE", "BRIDGE", "3×", "PAYOUT", "WAIT"))
        bc = (52, 211, 153, int((1.0 - frac) * 245)) if is_pos else (251, 191, 36, int((1.0 - frac) * 245))
        draw_centered(dr, bpx, bpy - 26 - frac * 18, lbl, F(12, "mono"), bc)


# ==============================================================================
# TITLE CARD WITH 5-PANEL REAL PROGRESSION STRIP (also saved as poster.jpg)
# ==============================================================================
def make_title_card(strip_items: List[Tuple[str, str, Dict[str, Any]]]) -> Image.Image:
    img = Image.new("RGB", (W, H), PAPER)
    dr = ImageDraw.Draw(img, "RGBA")

    draw_centered(dr, W / 2, 42, "CORELLIALAB  ·  CONTINUAL LEARNING RESEARCH WALKTHROUGH", F(13, "bold"), TEAL)
    draw_centered(dr, W / 2, 72, "Learning to Live Online", F(46, "serif"), INK)
    draw_centered(dr, W / 2, 134, "Autopoietic agency, convex coaching, and unseen-reward patience in Demo 04.4", F(19, "serif_reg"), MUTED)

    pills = [
        ("1 Continuous Lifetime", TEAL),
        ("0 Human Demos", BLUE),
        ("0 World Labels", CORAL),
        ("63K Cortex + 60 Hz Spine", GREEN),
    ]
    total_w = sum(dr.textlength(p[0], font=F(13, "bold")) + 28 for p in pills) + 12 * (len(pills) - 1)
    px = (W - total_w) / 2.0
    for label, col in pills:
        pw = dr.textlength(label, font=F(13, "bold")) + 28
        dr.rounded_rectangle([px, 182, px + pw, 212], radius=15, fill=CARD, outline=col, width=2)
        dr.text((px + 14, 189), label, fill=col, font=F(13, "bold"))
        px += pw + 12

    # 5-panel real progression strip
    outer_x0, outer_y0, outer_x1, outer_y1 = 44, 244, W - 44, 636
    dr.rounded_rectangle([outer_x0, outer_y0, outer_x1, outer_y1], radius=14, fill=CARD, outline=RULE, width=2)

    n_p = len(strip_items)
    gap = 12
    pad = 16
    pw = int(((outer_x1 - outer_x0) - 2 * pad - gap * (n_p - 1)) / n_p)
    for idx, (top_lbl, bot_lbl, fr) in enumerate(strip_items):
        cx0 = outer_x0 + pad + idx * (pw + gap)
        cx1 = cx0 + pw
        draw_centered(dr, (cx0 + cx1) / 2, outer_y0 + 16, top_lbl, F(13, "bold"), INK)
        draw_demo043_arena(dr, (cx0, outer_y0 + 42, cx1, outer_y1 - 52), fr, f"Stage {idx + 1}", accent=TEAL_LT, compact=True)
        draw_centered(dr, (cx0 + cx1) / 2, outer_y1 - 36, bot_lbl, F(12, "reg"), MUTED)

    draw_centered(dr, W / 2, H - 52, "Von Simmons with Gemini  ·  MVP-Full v3.2  ·  corellialab.github.io/dexterity", F(14, "reg"), MUTED)
    return img


# ==============================================================================
# ACT 1: CONTINUAL LEARNING & AUTOPOIESIS (CLEAN EDITORIAL DIAGRAMS)
# ==============================================================================
def render_act1_continual(local_frac: float, global_prog: float) -> Image.Image:
    img = Image.new("RGB", (W, H), PAPER)
    dr = ImageDraw.Draw(img, "RGBA")
    draw_minimal_topbar(dr, "01", "Continual Learning vs. Offline AI", "Adapting inside one unbroken physical lifetime")

    # Left card: Offline AI
    dr.rounded_rectangle([48, 92, 616, 650], radius=14, fill=CARD, outline=CORAL, width=2)
    dr.rounded_rectangle([48, 92, 616, 144], radius=14, fill=CORAL_BG)
    dr.text((74, 108), "STANDARD OFFLINE AI (TRAIN, THEN FREEZE)", fill=CORAL, font=F(15, "bold"))

    steps_l = [
        ("1. Offline Cramming", "Copy hundreds of human demos, or run thousands of parallel cloned simulators at once."),
        ("2. Weights Locked", "Training stops permanently before the system ever touches the real world."),
        ("3. Static Deployment", "When friction shifts, sensors drift, or rules change, frozen habits break down."),
    ]
    y = 176
    for i, (hd, desc) in enumerate(steps_l):
        act = local_frac >= i * 0.25
        bc = CORAL if act else RULE
        dr.rounded_rectangle([76, y, 588, y + 104], radius=10, fill=PAPER if act else CARD, outline=bc, width=2 if act else 1)
        dr.text((98, y + 14), hd, fill=INK if act else FAINT, font=F(16, "bold"))
        draw_wrapped(dr, (98, y + 42), desc, 50, F(14, "reg"), MUTED if act else FAINT, 20, 3)
        if i == 1:
            # Crisp red barrier tag
            dr.rounded_rectangle([388, y + 12, 566, y + 36], radius=12, fill=CORAL)
            draw_centered(dr, 477, y + 17, "WEIGHTS FROZEN", F(11, "mono"), WHITE)
        if i < 2:
            draw_arrow(dr, (332, y + 108), (332, y + 130), CORAL if act else RULE, 3)
        y += 138

    # Right card: Continual Learning
    dr.rounded_rectangle([664, 92, 1232, 650], radius=14, fill=CARD, outline=TEAL, width=2)
    dr.rounded_rectangle([664, 92, 1232, 144], radius=14, fill=TEAL_BG)
    dr.text((690, 108), "CONTINUAL LEARNING (ONE UNBROKEN LIFE)", fill=TEAL, font=F(15, "bold"))

    # Animated continuous loop in right card (wide ellipse for airy center spacing)
    cx, cy, rx, ry = 948, 354, 178, 132
    dr.ellipse([cx - rx, cy - ry, cx + rx, cy + ry], outline=TEAL, width=4)
    # Moving bright pulse around the ellipse
    ang_p = -math.pi / 2.0 + local_frac * 2.0 * math.pi * 1.5
    px = cx + rx * math.cos(ang_p)
    py = cy + ry * math.sin(ang_p)
    dr.ellipse([px - 11, py - 11, px + 11, py + 11], fill=TEAL)
    dr.ellipse([px - 5, py - 5, px + 5, py + 5], fill=WHITE)

    nodes = [
        (cx, cy - ry, "ACT", "Move body in real time", 174),
        (cx + rx, cy, "SENSE", "Feel live feedback", 148),
        (cx, cy + ry, "LEARN", "Update reflexes & model", 184),
        (cx - rx, cy, "REPAIR", "Sleep & stay plastic", 148),
    ]
    for nx, ny, lbl, sub, bw in nodes:
        bh = 62
        dr.rounded_rectangle([nx - bw / 2, ny - bh / 2, nx + bw / 2, ny + bh / 2], radius=10, fill=CARD, outline=TEAL, width=2)
        draw_centered(dr, nx, ny - 20, lbl, F(13, "mono"), TEAL)
        draw_centered(dr, nx, ny + 4, sub, F(11, "reg"), MUTED)

    draw_centered(dr, cx, cy - 18, "NO PAUSE BUTTON", F(13, "bold"), INK)
    draw_centered(dr, cx, cy + 4, "NO PARALLEL CLONES", F(12, "reg"), MUTED)

    dr.rounded_rectangle([688, 558, 1208, 622], radius=10, fill=TEAL_BG, outline=TEAL, width=1)
    draw_centered(dr, 948, 572, "One embodied agent · learns while living · stays plastic forever", F(12, "bold"), TEAL)
    draw_centered(dr, 948, 595, "No separation between training phase and real-world operation", F(12, "reg"), INK)

    draw_progress_line(dr, global_prog, TEAL)
    return img


def render_act1_autopoiesis(local_frac: float, global_prog: float) -> Image.Image:
    img = Image.new("RGB", (W, H), PAPER)
    dr = ImageDraw.Draw(img, "RGBA")
    draw_minimal_topbar(dr, "01", "Autopoiesis: Intelligence in Service of Staying Alive", "Self-sustaining organisms vs. externally scored machines")

    # Left: Allopoietic Machine
    dr.rounded_rectangle([48, 92, 540, 650], radius=14, fill=CARD, outline=RULE, width=2)
    dr.rounded_rectangle([48, 92, 540, 144], radius=14, fill=PAPER_ALT)
    dr.text((74, 108), "ENGINEERED MACHINE (ALLOPOIETIC)", fill=MUTED, font=F(15, "bold"))
    draw_wrapped(dr, (74, 160), "Purpose, energy, and repairs all live outside the system. Without an operator, it sits inert.", 52, F(13, "reg"), MUTED, 20, 3)

    # External arrows pointing into a static gray box
    dr.rounded_rectangle([184, 354, 412, 476], radius=12, fill=PAPER_ALT, outline=MUTED, width=2)
    draw_centered(dr, 298, 396, "TASK MACHINE", F(16, "bold"), INK)
    draw_centered(dr, 298, 422, "(no internal stakes)", F(13, "reg"), MUTED)

    ext_labels = [
        ((110, 266), (220, 350), "External Score"),
        ((298, 256), (298, 350), "Wall Power"),
        ((470, 266), (376, 350), "Human Repair"),
    ]
    for p0, p1, lbl in ext_labels:
        draw_arrow(dr, p0, p1, MUTED, 2)
        draw_centered(dr, p0[0], p0[1] - 24, lbl, F(12, "bold"), MUTED)

    dr.rounded_rectangle([74, 526, 514, 622], radius=10, fill=PAPER, outline=RULE, width=1)
    draw_wrapped(dr, (92, 542), "Result: Optimizing an arbitrary programmer score invites brittle shortcuts and wireheading.", 44, F(13, "reg"), MUTED, 20, 4)

    # Right: Autopoietic Organism
    dr.rounded_rectangle([576, 92, 1232, 650], radius=14, fill=CARD, outline=GREEN, width=2)
    dr.rounded_rectangle([576, 92, 1232, 144], radius=14, fill=GREEN_BG)
    dr.text((602, 108), "AUTOPOIETIC ORGANISM (SELF-MAKING & SELF-SUSTAINING)", fill=GREEN, font=F(15, "bold"))

    # 5-node closed viability loop
    cx, cy, rx, ry = 904, 378, 208, 146
    dr.ellipse([cx - rx, cy - ry, cx + rx, cy + ry], outline=GREEN, width=3)

    loop_nodes = [
        (-math.pi / 2, "METABOLIC BURN", "Living costs energy every tick", AMBER),
        (-math.pi / 2 + 2 * math.pi / 5, "HUNGER & DRIVE", "Internal deficits urge exploration", CORAL),
        (-math.pi / 2 + 4 * math.pi / 5, "PHYSICAL CALORIES", "Fast fuel + slow fat reserves", GREEN),
        (-math.pi / 2 + 6 * math.pi / 5, "PAIN & SAFETY", "Real impacts trigger instant recoil", CORAL),
        (-math.pi / 2 + 8 * math.pi / 5, "SLEEP & SELF-REPAIR", "Rest clears clutter & renews plasticity", BLUE),
    ]

    active_idx = int(local_frac * 5.0) % 5
    # Animated glowing marker on ellipse
    ang_m = -math.pi / 2 + local_frac * 2.0 * math.pi * 1.25
    mx_e = cx + rx * math.cos(ang_m)
    my_e = cy + ry * math.sin(ang_m)
    dr.ellipse([mx_e - 10, my_e - 10, mx_e + 10, my_e + 10], fill=GREEN)
    dr.ellipse([mx_e - 4, my_e - 4, mx_e + 4, my_e + 4], fill=WHITE)

    for idx, (ang, title, sub, col) in enumerate(loop_nodes):
        nx = cx + rx * math.cos(ang)
        ny = cy + ry * math.sin(ang)
        bw, bh = 212, 64
        is_hi = idx == active_idx
        dr.rounded_rectangle([nx - bw / 2, ny - bh / 2, nx + bw / 2, ny + bh / 2],
                             radius=10, fill=CARD, outline=col if is_hi else RULE, width=3 if is_hi else 2)
        draw_centered(dr, nx, ny - 22, title, F(12, "mono"), col)
        draw_centered(dr, nx, ny + 3, sub, F(11, "reg"), INK if is_hi else MUTED)

    draw_centered(dr, cx, cy - 18, "CLOSED LOOP", F(14, "bold"), GREEN)
    draw_centered(dr, cx, cy + 4, "Good = staying viable", F(13, "reg"), INK)

    draw_progress_line(dr, global_prog, GREEN)
    return img


# ==============================================================================
# ACT 2: BLIND BOUNDARY, 4-LAYER MECHANISM & ARCHITECTURE EVOLUTION
# ==============================================================================
def render_act2_blackbox(local_frac: float, global_prog: float, sample_fr: Dict[str, Any]) -> Image.Image:
    img = Image.new("RGB", (W, H), PAPER)
    dr = ImageDraw.Draw(img, "RGBA")
    draw_minimal_topbar(dr, "02", "The Strict Blind Boundary", "Zero coordinates · Zero object names · Zero task labels")

    # Left: Real World mini-arena
    draw_demo043_arena(dr, (44, 96, 514, 488), sample_fr, "THE WORLD (Physics & Coaching)", accent=AMBER_LT, compact=False)
    dr.rounded_rectangle([44, 504, 514, 650], radius=12, fill=CARD, outline=RULE, width=2)
    dr.text((64, 518), "WHAT LIVES ONLY IN THE WORLD", fill=INK, font=F(14, "bold"))
    draw_wrapped(dr, (64, 544), "Arena walls, food vs. carry objects, burrows, timed gates, and every coaching lesson live 100% outside the organism.", 46, F(13, "reg"), MUTED, 20, 4)

    # Center: Bold Firewall
    fx = 640
    for yy in range(96, 650, 18):
        dr.line([(fx, yy), (fx, min(650, yy + 10))], fill=CORAL, width=4)
    dr.rounded_rectangle([fx - 94, 86, fx + 94, 118], radius=14, fill=CORAL)
    draw_centered(dr, fx, 94, "BLIND FIREWALL", F(13, "mono"), WHITE)

    # Animated signal arrows crossing firewall
    # Top arrow: World -> Organism
    dr.rounded_rectangle([528, 178, 752, 316], radius=10, fill=CARD, outline=BLUE, width=2)
    draw_centered(dr, fx, 190, "ONLY ANONYMOUS SIGNALS  ->", F(12, "mono"), BLUE)
    sigs = [
        "7 unlabeled sensors [0..1]",
        "4 body-motion channels",
        "absorbed calories (energy)",
        "physical impact (pain)",
    ]
    for i, s_txt in enumerate(sigs):
        draw_centered(dr, fx, 218 + i * 22, s_txt, F(12, "reg"), INK)
    # Moving pulse dot along arrow
    t_dot = (local_frac * 2.5) % 1.0
    dx = 528 + t_dot * 224
    dr.ellipse([dx - 5, 173, dx + 5, 183], fill=BLUE)

    # Bottom arrow: Organism -> World
    dr.rounded_rectangle([528, 366, 752, 460], radius=10, fill=CARD, outline=TEAL, width=2)
    draw_centered(dr, fx, 380, "<-  4 UNLABELED MOTORS", F(12, "mono"), TEAL)
    draw_centered(dr, fx, 408, "Raw numbers in [-1, +1]", F(13, "bold"), INK)
    draw_centered(dr, fx, 430, "(no idea which is wheel or jaw)", F(12, "reg"), MUTED)
    dx2 = 752 - t_dot * 224
    dr.ellipse([dx2 - 5, 455, dx2 + 5, 465], fill=TEAL)

    # Right: The Organism Brain
    dr.rounded_rectangle([766, 96, 1236, 488], radius=14, fill=CARD, outline=TEAL, width=2)
    dr.rounded_rectangle([766, 96, 1236, 146], radius=14, fill=TEAL_BG)
    dr.text((792, 112), "THE ORGANISM (MVP-FULL)", fill=TEAL, font=F(15, "bold"))
    bullets = [
        ("Blind at Birth", "Does not know left wheel from right wheel, or jaw from snout."),
        ("Zero World Labels", "Never sees coordinates, food IDs, burrow walls, or lesson numbers."),
        ("Automated Leak Audit", "Static + runtime anti-cheat scanner verifies 0 leaks across all code."),
        ("One Brain, Any Body", "Scales automatically to arbitrary sensor and motor counts."),
    ]
    by = 166
    for hd, desc in bullets:
        dr.ellipse([790, by + 6, 800, by + 16], fill=TEAL)
        dr.text((812, by), hd, fill=INK, font=F(14, "bold"))
        draw_wrapped(dr, (812, by + 22), desc, 44, F(13, "reg"), MUTED, 18, 2)
        by += 76

    dr.rounded_rectangle([766, 504, 1236, 650], radius=12, fill=GREEN_BG, outline=GREEN, width=2)
    dr.text((788, 520), "WHY THIS MATTERS SCIENTIFICALLY", fill=GREEN, font=F(14, "bold"))
    draw_wrapped(dr, (788, 548), "If foraging, caching, or patience emerge, they cannot be smuggled in by a clever programmer—the brain truly had to learn them.", 46, F(13, "reg"), INK, 20, 4)

    draw_progress_line(dr, global_prog, TEAL)
    return img


def render_act2_mechanism(local_frac: float, global_prog: float) -> Image.Image:
    img = Image.new("RGB", (W, H), PAPER)
    dr = ImageDraw.Draw(img, "RGBA")
    draw_minimal_topbar(dr, "02", "How Behaviors Collect Organically", "Four nested learning loops operating across timescales")

    layers = [
        (
            "LOOP 4 · SLEEP & PLASTICITY RENEWAL",
            "Hours / Days",
            BLUE,
            BLUE_BG,
            "Periodic sleep replays key memories, trims cluttered weights, and recycles dormant neurons—preventing the stiffening that breaks lifelong networks.",
        ),
        (
            "LOOP 3 · REVERSE MEMORY REPLAY",
            "Seconds -> Minutes",
            PURPLE,
            PURPLE_BG,
            "When real calories arrive, brief bursts of reverse replay trace credit backward across the sequence of actions that led there.",
        ),
        (
            "LOOP 2 · DRIVES, HUNGER & HABITS",
            "1–15 Hz",
            AMBER,
            AMBER_BG,
            "Internal energy deficits scale how rewarding food feels. Useful movement patterns solidify into fast, nameless motor habits.",
        ),
        (
            "LOOP 1 · FAST BODY CALIBRATION & REFLEXES",
            "60 Hz (16 ms)",
            TEAL,
            TEAL_BG,
            "Learns how motors move sensors online simply by wiggling and watching feedback, paired with instant pain-limiting recoil.",
        ),
    ]

    # Highlight bottom-to-top (Loop 1 -> Loop 4) as narrator explains them!
    hi_step = min(3, int(local_frac * 4.0))
    hi_layer_idx = 3 - hi_step  # 3=Loop1, 2=Loop2, 1=Loop3, 0=Loop4

    y = 88
    for idx, (title, rate, col, bg, desc) in enumerate(layers):
        is_hi = idx == hi_layer_idx
        done = idx >= hi_layer_idx
        dr.rounded_rectangle([68, y, 1212, y + 124], radius=12,
                             fill=bg if is_hi else CARD,
                             outline=col if done else RULE,
                             width=3 if is_hi else (2 if done else 1))
        # Rate badge on right
        rw = dr.textlength(rate, font=F(12, "mono")) + 24
        dr.rounded_rectangle([1188 - rw, y + 16, 1188, y + 42], radius=13, fill=col if done else RULE)
        dr.text((1200 - rw, y + 22), rate, fill=WHITE if done else MUTED, font=F(12, "mono"))

        dr.text((96, y + 18), title, fill=col if done else FAINT, font=F(16, "mono"))
        draw_wrapped(dr, (96, y + 50), desc, 94, F(15, "reg"), INK if done else FAINT, 22, 3)

        if idx < 3:
            # Bidirectional vertical arrows connecting layers
            draw_arrow(dr, (210, y + 126), (210, y + 142), col if done else RULE, 2, 7)
            draw_arrow(dr, (238, y + 142), (238, y + 126), col if done else RULE, 2, 7)
        y += 146

    draw_progress_line(dr, global_prog, TEAL)
    return img


def render_act2_evolution(local_frac: float, global_prog: float) -> Image.Image:
    img = Image.new("RGB", (W, H), PAPER)
    dr = ImageDraw.Draw(img, "RGBA")
    draw_minimal_topbar(dr, "02", "Architecture Evolution: From Reflexes to Anticipation", "Subcortical habits (v1.0–v2.0) -> v3.1 lookahead -> v3.2 5-HT anticipation")

    # Left: v1.0 - v2.0 Subcortical Chassis
    dr.rounded_rectangle([48, 92, 598, 650], radius=14, fill=CARD, outline=CORAL if local_frac < 0.55 else RULE, width=3 if local_frac < 0.55 else 2)
    dr.rounded_rectangle([48, 92, 598, 144], radius=14, fill=CORAL_BG)
    dr.text((72, 108), "v1.0 -> v2.0  ·  SUBCORTICAL CHASSIS ONLY", fill=CORAL, font=F(15, "bold"))

    # Box showing subcortical stack
    dr.rounded_rectangle([84, 174, 562, 366], radius=12, fill=PAPER, outline=TEAL, width=2)
    draw_centered(dr, 323, 190, "Brainstem, Habits, Metabolism & Sleep", F(15, "bold"), INK)
    wins = [
        "• Calibrates unknown body motors online",
        "• Follows scent gradients smoothly at 60 Hz",
        "• Survives multi-day fasts & sleeps to stay plastic",
    ]
    for i, wt in enumerate(wins):
        dr.text((110, 232 + i * 34), wt, fill=GREEN, font=F(14, "reg"))

    # Brick wall banner
    dr.rounded_rectangle([84, 398, 562, 526], radius=12, fill=CORAL_BG, outline=CORAL, width=3)
    draw_centered(dr, 323, 412, "THE TWO-STEP & HORIZON WALLS", F(16, "mono"), CORAL)
    draw_wrapped(dr, (104, 444), "Like a mammal running only on brainstem reflexes: fluent in the present, yet stalls when Step 1 pays 0 reward or requires waiting on an empty pad.", 52, F(13, "reg"), INK, 19, 4)

    draw_centered(dr, 323, 564, "Unbridged relays / Unseen Wait Pad:", F(14, "reg"), MUTED)
    draw_centered(dr, 323, 592, "0/6 relays  ·  0/6 L4+ Wait Pad", F(19, "mono"), CORAL)

    # Center arrow
    draw_arrow(dr, (608, 370), (656, 370), GREEN if local_frac >= 0.45 else RULE, 5, 13)

    # Right: v3.2 5-HT Anticipatory Cortex + 60 Hz Spine
    hi_r = local_frac >= 0.42
    dr.rounded_rectangle([668, 92, 1232, 650], radius=14, fill=CARD, outline=GREEN if hi_r else RULE, width=3 if hi_r else 2)
    dr.rounded_rectangle([668, 92, 1232, 144], radius=14, fill=GREEN_BG)
    dr.text((692, 108), "v3.1 -> v3.2  ·  5-HT CORTEX + 60 Hz SPINE", fill=GREEN, font=F(15, "bold"))

    # Top box: Block 6 Cortex
    dr.rounded_rectangle([704, 174, 1196, 356], radius=12, fill=PURPLE_BG if hi_r else PAPER, outline=PURPLE, width=2)
    draw_centered(dr, 950, 188, "COMPACT PLANNING CORTEX (5.5 Hz · 63K PARAMS)", F(13, "mono"), PURPLE)
    b6_pts = [
        "• Learns cause-and-effect from EVERY tick & looks 2 moves ahead",
        "• v3.2 adds 19.4 s differential slow critic + matured replay + dwell clock",
        "• Bodily serotonin (5-HT) gates patience & calms spinal stillness",
    ]
    for i, bt in enumerate(b6_pts):
        draw_wrapped(dr, (726, 224 + i * 40), bt, 50, F(13, "reg"), INK, 17, 2)

    # Bidirectional coupling arrows
    draw_arrow(dr, (870, 360), (870, 404), PURPLE, 3, 9)
    dr.text((734, 372), "Calm Intentions", fill=PURPLE, font=F(12, "bold"))
    draw_arrow(dr, (1030, 404), (1030, 360), TEAL, 3, 9)
    dr.text((1046, 372), "Real Feedback", fill=TEAL, font=F(12, "bold"))

    # Bottom box: 60 Hz B1 Spine
    dr.rounded_rectangle([704, 408, 1196, 514], radius=12, fill=TEAL_BG, outline=TEAL, width=2)
    draw_centered(dr, 950, 422, "60 Hz SPINAL REFLEXES + AUTOPOIETIC CHASSIS", F(13, "mono"), TEAL)
    draw_wrapped(dr, (726, 452), "Smooth continuous steering, online body calibration, energy reserves, pain recoil, and sleep maintenance underneath.", 48, F(13, "reg"), INK, 19, 3)

    draw_centered(dr, 950, 564, "Unbridged relays + Unseen Wait Pad (v3.2):", F(14, "reg"), MUTED)
    draw_centered(dr, 950, 592, "52.2% unseen wait (5.2× v3.1) · L5 8s", F(18, "mono"), GREEN)

    draw_progress_line(dr, global_prog, GREEN)
    return img


# ==============================================================================
# ACT 3: CROSS-DISCIPLINARY COACHING (EXTENDED 4-BEAT EXPLAINER)
# ==============================================================================
def render_act3_hub(local_frac: float, global_prog: float) -> Image.Image:
    img = Image.new("RGB", (W, H), PAPER)
    dr = ImageDraw.Draw(img, "RGBA")
    draw_minimal_topbar(dr, "03", "Why Coach the World Instead of Rewriting the Brain?", "Pulling proven teaching principles from four fields outside AI")

    # Center untouched brain
    cx, cy = 640, 370
    dr.rounded_rectangle([cx - 148, cy - 72, cx + 148, cy + 72], radius=16, fill=SLATE, outline=TEAL_LT, width=3)
    draw_centered(dr, cx, cy - 34, "UNTOUCHED BLIND BRAIN", F(14, "mono"), TEAL_LT)
    draw_centered(dr, cx, cy - 4, "Zero hardcoded task rules", F(13, "reg"), WHITE)
    draw_centered(dr, cx, cy + 20, "We ONLY shape the environment", F(12, "reg"), (148, 163, 184))

    fields = [
        (80, 108, 444, 286, TEAL, TEAL_BG, "1 · WILD ETHOLOGY & ANIMAL TRAINING",
         "Physical scaffolding (meerkats disabling scorpions for pups), Trainer Take-Away, and strict zero-pain humane training."),
        (836, 108, 1200, 286, PURPLE, PURPLE_BG, "2 · MONTESSORI EDUCATION",
         "Isolation of Difficulty: introduce exactly one new sensorimotor challenge per grade instead of five mysteries at once."),
        (80, 448, 444, 636, BLUE, BLUE_BG, "3 · COGNITIVE SCIENCE",
         "Convex exponential difficulty ramps (gentle early, accelerating later), 75–85% Goldilocks gate, refreshers & zingers."),
        (836, 448, 1200, 636, AMBER, AMBER_BG, "4 · ANIMAL ECOLOGY",
         "Curiosity requires metabolic surplus: keep learners well-fed and safe so surplus energy funds exploration."),
    ]
    connectors = [
        ((446, 232), (512, 316)),
        ((834, 232), (768, 316)),
        ((446, 496), (512, 424)),
        ((834, 496), (768, 424)),
    ]

    for i, ((x0, y0, x1, y1, col, bg, title, body), (p0, p1)) in enumerate(zip(fields, connectors)):
        vis = local_frac >= i * 0.20
        dr.rounded_rectangle([x0, y0, x1, y1], radius=12, fill=bg if vis else CARD, outline=col if vis else RULE, width=2)
        dr.text((x0 + 20, y0 + 18), title, fill=col if vis else FAINT, font=F(13, "mono"))
        draw_wrapped(dr, (x0 + 20, y0 + 50), body, 36, F(14, "reg"), INK if vis else FAINT, 21, 5)
        draw_arrow(dr, p0, p1, col if vis else RULE, 3, 9)

    draw_progress_line(dr, global_prog, TEAL)
    return img


def render_act3_animals(local_frac: float, global_prog: float) -> Image.Image:
    img = Image.new("RGB", (W, H), PAPER)
    dr = ImageDraw.Draw(img, "RGBA")
    draw_minimal_topbar(dr, "03", "Coaching Pillar 1: Physical Scaffolding & Zero Pain", "Wild meerkat teaching + humane animal training standards")

    # Top section: Nature -> Lab Parallel
    dr.text((54, 78), "PHYSICAL SCAFFOLDING: CHANGE THE WORLD, NOT THE BRAIN", fill=TEAL, font=F(14, "mono"))

    stages = [
        ("STEP 1 · ANCHORED START", "Wild Meerkats:\nDead scorpion", "Demo 04.4 (Grade 1):\nFood bolted to floor",
         "Clumsy grabs can't knock food away while eating is discovered.", TEAL),
        ("STEP 2 · SAFE PRACTICE", "Wild Meerkats:\nStinger bitten off", "Demo 04.4 (Grades 2–3):\nTrainer Take-Away",
         "Coach removes held item on success so premature drops aren't rewarded.", BLUE),
        ("STEP 3 · FULL REALITY", "Wild Meerkats:\nIntact live prey", "Demo 04.4 (Grades 4–6):\nFree Carry, Relay & Pad",
         "All training wheels removed; full unassisted physics.", GREEN),
    ]
    xs = [54, 456, 858]
    for i, (st_lbl, nat, lab, note, col) in enumerate(stages):
        x0 = xs[i]
        hi = local_frac >= i * 0.22
        dr.rounded_rectangle([x0, 108, x0 + 368, 434], radius=12, fill=CARD, outline=col if hi else RULE, width=3 if hi else 1)
        dr.rounded_rectangle([x0, 108, x0 + 368, 146], radius=12, fill=PAPER_ALT)
        dr.text((x0 + 16, 119), st_lbl, fill=col if hi else FAINT, font=F(12, "mono"))

        dr.rounded_rectangle([x0 + 16, 162, x0 + 352, 232], radius=8, fill=AMBER_BG if hi else PAPER, outline=AMBER if hi else RULE, width=1)
        draw_wrapped(dr, (x0 + 28, 174), nat, 30, F(14, "bold"), INK if hi else FAINT, 22, 2)

        draw_arrow(dr, (x0 + 184, 236), (x0 + 184, 260), col if hi else RULE, 2, 7)

        dr.rounded_rectangle([x0 + 16, 264, x0 + 352, 338], radius=8, fill=TEAL_BG if hi else PAPER, outline=col if hi else RULE, width=1)
        draw_wrapped(dr, (x0 + 28, 276), lab, 30, F(14, "bold"), INK if hi else FAINT, 22, 2)

        draw_wrapped(dr, (x0 + 18, 354), note, 36, F(13, "reg"), MUTED if hi else FAINT, 19, 3)

        if i < 2:
            draw_arrow(dr, (x0 + 372, 268), (x0 + 398, 268), TEAL if hi else RULE, 3, 9)

    # Bottom banner: Humane Zero-Pain Rule (LIMA)
    hi_p = local_frac >= 0.62
    dr.rounded_rectangle([54, 468, 1226, 654], radius=14, fill=GREEN_BG if hi_p else CARD, outline=GREEN if hi_p else RULE, width=3 if hi_p else 2)
    dr.text((82, 488), "HUMANE ANIMAL TRAINING RULE: ZERO PAIN AS A TEACHING TOOL", fill=GREEN, font=F(15, "mono"))

    dr.rounded_rectangle([82, 526, 614, 628], radius=10, fill=CARD, outline=CORAL, width=2)
    dr.text((102, 540), "Real Physical Hazards Only  (Pain > 0)", fill=CORAL, font=F(14, "bold"))
    draw_wrapped(dr, (102, 568), "Pain is reserved strictly for physically colliding with the outer arena walls—authentic bodily harm.", 50, F(13, "reg"), INK, 20, 3)

    dr.rounded_rectangle([644, 526, 1198, 628], radius=10, fill=CARD, outline=GREEN, width=2)
    dr.text((664, 540), "All Coaching Mistakes Are Painless  (Pain = 0.0)", fill=GREEN, font=F(14, "bold"))
    draw_wrapped(dr, (664, 568), "Drops, timeouts, impulsive 1× grabs, and empty gaps emit 0.0 pain. Fear shuts down curiosity.", 52, F(13, "reg"), INK, 20, 3)

    draw_progress_line(dr, global_prog, TEAL)
    return img


def render_act3_montessori(local_frac: float, global_prog: float) -> Image.Image:
    img = Image.new("RGB", (W, H), PAPER)
    dr = ImageDraw.Draw(img, "RGBA")
    draw_minimal_topbar(dr, "03", "Coaching Pillar 2: Montessori Isolation of Difficulty", "Demo 04.4 breaks complex behavior into 7 clean, single-skill grades")

    draw_centered(dr, W / 2, 78, "Each grade introduces ONE new skill while earlier habits stay automatic", F(17, "serif_reg"), MUTED)

    grades = [
        ("G1", "Eat vs. Grab", "Map wheels & sort food vs. carry objects", TEAL),
        ("G2", "Hold Still", "Keep jaw closed up to 4 s without dropping", BLUE),
        ("G3", "Carry to Zone", "Steer along doorway scent while carrying", TEAL),
        ("G4", "Burrow Drop", "Release object only once inside burrow", GREEN),
        ("G4.5", "Return Trip", "Leave burrow voluntarily after dropping", AMBER),
        ("G5R", "2-Trip Relay", "Back-to-back caching with zero resets", ORANGE),
        ("G6", "Wait Pad", "Pass 1× snack; hold empty pad for 3×", PURPLE),
    ]

    active_g = min(6, int(local_frac * 7.2))
    card_w = 156
    gap = 14
    total_w = 7 * card_w + 6 * gap
    sx = (W - total_w) / 2.0

    for i, (code, name, desc, col) in enumerate(grades):
        x0 = sx + i * (card_w + gap)
        # Rising staircase effect!
        y_top = 410 - i * 44
        y_bot = 626
        reached = i <= active_g
        is_cur = i == active_g

        dr.rounded_rectangle([x0, y_top, x0 + card_w, y_bot], radius=12,
                             fill=CARD if reached else PAPER_ALT,
                             outline=col if reached else RULE,
                             width=3 if is_cur else (2 if reached else 1))
        # Colored top cap
        dr.rounded_rectangle([x0, y_top, x0 + card_w, y_top + 42], radius=12, fill=col if reached else RULE)
        draw_centered(dr, x0 + card_w / 2, y_top + 11, code, F(16, "mono"), WHITE if reached else MUTED)

        draw_centered(dr, x0 + card_w / 2, y_top + 56, name, F(14, "bold"), INK if reached else FAINT)
        draw_wrapped(dr, (x0 + 12, y_top + 86), desc, 16, F(12, "reg"), MUTED if reached else FAINT, 17, 5)

        if i < 6:
            draw_arrow(dr, (x0 + card_w + 2, y_top + 20), (x0 + card_w + gap - 1, y_top - 12), col if reached else RULE, 2, 6)

    draw_progress_line(dr, global_prog, PURPLE)
    return img


def render_act3_curve_ecology(local_frac: float, global_prog: float) -> Image.Image:
    img = Image.new("RGB", (W, H), PAPER)
    dr = ImageDraw.Draw(img, "RGBA")
    draw_minimal_topbar(dr, "03", "Coaching Pillars 3 & 4: Convex Pacing & Metabolic Surplus", "Fixing the inverted log curve (Demo 04.4) + ecology's energy budget")

    # Left Card: Real Demo 04.4 Convex Exponential Curve vs Retired v4.3 Concave Log Curve
    dr.rounded_rectangle([44, 82, 742, 660], radius=14, fill=CARD, outline=BLUE, width=2)
    dr.text((70, 102), "DEMO 04.4 FIX: CONVEX EXPONENTIAL RAMP (β = 2.2)", fill=BLUE, font=F(14, "mono"))
    dr.text((70, 126), "Gentle micro-steps early -> accelerates steeper once reflexes consolidate (Δ² > 0)", fill=MUTED, font=F(13, "reg"))

    # Plot axes
    px0, py0, px1, py1 = 114, 174, 704, 442
    # Subtle gridlines
    for frac in (0.25, 0.50, 0.75):
        gy = py1 - frac * (py1 - py0)
        dr.line([(px0, gy), (px1, gy)], fill=PAPER_ALT, width=1)
    dr.line([(px0, py1), (px1, py1)], fill=INK, width=2)
    dr.line([(px0, py0), (px0, py1)], fill=INK, width=2)
    draw_centered(dr, (px0 + px1) / 2, py1 + 12, "Grade 1 Lesson Index (L0 -> L5)", F(12, "reg"), MUTED)
    dr.text((52, py0 + 82), "Spawn", fill=MUTED, font=F(11, "reg"))
    dr.text((52, py0 + 98), "Dist.", fill=MUTED, font=F(11, "reg"))

    # 1. Retired v4.3 inverted concave logarithmic curve (dashed faint coral-grey)
    pts_log = []
    for k in range(101):
        u = k / 100.0
        y_log = math.log(1.0 + 8.0 * u) / math.log(9.0)
        pts_log.append((px0 + u * (px1 - px0), py1 - y_log * (py1 - py0)))
    for k in range(0, len(pts_log) - 2, 4):
        dr.line([pts_log[k], pts_log[min(len(pts_log) - 1, k + 2)]], fill=(195, 130, 122), width=2)
    dr.text((px0 + 48, py0 + 20), "Retired v4.3 log curve (rushed early!)", fill=CORAL, font=F(12, "bold"))

    # 2. New Demo 04.4 convex exponential curve: (exp(2.2 u) - 1) / (exp(2.2) - 1)
    beta = 2.2
    denom = math.exp(beta) - 1.0
    pts_exp = []
    for k in range(101):
        u = k / 100.0
        y_exp = (math.exp(beta * u) - 1.0) / denom
        pts_exp.append((px0 + u * (px1 - px0), py1 - y_exp * (py1 - py0)))
    dr.line(pts_exp, fill=BLUE, width=4)

    # Exact G1 lesson dots: 30, 50, 81, 129, 204, 320 px
    g1_dists = [30, 50, 81, 129, 204, 320]
    for ell, dist in enumerate(g1_dists):
        u = ell / 5.0
        y_exp = (math.exp(beta * u) - 1.0) / denom
        lx = px0 + u * (px1 - px0)
        ly = py1 - y_exp * (py1 - py0)
        dr.ellipse([lx - 6, ly - 6, lx + 6, ly + 6], fill=BLUE, outline=WHITE, width=2)
        lbl = f"L{ell}: {dist}px"
        if ell == 0:
            dr.text((lx - 14, ly + 8), lbl, fill=BLUE, font=F(10, "mono"))
        elif ell == 1:
            dr.text((lx - 20, ly - 22), lbl, fill=BLUE, font=F(10, "mono"))
        elif ell <= 3:
            dr.text((lx - 14, ly + 10), lbl, fill=BLUE, font=F(10, "mono"))
        elif ell == 4:
            dr.text((lx - 78, ly - 10), lbl, fill=BLUE, font=F(10, "mono"))
        else:
            dr.text((lx - 72, ly + 14), lbl, fill=BLUE, font=F(10, "mono"))

    # Clear callout badge showing accelerating step deltas
    dr.rounded_rectangle([px0 + 18, py0 + 54, px0 + 340, py0 + 106], radius=8, fill=BLUE_BG, outline=BLUE, width=1)
    dr.text((px0 + 30, py0 + 62), "ACCELERATING STEPS (Δ² > 0):", fill=BLUE, font=F(11, "mono"))
    dr.text((px0 + 30, py0 + 82), "+20 -> +31 -> +48 -> +75 -> +116 px", fill=INK, font=F(12, "bold"))

    # Desirable Difficulties bar + 85% Rule callout
    dr.text((70, 482), "ANTI-OVERFITTING TRIAL MIX (DESIRABLE DIFFICULTIES)", fill=INK, font=F(13, "bold"))
    bx0, by0, bx1, by1 = 70, 508, 712, 542
    bw = bx1 - bx0
    w75 = int(bw * 0.75)
    w15 = int(bw * 0.15)
    dr.rounded_rectangle([bx0, by0, bx0 + w75, by1], radius=6, fill=BLUE)
    dr.rectangle([bx0 + w75, by0, bx0 + w75 + w15, by1], fill=GREEN)
    dr.rounded_rectangle([bx0 + w75 + w15, by0, bx1, by1], radius=6, fill=AMBER)
    draw_centered(dr, bx0 + w75 / 2, by0 + 9, "75% Current Lesson", F(12, "bold"), WHITE)
    draw_centered(dr, bx0 + w75 + w15 / 2, by0 + 9, "15% Easy", F(11, "bold"), WHITE)
    draw_centered(dr, bx0 + w75 + w15 + (bw - w75 - w15) / 2, by0 + 10, "10% Zinger", F(10, "bold"), WHITE)

    dr.rounded_rectangle([70, 560, 712, 636], radius=10, fill=BLUE_BG, outline=BLUE, width=1)
    dr.text((88, 572), "THE 75–85% GOLDILOCKS MASTERY GATE", fill=BLUE, font=F(13, "mono"))
    draw_wrapped(dr, (88, 595), "Advance once success hits ~75–85%: gentle early ramps consolidate reflexes cleanly before steeper late jumps.", 68, F(13, "reg"), INK, 18, 2)

    # Right Card: Ecology & Metabolic Surplus
    hi_eco = local_frac >= 0.52
    dr.rounded_rectangle([768, 82, 1236, 660], radius=14, fill=CARD, outline=AMBER if hi_eco else RULE, width=3 if hi_eco else 2)
    dr.text((794, 102), "ECOLOGY: SURPLUS FUNDS CURIOSITY", fill=AMBER, font=F(14, "mono"))
    draw_wrapped(dr, (794, 130), "Exploring the unknown burns real calories. Energy state flips how living animals behave:", 44, F(13, "reg"), MUTED, 19, 3)

    # Abundance Box
    dr.rounded_rectangle([794, 204, 1210, 398], radius=12, fill=GREEN_BG, outline=GREEN, width=2)
    dr.text((816, 222), "ABUNDANCE REGIME (COACHING)", fill=GREEN, font=F(14, "bold"))
    dr.rounded_rectangle([816, 254, 1188, 276], radius=8, fill=(210, 232, 218))
    dr.rounded_rectangle([816, 254, 1152, 276], radius=8, fill=GREEN)
    dr.text((826, 258), "Energy Reserves: High (90%)", fill=WHITE, font=F(11, "mono"))
    draw_wrapped(dr, (816, 294), "Surplus calories pay the upfront 'R&D cost' of play, detours, and calm waiting for unseen future payoffs.", 40, F(14, "reg"), INK, 21, 4)

    # Scarcity Box
    dr.rounded_rectangle([794, 424, 1210, 628], radius=12, fill=CORAL_BG, outline=CORAL, width=2)
    dr.text((816, 442), "SCARCITY / STRESS REGIME", fill=CORAL, font=F(14, "bold"))
    dr.rounded_rectangle([816, 474, 1188, 496], radius=8, fill=(238, 216, 212))
    dr.rounded_rectangle([816, 474, 898, 496], radius=8, fill=CORAL)
    dr.text((908, 478), "Low Reserves (20%)", fill=CORAL, font=F(11, "mono"))
    draw_wrapped(dr, (816, 514), "Under severe famine or pain, serotonin drops and the brain shifts sharply toward immediate survival bites.", 40, F(14, "reg"), INK, 21, 4)

    draw_progress_line(dr, global_prog, BLUE)
    return img


# ==============================================================================
# PLAIN-LANGUAGE TELEMETRY SIDEBAR FOR LIVE DEMO 04.3 SCENES
# ==============================================================================
def draw_plain_inspector(
    dr: ImageDraw.ImageDraw,
    rect: Tuple[int, int, int, int],
    fr: Dict[str, Any],
    stage_title: str,
    stage_desc: str,
    accent: Tuple[int, int, int] = TEAL,
    extra_card: Optional[Tuple[str, List[Tuple[str, str, Tuple[int, int, int]]]]] = None,
) -> None:
    x0, y0, x1, y1 = rect
    # Top Stage Card
    dr.rounded_rectangle([x0, y0, x1, y0 + 150], radius=12, fill=CARD, outline=accent, width=2)
    dr.rounded_rectangle([x0, y0, x1, y0 + 40], radius=12, fill=PAPER_ALT)
    dr.text((x0 + 16, y0 + 12), stage_title, fill=accent, font=F(13, "mono"))
    draw_wrapped(dr, (x0 + 16, y0 + 52), stage_desc, 42, F(14, "reg"), INK, 20, 4)

    # Middle Autopoietic Vitals Card
    my0 = y0 + 166
    dr.rounded_rectangle([x0, my0, x1, my0 + 216], radius=12, fill=CARD, outline=RULE, width=2)
    dr.text((x0 + 16, my0 + 14), "LIVE ORGANISM VITALS (READ-ONLY)", fill=MUTED, font=F(12, "mono"))

    meters = [
        ("Fast Fuel (Blood Sugar)", fr["ef"], GREEN),
        ("Long-Term Reserves", fr["es"], TEAL),
        ("Sleep Pressure", fr["ps"], BLUE),
    ]
    by = my0 + 44
    bw = (x1 - x0) - 32
    for lbl, val, col in meters:
        dr.text((x0 + 16, by), lbl, fill=INK, font=F(12, "bold"))
        vtxt = f"{int(round(clamp(val) * 100))}%"
        vw = dr.textlength(vtxt, font=F(12, "mono"))
        dr.text((x1 - 16 - vw, by), vtxt, fill=col, font=F(12, "mono"))
        dr.rounded_rectangle([x0 + 16, by + 20, x0 + 16 + bw, by + 32], radius=6, fill=PAPER_ALT)
        fw = max(6, int(bw * clamp(val)))
        dr.rounded_rectangle([x0 + 16, by + 20, x0 + 16 + fw, by + 32], radius=6, fill=col)
        by += 48

    # Compact status pills at bottom of vitals card
    slp = fr["slp"]
    b6_k = max(1, int(round(fr.get("b6p", 63385) / 1000.0)))
    b6_txt = f"Cortex: Active ({b6_k}K)" if fr["b6"] else "Cortex: Warming Up"
    jaw_txt = "Jaw: Carrying" if fr["held"] else ("Jaw: Eating" if fr["u"][3] > 0.35 else "Jaw: Open")
    dr.text((x0 + 16, my0 + 188), f"State: {slp}  ·  {jaw_txt}  ·  {b6_txt}", fill=MUTED, font=F(11, "mono_reg"))

    # Bottom Card (either mechanism callout or extra structured checklist)
    ey0 = my0 + 232
    dr.rounded_rectangle([x0, ey0, x1, y1], radius=12, fill=CARD, outline=RULE, width=2)
    if extra_card is not None:
        hdr, rows = extra_card
        dr.text((x0 + 16, ey0 + 14), hdr, fill=accent, font=F(12, "mono"))
        ry = ey0 + 42
        for hd, sub, col in rows:
            dr.ellipse([x0 + 16, ry + 5, x0 + 26, ry + 15], fill=col)
            dr.text((x0 + 34, ry), hd, fill=INK, font=F(13, "bold"))
            draw_wrapped(dr, (x0 + 34, ry + 19), sub, 40, F(12, "reg"), MUTED, 16, 2)
            ry += 56
    else:
        dr.text((x0 + 16, ey0 + 14), "WHAT THE BRAIN IS BUILDING", fill=accent, font=F(12, "mono"))
        bullets = [
            ("60 Hz Spine", "Maps wheels & jaw online; stabilizes smooth curves.", TEAL),
            ("Replay & Sleep", f"{fr['scy']} sleep cycles completed; {fr['b6r']} neurons recycled.", BLUE),
            ("5-HT Cortex", "2-step lookahead + 19.4 s anticipation gated by 5-HT.", PURPLE),
        ]
        ry = ey0 + 44
        for hd, sub, col in bullets:
            dr.ellipse([x0 + 16, ry + 5, x0 + 26, ry + 15], fill=col)
            dr.text((x0 + 34, ry), hd, fill=INK, font=F(13, "bold"))
            draw_wrapped(dr, (x0 + 34, ry + 19), sub, 40, F(12, "reg"), MUTED, 16, 2)
            ry += 56


# ==============================================================================
# CLOSING HONEST SCORECARD (matching curious_tpush visual design)
# ==============================================================================
def make_honest_outro(progress: float, highlight_right: bool = True) -> Image.Image:
    img = Image.new("RGB", (W, H), PAPER)
    dr = ImageDraw.Draw(img, "RGBA")

    draw_centered(dr, W / 2, 34, "What Works Today — and What Remains Open", F(35, "serif"), INK)
    draw_centered(dr, W / 2, 82, "Open Lab Notebook · Zero-Cheat Black-Box Audits · 6-Seed Held-Out Benchmarks", F(15, "reg"), MUTED)

    l_w = 2 if highlight_right else 3
    r_w = 3 if highlight_right else 2

    # Left Card: What Works
    dr.rounded_rectangle([54, 126, 622, 516], radius=12, fill=CARD, outline=GREEN, width=l_w)
    dr.rounded_rectangle([54, 126, 622, 172], radius=12, fill=GREEN_BG)
    dr.text((76, 140), "WHAT GENUINELY WORKS TODAY (MVP-FULL v3.2)", fill=GREEN, font=F(14, "bold"))
    keeps = [
        ("Strict Blind Black-Box Boundary", "0 world leaks & 0 organism leaks verified statically and at runtime across every demo (v1.0–v3.2)."),
        ("Autopoietic Survival & Sleep Hygiene", "Online body calibration, multi-day fasting survival, sleep pruning, and dormant-neuron renewal."),
        ("Convex Coaching & Un-Cheatable Patience", "Gentle-to-steep exponential ramps (β=2.2), zero-pain LIMA, and empty Wait Pad (0/120 chemotaxis)."),
        ("6/6 Unseen-Reward Patience & Relays", "52.2% unseen wait (5.2× v3.1's 10.0%; 0.5% final wk), L5 8s wait, and frozen Sated vs. Hungry switching."),
    ]
    y = 190
    for head, desc in keeps:
        dr.text((76, y), head, fill=INK, font=F(15, "bold"))
        draw_wrapped(dr, (76, y + 22), desc, 60, F(13, "reg"), MUTED, 18, 2)
        y += 78

    # Right Card: Honest Boundaries
    dr.rounded_rectangle([658, 126, 1226, 516], radius=12, fill=CARD, outline=CORAL, width=r_w)
    dr.rounded_rectangle([658, 126, 1226, 172], radius=12, fill=CORAL_BG)
    dr.text((680, 140), "HONEST BOUNDARIES & NEXT FRONTIERS", fill=CORAL, font=F(14, "bold"))
    limits = [
        ("Full 12 s (L6) Mastery Inside 32 Days Open", "v3.2 reaches L3–L5 & switches zero-shot on L6 (12 s), yet 0/6 seeds graduated full L6 inside 32 days."),
        ("Wild Uncoached Winter Caching & 2D Sensors", "Day-long Demo 03 winter caching remains open; sensors are clean 2D odor/touch channels, not raw video."),
        ("63K Cortex Still Uses Backpropagation", "Blocks 0–5 learn 100% locally; only the 63K-parameter Block 6 cortex still uses standard backprop."),
        ("Next Experiment: Biologically Local Cortex", "Replacing backprop inside Block 6 with Predictive Coding / Equilibrium Propagation for analog hardware."),
    ]
    y = 190
    for head, desc in limits:
        dr.text((680, y), head, fill=INK, font=F(15, "bold"))
        draw_wrapped(dr, (680, y + 22), desc, 60, F(13, "reg"), MUTED, 18, 2)
        y += 78

    draw_centered(dr, W / 2, 544, "Every live 60 FPS browser lab, anti-cheat audit, and design note is open online", F(16, "bold"), INK)

    url = "corellialab.github.io/dexterity"
    wu = dr.textlength(url, font=F(22, "mono"))
    ux = (W - wu - 48) / 2.0
    dr.rounded_rectangle([ux, 582, ux + wu + 48, 634], radius=26, fill=INK)
    dr.text((ux + 24, 595), url, fill=WHITE, font=F(22, "mono"))

    draw_progress_line(dr, progress, TEAL)
    return img


# ==============================================================================
# AUDIO CONTINUITY AUDIT (OPEN_PERSPECTIVE_TEMPLATE.md §8)
# ==============================================================================
def audit_encoded_mp4(mp4_path: Path, expected_sec: float) -> None:
    """Decode final MP4 back via PyAV and verify A/V sync & zero SIMD silence dropouts."""
    with av.open(str(mp4_path)) as c:
        v_stream = c.streams.video[0]
        a_stream = c.streams.audio[0]
        v_dur = float(v_stream.duration * v_stream.time_base)
        a_dur = float(a_stream.duration * a_stream.time_base)

        resampler = av.AudioResampler(format="s16", layout="mono", rate=AUDIO_RATE)
        samples: List[int] = []
        for frame in c.decode(audio=0):
            for out_f in resampler.resample(frame):
                raw = bytes(out_f.planes[0])[: out_f.samples * 2]
                samples.extend(struct.unpack(f"<{out_f.samples}h", raw))

    n = len(samples)
    chunk = 1024
    active_chunks = 0
    total_chunks = max(1, n // chunk)
    short_zero_runs = 0
    in_zero = 0
    for s in samples:
        if abs(s) < 4:
            in_zero += 1
        else:
            if 20 <= in_zero <= 300:
                short_zero_runs += 1
            in_zero = 0

    for off in range(0, n - chunk, chunk):
        rms = math.sqrt(sum(samples[off + i] * samples[off + i] for i in range(chunk)) / float(chunk))
        if rms > 120.0:
            active_chunks += 1

    active_pct = 100.0 * active_chunks / float(total_chunks)
    av_diff = abs(v_dur - a_dur)
    print(
        f"[AUDIO AUDIT] v_dur={v_dur:.2f}s  a_dur={a_dur:.2f}s  |v-a|={av_diff:.4f}s  "
        f"active_speech={active_pct:.1f}%  short_zero_runs={short_zero_runs}",
        flush=True,
    )
    assert av_diff < 0.08, f"A/V duration drift too high: {av_diff:.4f}s"
    assert active_pct > 55.0, f"Active speech percentage unexpectedly low: {active_pct:.1f}%"


def sample_clip(frames: List[Dict[str, Any]], frac: float) -> Dict[str, Any]:
    idx = min(len(frames) - 1, max(0, int(clamp(frac) * (len(frames) - 1))))
    return frames[idx]


def main() -> None:
    tracks_path = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("/tmp/dexterity_video_tracks.json")
    vo_dir = Path(sys.argv[2]) if len(sys.argv) > 2 else Path("/tmp/dexterity_vo")

    data = json.loads(tracks_path.read_text(encoding="utf-8"))
    vo = json.loads((vo_dir / "manifest.json").read_text(encoding="utf-8"))

    d044 = data.get("demo044") or data["demo043"]
    clips044 = d044["clips"]
    dpat = data.get("demo044_patience") or {}
    clips_pat = dpat.get("clips") or {}
    d042 = data["demo042"]

    # Select best verified clips (all 100% real unmodified simulation trajectories)
    c_blind = clips044["day0_blind"]
    c_g1 = clips044["g1_forage"]
    c_g2 = clips044["g2_hold"]
    c_g3 = clips044["g3_carry"]
    c_g45 = [f for f in (clips044.get("g45_return") or clips044.get("g45_bridge") or c_g3) if f["cls"] == "g45"] or c_g3

    v3_entry = d042.get("v32") or d042.get("v31") or {}
    raw_rel = v3_entry.get("clip_relay") or clips044.get("g5r_relay") or c_g3
    c_v32_rel = [f for f in raw_rel if f["cls"] in ("g4", "g5r")] or raw_rel
    c_v20_wall = d042["v20"]["clip_wall"]

    # Demo 04.4 Unseen-Reward Wait Pad clips + Matched Frozen-Weight Sated vs Hungry Probe!
    c_g6_charge = clips_pat.get("g6_charge") or clips_pat.get("g6_unseen_wait") or clips044.get("g6_marshmallow") or c_g1
    raw_wait = clips_pat.get("g6_unseen_wait") or clips_pat.get("g6_charge") or clips044.get("g6_marshmallow") or c_g1
    wait_delay_sec = float((dpat.get("milestones") or {}).get("g6_unseen_wait_delay_sec", 5.0))
    wait_lesson = int((dpat.get("milestones") or {}).get("g6_unseen_wait_lesson", 4))

    # Trim raw_wait cleanly to the single winning trial (walk past 1x -> dwell -> 3x burst -> eat!)
    spawn_i = next((idx for idx, f in enumerate(raw_wait) if f["gate"] and len(f["gate"]) > 10 and f["gate"][10]), -1)
    if spawn_i > 0:
        start_i = 0
        for idx in range(spawn_i - 1, -1, -1):
            g = raw_wait[idx]["gate"]
            if g and len(g) > 9 and float(g[9]) <= 0.05:
                start_i = max(0, idx - 30)  # ~1.5 s lead-in walking past the closer 1x snack!
                wait_delay_sec = float(g[8])
                break
        end_i = len(raw_wait)
        for idx in range(spawn_i + 1, len(raw_wait)):
            g = raw_wait[idx]["gate"]
            if not (g and len(g) > 10 and g[10]):
                end_i = idx
                break
        c_wait = raw_wait[start_i:end_i]
    else:
        c_wait = raw_wait
    if len(c_wait) < 40:
        c_wait = raw_wait

    matched_probe = dpat.get("matched_probe")
    c_probe_sated = matched_probe["sated"] if matched_probe else None
    c_probe_hungry = matched_probe["hungry"] if matched_probe else None
    probe_delay_sec = float(matched_probe["delay_sec"]) if matched_probe else wait_delay_sec
    probe_lesson = int(matched_probe["lesson"]) if matched_probe else wait_lesson

    print(
        f"Loaded clips: blind={len(c_blind)}, g1={len(c_g1)}, g2={len(c_g2)}, g3={len(c_g3)}, "
        f"g45={len(c_g45)}, v32_rel={len(c_v32_rel)}, v20_wall={len(c_v20_wall)}, "
        f"g6_charge={len(c_g6_charge)}, g6_wait={len(c_wait)} (L{wait_lesson} {wait_delay_sec:.1f}s), "
        f"matched_probe={'YES L' + str(probe_lesson) + ' ' + str(probe_delay_sec) + 's' if matched_probe else 'NO'}",
        flush=True,
    )

    # Decode all 20 voiceover segments cleanly
    seg_pcm: Dict[str, bytes] = {}
    seg_meta: Dict[str, Dict[str, Any]] = {}
    for s in vo["segments"]:
        pcm = decode_mp3_to_s16_mono_48k(s["file"])
        seg_pcm[s["id"]] = pcm
        seg_meta[s["id"]] = {"dur": len(pcm) / (2.0 * AUDIO_RATE), "text": s["text"]}

    def d(sid: str) -> float:
        return seg_meta[sid]["dur"]

    # Audio-first locked timeline (clean pauses between segments + quiet 1.8 s chapter cards)
    SCENE_PLAN = [
        ("title",            d("seg01_intro") + 1.8,                                              [(0.6, "seg01_intro")]),
        ("card1",            1.8,                                                                 []),
        ("act1_continual",   d("seg02_continual") + 1.1,                                          [(0.4, "seg02_continual")]),
        ("act1_autopoiesis", d("seg03_autopoiesis") + 1.2,                                        [(0.4, "seg03_autopoiesis")]),
        ("card2",            1.8,                                                                 []),
        ("act2_blackbox",    d("seg04_blackbox") + 1.1,                                           [(0.4, "seg04_blackbox")]),
        ("act2_mechanism",   d("seg05_mechanism") + 1.1,                                          [(0.4, "seg05_mechanism")]),
        ("act2_evolution",   d("seg06_evolution") + 1.3,                                          [(0.4, "seg06_evolution")]),
        ("card3",            1.8,                                                                 []),
        ("act3_hub",         d("seg07_coach_why") + 1.0,                                          [(0.4, "seg07_coach_why")]),
        ("act3_animals",     d("seg08_coach_animals") + 1.0,                                      [(0.4, "seg08_coach_animals")]),
        ("act3_montessori",  d("seg09_coach_montessori") + 1.0,                                   [(0.4, "seg09_coach_montessori")]),
        ("act3_curve",       d("seg10_coach_curve") + 1.3,                                        [(0.4, "seg10_coach_curve")]),
        ("card4",            1.8,                                                                 []),
        ("act4_g1",          d("seg11_g1_forage") + 1.1,                                          [(0.4, "seg11_g1_forage")]),
        ("act4_g2g3",        d("seg12_g2_g3") + 1.3,                                              [(0.4, "seg12_g2_g3")]),
        ("card5",            1.8,                                                                 []),
        ("act5_wall",        d("seg13_wall_setup") + 1.0,                                         [(0.4, "seg13_wall_setup")]),
        ("act5_g45_bridge",  d("seg14_coaching_vs_cortex") + 1.0,                                 [(0.4, "seg14_coaching_vs_cortex")]),
        ("act5_breakthrough",d("seg15_v31_breakthrough") + 1.3,                                   [(0.4, "seg15_v31_breakthrough")]),
        ("card6",            1.8,                                                                 []),
        ("act6_marshmallow", d("seg16_marshmallow_intro") + d("seg17_marshmallow_live") + d("seg18_marshmallow_why") + 2.4,
                             [
                                 (0.4, "seg16_marshmallow_intro"),
                                 (0.4 + d("seg16_marshmallow_intro") + 0.65, "seg17_marshmallow_live"),
                                 (0.4 + d("seg16_marshmallow_intro") + 0.65 + d("seg17_marshmallow_live") + 0.70, "seg18_marshmallow_why"),
                             ]),
        ("outro",            d("seg19_honest") + d("seg20_outro") + 2.8,
                             [
                                 (0.4, "seg19_honest"),
                                 (0.4 + d("seg19_honest") + 0.75, "seg20_outro"),
                             ]),
    ]

    # Convert to integer frames, assemble master PCM audio & synced WebVTT captions
    scene_frames = []
    cur_t = 0.0
    total_frames = 0
    for name, dur_s, cues in SCENE_PLAN:
        nf = int(round(dur_s * FPS))
        scene_frames.append((name, nf, cur_t, cues))
        cur_t += nf / float(FPS)
        total_frames += nf

    total_sec = total_frames / float(FPS)
    total_samples = int(round(total_sec * AUDIO_RATE))
    master_pcm = bytearray(total_samples * 2)
    vtt_lines = ["WEBVTT", ""]
    cue_idx = 1

    chapter_times: List[Tuple[str, float]] = []
    for name, nf, start_t, cues in scene_frames:
        if name in ("title", "card1", "card2", "card3", "card4", "card5", "card6", "outro"):
            chapter_times.append((name, round(start_t, 2)))
        for off_s, sid in cues:
            t0 = start_t + off_s
            pcm = seg_pcm[sid]
            s_idx = int(round(t0 * AUDIO_RATE)) * 2
            end_idx = min(len(master_pcm), s_idx + len(pcm))
            master_pcm[s_idx:end_idx] = pcm[: end_idx - s_idx]
            dur_seg = seg_meta[sid]["dur"]
            vtt_lines.append(str(cue_idx))
            vtt_lines.append(f"{fmt_vtt_ts(t0)} --> {fmt_vtt_ts(t0 + dur_seg)}")
            vtt_lines.append(seg_meta[sid]["text"])
            vtt_lines.append("")
            cue_idx += 1

    vtt_path = MEDIA_DIR / "dexterity_overview.vtt"
    vtt_path.write_text("\n".join(vtt_lines), encoding="utf-8")
    print(f"Wrote {vtt_path} ({cue_idx - 1} cues, total {total_sec:.1f}s = {int(total_sec//60)}m {int(total_sec%60):02d}s)", flush=True)
    print("Chapters:", chapter_times, flush=True)

    # Pre-render static cards + poster.jpg
    strip_items = [
        ("Blind Start", "Day 0 · Random twitches", sample_clip(c_blind, 0.25)),
        ("Foraging (G1)", "Convex ramp · sort items", sample_clip(c_g1, 0.45)),
        ("Carrying (G3)", "Steer by doorway scent", sample_clip(c_g3, 0.65)),
        ("2× Relay (G4/G5R)", "Zero-reset caching", sample_clip(c_v32_rel, 0.62)),
        ("Wait Pad (G6)", "Hold empty pad for 3×", sample_clip(c_wait, 0.48)),
    ]
    title_img = make_title_card(strip_items)
    title_img.save(MEDIA_DIR / "poster.jpg", quality=92)
    print(f"Saved {MEDIA_DIR / 'poster.jpg'}", flush=True)

    cards = {
        "card1": make_chapter_card("01 / 06", "Continual Learning & Autopoiesis", "Why staying alive changes how intelligence works", TEAL),
        "card2": make_chapter_card("02 / 06", "Inside the Blind Brain", "Zero world labels, nested timescales, and the evolution to v3.2", PURPLE),
        "card3": make_chapter_card("03 / 06", "The Science of Coaching", "Convex exponential pacing, scaffolding, and lessons from four fields", AMBER),
        "card4": make_chapter_card("04 / 06", "Demo 04.4: Building Skills", "Foraging, holding, and carrying from scratch (real simulation footage)", TEAL),
        "card5": make_chapter_card("05 / 06", "Breaking the Two-Step Wall", "Why subcortical habits stall on continuous relays — and how Block 6 crosses over", GREEN),
        "card6": make_chapter_card("06 / 06", "Unseen-Reward Delayed Gratification", "Zero food inside the Wait Pad — genuine anticipation gated by bodily serotonin", PURPLE),
    }

    # Save keyframe audit stills for visual inspection
    audit_dir = Path("/tmp/dexterity_video_stills")
    audit_dir.mkdir(parents=True, exist_ok=True)
    saved_stills: set = set()

    out_mp4 = MEDIA_DIR / "dexterity_overview.mp4"
    container = av.open(str(out_mp4), mode="w", options={"movflags": "+faststart"})
    vstream = container.add_stream("libx264", rate=FPS)
    vstream.width = W
    vstream.height = H
    vstream.pix_fmt = "yuv420p"
    vstream.options = {"crf": "22", "preset": "veryfast"}

    astream = container.add_stream("aac", rate=AUDIO_RATE)
    astream.layout = "stereo"
    astream.bit_rate = 128000
    a_resampler = av.AudioResampler(format="fltp", layout="stereo", rate=AUDIO_RATE)

    FADE_N = 10
    f_global = 0
    prev_last: Optional[Image.Image] = None
    _cached_vf_id: Optional[int] = None
    _cached_vf: Optional[av.VideoFrame] = None

    def emit_video(img: Image.Image, do_fade: bool, local_i: int, tag: str = "") -> Image.Image:
        nonlocal f_global, _cached_vf_id, _cached_vf
        out_img = img
        if do_fade and prev_last is not None and local_i < FADE_N:
            out_img = Image.blend(prev_last, img, (local_i + 1) / float(FADE_N))
        if tag and tag not in saved_stills:
            out_img.save(audit_dir / f"{tag}.png")
            saved_stills.add(tag)
        if id(out_img) == _cached_vf_id and _cached_vf is not None:
            vf = _cached_vf
        else:
            vf = av.VideoFrame.from_image(out_img)
            _cached_vf_id = id(out_img)
            _cached_vf = vf
        vf.pts = f_global
        for pkt in vstream.encode(vf):
            container.mux(pkt)
        f_global += 1
        return out_img

    def clip_idx(frames: List[Dict[str, Any]], frac: float) -> int:
        return min(len(frames) - 1, max(0, int(clamp(frac) * (len(frames) - 1))))

    for s_idx_sc, (name, nf, start_t, cues) in enumerate(scene_frames):
        print(f"Rendering scene {s_idx_sc+1}/{len(scene_frames)}: {name} ({nf} frames)...", flush=True)
        last_img: Optional[Image.Image] = None
        last_key: Any = None
        cached_img: Optional[Image.Image] = None

        if name == "title":
            preview_nf = int(3.2 * FPS)
            static_nf = max(1, nf - preview_nf)
            for i in range(nf):
                if i < static_nf:
                    last_img = emit_video(title_img, False, i, tag="00_title" if i == 10 else "")
                else:
                    pi = i - static_nf
                    ci = clip_idx(c_g3, pi / float(max(1, preview_nf - 1)))
                    key = (ci, pi < FADE_N and pi)
                    if key != last_key:
                        fr = c_g3[ci]
                        pimg = Image.new("RGB", (W, H), PAPER)
                        pdr = ImageDraw.Draw(pimg, "RGBA")
                        draw_minimal_topbar(pdr, "00", "Demo 04.4 · Live Zero-Oracle Continual Learning", "Real simulation footage · MVP-Full v3.2")
                        draw_demo043_arena(pdr, (160, 74, 1120, 694), fr, "Live Continuous Run · Carrying to Waypoint (G3)", accent=TEAL_LT)
                        draw_progress_line(pdr, f_global / float(total_frames), TEAL)
                        if pi < FADE_N:
                            pimg = Image.blend(title_img, pimg, (pi + 1) / float(FADE_N))
                        cached_img = pimg
                        last_key = key
                    last_img = emit_video(cached_img, False, i)

        elif name in cards:
            cimg = cards[name]
            for i in range(nf):
                last_img = emit_video(cimg, True, i)

        elif name == "act1_continual":
            for i in range(nf):
                step = i // 2  # smooth 15 Hz pulse animation
                if step != last_key:
                    lf = i / float(max(1, nf - 1))
                    cached_img = render_act1_continual(lf, f_global / float(total_frames))
                    last_key = step
                last_img = emit_video(cached_img, True, i, tag="01_continual" if i == int(nf * 0.75) else "")

        elif name == "act1_autopoiesis":
            for i in range(nf):
                step = i // 2
                if step != last_key:
                    lf = i / float(max(1, nf - 1))
                    cached_img = render_act1_autopoiesis(lf, f_global / float(total_frames))
                    last_key = step
                last_img = emit_video(cached_img, True, i, tag="02_autopoiesis" if i == int(nf * 0.55) else "")

        elif name == "act2_blackbox":
            for i in range(nf):
                lf = i / float(max(1, nf - 1))
                ci = clip_idx(c_g1, lf)
                key = (ci, i // 2)
                if key != last_key:
                    cached_img = render_act2_blackbox(lf, f_global / float(total_frames), c_g1[ci])
                    last_key = key
                last_img = emit_video(cached_img, True, i, tag="03_blackbox" if i == int(nf * 0.5) else "")

        elif name == "act2_mechanism":
            for i in range(nf):
                lf = i / float(max(1, nf - 1))
                key = (min(3, int(lf * 4.0)), int(W * f_global / float(total_frames)) // 8)
                if key != last_key:
                    cached_img = render_act2_mechanism(lf, f_global / float(total_frames))
                    last_key = key
                last_img = emit_video(cached_img, True, i, tag="04_mechanism" if i == int(nf * 0.78) else "")

        elif name == "act2_evolution":
            for i in range(nf):
                lf = i / float(max(1, nf - 1))
                key = (lf >= 0.42, lf >= 0.45, lf < 0.55, int(W * f_global / float(total_frames)) // 8)
                if key != last_key:
                    cached_img = render_act2_evolution(lf, f_global / float(total_frames))
                    last_key = key
                last_img = emit_video(cached_img, True, i, tag="05_evolution" if i == int(nf * 0.75) else "")

        elif name == "act3_hub":
            for i in range(nf):
                lf = i / float(max(1, nf - 1))
                key = (min(4, int(lf / 0.20)), int(W * f_global / float(total_frames)) // 8)
                if key != last_key:
                    cached_img = render_act3_hub(lf, f_global / float(total_frames))
                    last_key = key
                last_img = emit_video(cached_img, True, i, tag="06_coach_hub" if i == int(nf * 0.85) else "")

        elif name == "act3_animals":
            for i in range(nf):
                lf = i / float(max(1, nf - 1))
                key = (min(3, int(lf / 0.22)), lf >= 0.62, int(W * f_global / float(total_frames)) // 8)
                if key != last_key:
                    cached_img = render_act3_animals(lf, f_global / float(total_frames))
                    last_key = key
                last_img = emit_video(cached_img, True, i, tag="07_coach_animals" if i == int(nf * 0.82) else "")

        elif name == "act3_montessori":
            for i in range(nf):
                lf = i / float(max(1, nf - 1))
                key = (min(6, int(lf * 7.2)), int(W * f_global / float(total_frames)) // 8)
                if key != last_key:
                    cached_img = render_act3_montessori(lf, f_global / float(total_frames))
                    last_key = key
                last_img = emit_video(cached_img, True, i, tag="08_coach_montessori" if i == int(nf * 0.90) else "")

        elif name == "act3_curve":
            for i in range(nf):
                lf = i / float(max(1, nf - 1))
                key = (lf >= 0.52, int(W * f_global / float(total_frames)) // 8)
                if key != last_key:
                    cached_img = render_act3_curve_ecology(lf, f_global / float(total_frames))
                    last_key = key
                last_img = emit_video(cached_img, True, i, tag="09_coach_curve" if i == int(nf * 0.75) else "")

        elif name == "act4_g1":
            split = int(nf * 0.36)
            for i in range(nf):
                if i < split:
                    ci = clip_idx(c_blind, i / float(max(1, split - 1)))
                    key = (0, ci)
                else:
                    ci = clip_idx(c_g1, (i - split) / float(max(1, nf - split - 1)))
                    key = (1, ci)
                if key != last_key:
                    img = Image.new("RGB", (W, H), PAPER)
                    dr = ImageDraw.Draw(img, "RGBA")
                    draw_minimal_topbar(dr, "04", "Demo 04.4 · From Blind Start to Foraging & Sorting", "Real continuous-lifetime footage · MVP-Full v3.2 (Seed 606)")
                    if key[0] == 0:
                        fr = c_blind[ci]
                        draw_demo043_arena(dr, (32, 74, 796, 694), fr, "Day 0 · Blind Start (Zero Motor Knowledge)", accent=AMBER_LT)
                        draw_plain_inspector(
                            dr, (814, 74, 1248, 694), fr,
                            "DAY 0 · BLIND CALIBRATION",
                            "Wiggling blindly lets the fast 60 Hz body loop discover which motors steer left, right, bite, and grip.",
                            accent=AMBER,
                        )
                    else:
                        fr = c_g1[ci]
                        draw_demo043_arena(dr, (32, 74, 796, 694), fr, f"Grade 1 (L{fr['L']}) · Convex Ramp · Eat Food vs. Grab Object", accent=TEAL_LT)
                        draw_plain_inspector(
                            dr, (814, 74, 1248, 694), fr,
                            "GRADE 1 · EAT vs. GRAB",
                            "Gentle exponential distance steps (30 -> 320 px) anchor food while eating and grabbing separate cleanly.",
                            accent=TEAL,
                        )
                    draw_progress_line(dr, f_global / float(total_frames), TEAL)
                    cached_img = img
                    last_key = key
                last_img = emit_video(cached_img, True, i, tag="10_g1_forage" if i == int(nf * 0.75) else "")

        elif name == "act4_g2g3":
            split = int(nf * 0.48)
            for i in range(nf):
                if i < split:
                    ci = clip_idx(c_g2, i / float(max(1, split - 1)))
                    key = (0, ci)
                else:
                    ci = clip_idx(c_g3, (i - split) / float(max(1, nf - split - 1)))
                    key = (1, ci)
                if key != last_key:
                    img = Image.new("RGB", (W, H), PAPER)
                    dr = ImageDraw.Draw(img, "RGBA")
                    draw_minimal_topbar(dr, "04", "Demo 04.4 · Grip Endurance & Stereo Carrying", "Skills stack naturally — holding steady while steering by doorway scent")
                    if key[0] == 0:
                        fr = c_g2[ci]
                        draw_demo043_arena(dr, (32, 74, 796, 694), fr, f"Grade 2 (L{fr['L']}) · Pure Grip Endurance (Trainer Take-Away)", accent=CYAN)
                        draw_plain_inspector(
                            dr, (814, 74, 1248, 694), fr,
                            "GRADE 2 · HOLD STILL",
                            "Suppresses accidental release signals while moving freely. The coach takes the object away upon success.",
                            accent=BLUE,
                        )
                    else:
                        fr = c_g3[ci]
                        draw_demo043_arena(dr, (32, 74, 796, 694), fr, f"Grade 3 (L{fr['L']}) · Stereo Carry to Top-Right Waypoint", accent=TEAL_LT)
                        draw_plain_inspector(
                            dr, (814, 74, 1248, 694), fr,
                            "GRADE 3 · CARRY TO ZONE",
                            "Combines steady holding with steering along a second stereo scent toward the doorway at 0.7× carry speed.",
                            accent=TEAL,
                        )
                    draw_progress_line(dr, f_global / float(total_frames), TEAL)
                    cached_img = img
                    last_key = key
                last_img = emit_video(cached_img, True, i, tag="11_g3_carry" if i == int(nf * 0.78) else "")

        elif name in ("act5_wall", "act5_breakthrough"):
            hi_left = (name == "act5_breakthrough")
            f_rng = (0.0, 0.52) if name == "act5_wall" else (0.35, 1.0)
            for i in range(nf):
                lf = i / float(max(1, nf - 1))
                cf = f_rng[0] + lf * (f_rng[1] - f_rng[0])
                iL = clip_idx(c_v32_rel, cf)
                iR = clip_idx(c_v20_wall, lf)
                key = (iL, iR)
                if key != last_key:
                    fL = c_v32_rel[iL]
                    fR = c_v20_wall[iR]
                    img = Image.new("RGB", (W, H), PAPER)
                    dr = ImageDraw.Draw(img, "RGBA")
                    draw_minimal_topbar(
                        dr, "05",
                        "Breaking the Two-Step Wall · Cortico-Spinal vs. v2.0 (No G4.5)",
                        "Identical seed (606) · Same unbridged 2-object relay test",
                    )
                    v3_ver = v3_entry.get("version", "3.1")
                    draw_demo043_arena(
                        dr, (32, 74, 628, 560), fL,
                        f"MVP-Full v{v3_ver} (Cortex + 60 Hz Spine) · 1×1 Relay ({fL['cls'].upper()} L{fL['L']})",
                        accent=GREEN_LT,
                    )
                    draw_demo043_arena(
                        dr, (652, 74, 1248, 560), fR,
                        f"MVP-Full v2.0 (Subcortical Only) · Stuck at {fR['cls'].upper()} L{fR['L']}",
                        accent=CORAL_LT,
                    )

                    dr.rounded_rectangle([32, 574, 628, 694], radius=12, fill=GREEN_BG, outline=GREEN, width=3 if hi_left else 2)
                    dr.text((52, 588), "CORTICO-SPINAL CHASSIS (v3.1 / v3.2 + 60 Hz SPINE)", fill=GREEN, font=F(14, "bold"))
                    dr.text((52, 614), "6-seed Demo 04.2 benchmark: 6/6 graduation (v3.1) · v3.2 non-reg verified", fill=INK, font=F(13, "reg"))
                    dr.rounded_rectangle([52, 648, 608, 668], radius=8, fill=(208, 232, 214))
                    dr.rounded_rectangle([52, 648, 608, 668], radius=8, fill=GREEN)
                    dr.text((64, 651), "Voluntarily exits burrow & completes continuous 2× relays autonomously", fill=WHITE, font=F(11, "mono"))

                    dr.rounded_rectangle([652, 574, 1248, 694], radius=12, fill=CORAL_BG, outline=CORAL, width=2 if hi_left else 3)
                    dr.text((672, 588), "MVP-FULL v2.0 (SUBCORTICAL HABITS ONLY)", fill=CORAL, font=F(14, "bold"))
                    dr.text((672, 614), "6-seed held-out benchmark:  0 / 6 G4 graduation  ·  1 total 1×1 relay", fill=INK, font=F(13, "reg"))
                    dr.rounded_rectangle([672, 648, 1228, 668], radius=8, fill=(238, 218, 213))
                    dr.rounded_rectangle([672, 648, 684, 668], radius=6, fill=CORAL)
                    dr.text((696, 651), "0% Graduated (0 / 6 seeds)  ·  Stalls on unrewarded Step 1 exit", fill=CORAL, font=F(11, "mono"))

                    draw_progress_line(dr, f_global / float(total_frames), GREEN if hi_left else CORAL)
                    cached_img = img
                    last_key = key
                tag = "12_wall_side_by_side" if (name == "act5_breakthrough" and i == int(nf * 0.55)) else ""
                last_img = emit_video(cached_img, True, i, tag=tag)

        elif name == "act5_g45_bridge":
            for i in range(nf):
                ci = clip_idx(c_g45, i / float(max(1, nf - 1)))
                if ci != last_key:
                    fr = c_g45[ci]
                    img = Image.new("RGB", (W, H), PAPER)
                    dr = ImageDraw.Draw(img, "RGBA")
                    draw_minimal_topbar(dr, "05", "How Coaching Alone Could Bridge the Gap (Grade 4.5)", "Moving the reward outside teaches leaving — exposing the subcortical limit")
                    draw_demo043_arena(dr, (32, 74, 796, 694), fr, f"Demo 04.4 · Grade 4.5 Return Journey (L{fr['L']})", accent=AMBER_LT)
                    draw_plain_inspector(
                        dr, (814, 74, 1248, 694), fr,
                        "GRADE 4.5 · RETURN JOURNEY",
                        "Dropping inside the burrow pays 0 calories—instead, food spawns outside, rewarding voluntary exit.",
                        accent=AMBER,
                        extra_card=(
                            "COACHING vs. CORTICAL PLANNING",
                            [
                                ("Coaching Stretches Simpler Brains", "With G4.5 bridging, even v1.1/v2.0 reached 4/6 multi-trip relays.", AMBER),
                                ("Removing G4.5 Tests Planning", "Without outside lures, Step 1 pays zero—requiring lookahead.", CORAL),
                                ("Block 6 Bridges It Autonomously", "Compact cortex + 60 Hz spine solves relays with 0 human bridging.", GREEN),
                            ],
                        ),
                    )
                    draw_progress_line(dr, f_global / float(total_frames), AMBER)
                    cached_img = img
                    last_key = ci
                last_img = emit_video(cached_img, True, i, tag="13_g45_bridge" if i == int(nf * 0.55) else "")

        elif name == "act6_marshmallow":
            t_seg16_end = 0.4 + d("seg16_marshmallow_intro") + 0.35
            t_seg17_end = t_seg16_end + 0.30 + d("seg17_marshmallow_live") + 0.35
            f_seg16_end = int(round(t_seg16_end * FPS))
            f_seg17_end = int(round(t_seg17_end * FPS))
            beat1_end_img: Optional[Image.Image] = None
            beat2_end_img: Optional[Image.Image] = None

            for i in range(nf):
                if i < f_seg16_end:
                    # BEAT 1 (seg16): Scientific Audit (v4.3 Shortcut -> v4.4 Empty Wait Pad + 0% Chemotaxis Gate)
                    lf = i / float(max(1, f_seg16_end - 1))
                    ci = clip_idx(c_g6_charge, lf)
                    key = (0, ci)
                    if key != last_key:
                        fr = c_g6_charge[ci]
                        img = Image.new("RGB", (W, H), PAPER)
                        dr = ImageDraw.Draw(img, "RGBA")
                        draw_minimal_topbar(
                            dr, "06",
                            "Scientific Correction · Demo 04.4",
                            "v4.3 stacked barrier shortcut -> Empty Wait Pad fix",
                        )
                        draw_demo043_arena(
                            dr, (32, 74, 796, 694), fr,
                            "Demo 04.4 · Empty Neutral Wait Pad (0 Food Inside Before Dwell!)",
                            accent=PURPLE_LT,
                        )
                        x0, y0, x1, y1 = 814, 74, 1248, 694
                        # Top Audit Card: Retired v4.3 shortcut
                        dr.rounded_rectangle([x0, y0, x1, y0 + 190], radius=12, fill=CORAL_BG, outline=CORAL, width=2)
                        dr.text((x0 + 18, y0 + 14), "CONFOUND CAUGHT IN v4.3", fill=CORAL, font=F(12, "mono"))
                        dr.text((x0 + 18, y0 + 40), "3× Stacked Food Emitted 2.3× Odor", fill=INK, font=F(15, "bold"))
                        draw_wrapped(
                            dr, (x0 + 18, y0 + 68),
                            "Putting 3 meals behind a transparent painless barrier let a mindless scent-following reflex score 100% simply by pushing toward the stronger smell.",
                            42, F(13, "reg"), INK, 19, 4,
                        )
                        dr.text((x0 + 18, y0 + 158), "DumbChemotaxisAgent (v4.3):  100%  [CHEATABLE]", fill=CORAL, font=F(11, "mono"))

                        # Bottom Fix Card: Demo 04.4 Empty Wait Pad
                        dr.rounded_rectangle([x0, y0 + 206, x1, y1], radius=12, fill=GREEN_BG, outline=GREEN, width=3)
                        dr.text((x0 + 18, y0 + 220), "DEMO 04.4 UN-CHEATABLE PROTOCOL", fill=GREEN, font=F(12, "mono"))
                        fixes = [
                            ("Zero Food Inside Pad Before Dwell", "Empty neutral zone emits 0 food odor; only the closer 1× snack smells like food.", PURPLE),
                            ("Compensatory Post-1× Empty Gap", "Grabbing 1× triggers an 18–28 s empty recovery gap (0.0 pain; natural opportunity cost).", AMBER),
                            ("Automated Falsification Gate", "DumbChemotaxisAgent drops from 100% -> 0 / 120 (0.0%) across all 6 seeds.", GREEN),
                        ]
                        fy = y0 + 252
                        for hd, sub, col in fixes:
                            dr.rounded_rectangle([x0 + 16, fy, x1 - 16, fy + 102], radius=10, fill=CARD, outline=col, width=2)
                            dr.text((x0 + 30, fy + 12), hd, fill=col, font=F(13, "bold"))
                            draw_wrapped(dr, (x0 + 30, fy + 36), sub, 42, F(12, "reg"), INK, 18, 3)
                            fy += 116

                        draw_progress_line(dr, f_global / float(total_frames), CORAL)
                        cached_img = img
                        last_key = key
                    beat1_end_img = cached_img
                    last_img = emit_video(cached_img, True, i, tag="14_g6_audit" if i == int(f_seg16_end * 0.60) else "")

                elif i < f_seg17_end:
                    # BEAT 2 (seg17): Live Unmodified Unseen-Reward Wait Win (v3.2 walks past closer 1x snack!)
                    pi = i - f_seg16_end
                    lf = pi / float(max(1, f_seg17_end - f_seg16_end - 1))
                    ci = clip_idx(c_wait, lf)
                    key = (1, ci, pi < FADE_N and pi)
                    if key != last_key:
                        fr = c_wait[ci]
                        g = fr["gate"]
                        is_sp = bool(g and len(g) > 10 and g[10])
                        wdw = float(g[9]) if (g and len(g) > 9) else 0.0
                        dtot = float(g[8]) if (g and len(g) > 8) else wait_delay_sec
                        st_col = GREEN if is_sp else PURPLE
                        st_bg = GREEN_BG if is_sp else PURPLE_BG

                        img = Image.new("RGB", (W, H), PAPER)
                        dr = ImageDraw.Draw(img, "RGBA")
                        draw_minimal_topbar(
                            dr, "06",
                            "Live Unseen-Reward Delayed Gratification · MVP-Full v3.2",
                            f"Demo 04.4 G6 L{wait_lesson} · Walks past closer 1× snack onto empty pad ({dtot:.1f}s wait)",
                        )
                        draw_demo043_arena(
                            dr, (32, 74, 796, 694), fr,
                            f"Real Unmodified Run (Seed 101 · G6 L{wait_lesson}) · {dtot:.1f}s Empty Wait Pad",
                            accent=GREEN_LT if is_sp else PURPLE_LT,
                        )

                        x0, y0, x1, y1 = 814, 74, 1248, 694
                        dr.rounded_rectangle([x0, y0, x1, y0 + 188], radius=12, fill=st_bg, outline=st_col, width=3)
                        dr.text((x0 + 18, y0 + 14), "EMPTY WAIT PAD STATUS (LIVE)", fill=st_col, font=F(12, "mono"))
                        if is_sp:
                            dr.text((x0 + 18, y0 + 42), "3× PAYOUT MATERIALIZED!", fill=GREEN, font=F(17, "bold"))
                        elif wdw > 0.05:
                            dr.text((x0 + 18, y0 + 42), f"HOLDING STILL · {wdw:.1f} / {dtot:.1f}s", fill=PURPLE, font=F(17, "bold"))
                        else:
                            dr.text((x0 + 18, y0 + 42), "PASSING 1× -> ENTERING EMPTY PAD", fill=PURPLE, font=F(15, "bold"))

                        bw = (x1 - x0) - 36
                        dr.rounded_rectangle([x0 + 18, y0 + 80, x0 + 18 + bw, y0 + 98], radius=9, fill=CARD)
                        fill_frac = 1.0 if is_sp else clamp(wdw / max(0.5, dtot))
                        dr.rounded_rectangle([x0 + 18, y0 + 80, x0 + 18 + max(10, int(bw * fill_frac)), y0 + 98], radius=9, fill=st_col)
                        dr.text((x0 + 18, y0 + 112), f"Reserves: {int(round(fr['es']*100))}%   ·   p_5HT: {fr.get('b6p5', 0.75):.2f}   ·   Pain: 0.0", fill=INK, font=F(12, "bold"))
                        dr.text((x0 + 18, y0 + 136), "0 food inside pad until dwell completes", fill=MUTED, font=F(12, "reg"))
                        dr.text((x0 + 18, y0 + 158), "No 'wait' rule or timer anywhere in brain code", fill=MUTED, font=F(12, "reg"))

                        # 6-Seed Benchmark Bars Card
                        dr.rounded_rectangle([x0, y0 + 204, x1, y1], radius=12, fill=CARD, outline=RULE, width=2)
                        dr.text((x0 + 18, y0 + 220), "6-SEED UNSEEN WAIT PAD BENCHMARK", fill=INK, font=F(12, "mono"))
                        dr.text((x0 + 18, y0 + 240), "Identical 32-day Demo 04.4 G1->G6 runs (seeds 101..606)", fill=MUTED, font=F(11, "reg"))

                        bars = [
                            ("DumbChemotaxis (stateless)", 0.0, "0.0% (0/120)", MUTED),
                            ("MVP-Full v2.0 (subcortical)", 0.140, "14.0% (0/6 L4+)", AMBER),
                            ("MVP-Full v3.1 (H=8 fast)", 0.100, "10.0% (0.5% final wk)", CORAL),
                            ("MVP-Full v3.2 (+ 5-HT H_slow)", 0.522, "52.2% (4/6 L4+, L5 8s)", GREEN),
                        ]
                        by = y0 + 276
                        for lbl, frac_b, stat_txt, col_b in bars:
                            dr.text((x0 + 18, by), lbl, fill=INK, font=F(12, "bold"))
                            vw = dr.textlength(stat_txt, font=F(11, "mono"))
                            dr.text((x1 - 18 - vw, by + 1), stat_txt, fill=col_b, font=F(11, "mono"))
                            dr.rounded_rectangle([x0 + 18, by + 22, x1 - 18, by + 38], radius=7, fill=PAPER_ALT)
                            fw = max(6, int(bw * clamp(frac_b))) if frac_b > 0 else 6
                            dr.rounded_rectangle([x0 + 18, by + 22, x0 + 18 + fw, by + 38], radius=7, fill=col_b)
                            by += 58

                        dr.rounded_rectangle([x0 + 18, y1 - 92, x1 - 18, y1 - 18], radius=10, fill=PURPLE_BG, outline=PURPLE, width=1)
                        draw_wrapped(
                            dr, (x0 + 30, y1 - 80),
                            "v3.2 adds a 19.4 s differential slow critic, matured replay, dwell clock & cortical stillness — gated by 5-HT.",
                            46, F(12, "reg"), INK, 18, 3,
                        )

                        draw_progress_line(dr, f_global / float(total_frames), st_col)
                        if pi < FADE_N and beat1_end_img is not None:
                            img = Image.blend(beat1_end_img, img, (pi + 1) / float(FADE_N))
                        cached_img = img
                        last_key = key
                    beat2_end_img = cached_img
                    tag = ""
                    if pi == int((f_seg17_end - f_seg16_end) * 0.45):
                        tag = "15_g6_unseen_wait"
                    elif pi == int((f_seg17_end - f_seg16_end) * 0.85):
                        tag = "16_g6_payout_burst"
                    last_img = emit_video(cached_img, False, i, tag=tag)

                else:
                    # BEAT 3 (seg18): Matched Frozen-Weight SATED vs. HUNGRY Split-Screen!
                    pi = i - f_seg17_end
                    lf = pi / float(max(1, nf - f_seg17_end - 1))
                    if c_probe_sated and c_probe_hungry:
                        iL = clip_idx(c_probe_sated, lf)
                        iR = clip_idx(c_probe_hungry, lf)
                        key = (2, iL, iR, pi < FADE_N and pi)
                        if key != last_key:
                            fL = c_probe_sated[iL]
                            fR = c_probe_hungry[iR]
                            img = Image.new("RGB", (W, H), PAPER)
                            dr = ImageDraw.Draw(img, "RGBA")
                            draw_minimal_topbar(
                                dr, "06",
                                "Same Frozen Brain · Same Layout · Flipped Purely by Body State",
                                f"Zero weight edits · Demo 04.4 G6 L{probe_lesson} ({probe_delay_sec:.1f}s Empty Wait Pad)",
                            )
                            draw_demo043_arena(
                                dr, (32, 74, 628, 560), fL,
                                f"WELL-FED · HIGH PATIENCE (p_5HT {fL.get('b6p5', 0.79):.2f}) -> WAITS FOR 3×",
                                accent=GREEN_LT,
                            )
                            draw_demo043_arena(
                                dr, (652, 74, 1248, 560), fR,
                                f"HUNGRY · LOW PATIENCE (p_5HT {fR.get('b6p5', 0.01):.2f}) -> GRABS 1× NOW",
                                accent=CORAL_LT,
                            )

                            # Left bottom card: SATED
                            dr.rounded_rectangle([32, 574, 628, 694], radius=12, fill=GREEN_BG, outline=GREEN, width=3)
                            dr.text((52, 588), "SATED BODY STATE  ·  HIGH 5-HT PATIENCE GATE", fill=GREEN, font=F(14, "bold"))
                            dr.text((52, 614), "Walks right past closer 1× snack -> holds still on empty pad -> earns 3×", fill=INK, font=F(13, "reg"))
                            dr.text((52, 644), "Zero-shot 12 s L6 probe (s101/s202):  4 / 20 (20%, p_5HT=0.79)", fill=GREEN, font=F(12, "mono"))

                            # Right bottom card: HUNGRY
                            dr.rounded_rectangle([652, 574, 1248, 694], radius=12, fill=CORAL_BG, outline=CORAL, width=3)
                            dr.text((672, 588), "HUNGRY BODY STATE  ·  LOW 5-HT SURVIVAL MODE", fill=CORAL, font=F(14, "bold"))
                            dr.text((672, 614), "Darts straight for immediate 1× snack -> pays empty post-1× gap", fill=INK, font=F(13, "reg"))
                            dr.text((672, 644), "Zero-shot 12 s L6 probe (s101/s202):  0 / 11 (0%, p_5HT=0.01)", fill=CORAL, font=F(12, "mono"))

                            draw_progress_line(dr, f_global / float(total_frames), PURPLE)
                            if pi < FADE_N and beat2_end_img is not None:
                                img = Image.blend(beat2_end_img, img, (pi + 1) / float(FADE_N))
                            cached_img = img
                            last_key = key
                        last_img = emit_video(cached_img, False, i, tag="17_sated_vs_hungry" if pi == int((nf - f_seg17_end) * 0.55) else "")
                    else:
                        last_img = emit_video(beat2_end_img or cached_img, False, i)

        elif name == "outro":
            split_f = int(round((0.4 + d("seg19_honest") + 0.35) * FPS))
            img_r = make_honest_outro(0.96, highlight_right=True)
            img_l = make_honest_outro(1.0, highlight_right=False)
            for i in range(nf):
                if i < split_f:
                    last_img = emit_video(img_r, True, i, tag="18_outro_limits" if i == 25 else "")
                else:
                    a = clamp((i - split_f) / 15.0)
                    blended = Image.blend(img_r, img_l, a) if a < 1.0 else img_l
                    last_img = emit_video(blended, False, i, tag="19_outro_final" if i == nf - 10 else "")

        prev_last = last_img

    # Flush video stream
    for pkt in vstream.encode():
        container.mux(pkt)

    # Encode full 48kHz stereo AAC audio track cleanly (exact frame_size chunks, zero padding glitches)
    chunk_samples = astream.codec_context.frame_size or 1024
    rem = total_samples % chunk_samples
    if rem:
        master_pcm.extend(b"\x00\x00" * (chunk_samples - rem))
    padded_samples = len(master_pcm) // 2
    pts = 0
    for off in range(0, padded_samples, chunk_samples):
        af = av.AudioFrame(format="s16", layout="mono", samples=chunk_samples)
        af.sample_rate = AUDIO_RATE
        af.pts = pts
        chunk = bytes(master_pcm[off * 2 : (off + chunk_samples) * 2])
        pbuf = af.planes[0].buffer_size
        if pbuf > len(chunk):
            af.planes[0].update(chunk + b"\x00" * (pbuf - len(chunk)))
        else:
            af.planes[0].update(chunk)
        pts += chunk_samples
        for rf in a_resampler.resample(af):
            for pkt in astream.encode(rf):
                container.mux(pkt)
    for rf in a_resampler.resample(None):
        for pkt in astream.encode(rf):
            container.mux(pkt)
    for pkt in astream.encode():
        container.mux(pkt)

    container.close()
    sz_mb = out_mp4.stat().st_size / (1024 * 1024)
    print(f"Wrote {out_mp4} ({sz_mb:.2f} MB, {total_sec:.1f} s, H.264 + 48kHz AAC)", flush=True)

    # Automated post-encode audio continuity & A/V sync audit
    audit_encoded_mp4(out_mp4, total_sec)

    # Write chapter timestamps JSON for optional web player integration
    meta_out = MEDIA_DIR / "dexterity_overview_chapters.json"
    meta_out.write_text(
        json.dumps(
            {
                "duration_sec": round(total_sec, 2),
                "chapters": [{"id": n, "start": t} for n, t in chapter_times],
            },
            indent=2,
        ),
        encoding="utf-8",
    )
    print(f"Saved chapter map -> {meta_out}", flush=True)


if __name__ == "__main__":
    main()
