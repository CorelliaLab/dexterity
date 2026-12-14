#!/usr/bin/env python3
"""
Render the calm, serene 2–3 minute layperson overview video ("Learning to Live Online — Short Overview"):
  - media/dexterity_short.mp4          (1280x720 @ 30 FPS H.264 + 48kHz AAC stereo, +faststart)
  - media/dexterity_short.vtt          (Synced WebVTT English closed captions)
  - media/poster_short.jpg             (Minimalist title-card thumbnail)
  - media/dexterity_short_chapters.json

Designed in the relaxed, motion-first DisneyResearchHub style:
  - Wide, uncluttered live simulation canvas carrying ~85% of the runtime
  - Silky 0.5 s (15-frame) dissolves between scenes
  - Zero bullet walls or technical jargon — minimal quiet pills & gentle cues
  - Strict PyAV clean-audio guardrails + post-encode continuity audit
"""
from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

import av
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(Path(__file__).resolve().parent))

from render_video import (
    AMBER,
    AMBER_BG,
    AMBER_LT,
    AUDIO_RATE,
    BLUE,
    BLUE_BG,
    BORDER,
    CARD,
    CORAL,
    CORAL_BG,
    CORAL_LT,
    CYAN,
    F,
    FAINT,
    FPS,
    GREEN,
    GREEN_BG,
    GREEN_LT,
    H,
    INK,
    MEDIA_DIR,
    MUTED,
    PAPER,
    PAPER_ALT,
    PURPLE,
    PURPLE_BG,
    PURPLE_LT,
    RULE,
    SLATE,
    TEAL,
    TEAL_BG,
    TEAL_LT,
    W,
    WHITE,
    audit_encoded_mp4,
    clamp,
    decode_mp3_to_s16_mono_48k,
    draw_centered,
    draw_demo043_arena,
    draw_progress_line,
    fmt_vtt_ts,
)


def clip_idx(frames: List[Dict[str, Any]], frac: float) -> int:
    return min(len(frames) - 1, max(0, int(clamp(frac) * (len(frames) - 1))))


def draw_quiet_topbar(dr: ImageDraw.ImageDraw, title: str, right_pill: str = "", pill_col: Tuple[int, int, int] = TEAL) -> None:
    dr.rectangle([0, 0, W, 58], fill=PAPER)
    dr.line([(0, 58), (W, 58)], fill=RULE, width=1)
    dr.text((44, 16), title, fill=INK, font=F(21, "serif"))
    if right_pill:
        tw = dr.textlength(right_pill, font=F(12, "mono")) + 24
        px0 = W - 44 - tw
        dr.rounded_rectangle([px0, 16, W - 44, 42], radius=13, fill=CARD, outline=pill_col, width=2)
        dr.text((px0 + 12, 22), right_pill, fill=pill_col, font=F(12, "mono"))


def draw_bottom_pills(
    dr: ImageDraw.ImageDraw,
    items: List[Tuple[str, Tuple[int, int, int], Tuple[int, int, int]]],
    active_idx: int,
    y0: int = 642,
) -> None:
    """Draw 2–3 calm, airy rounded pills centered along the bottom margin."""
    gap = 16
    widths = [dr.textlength(lbl, font=F(13, "bold")) + 36 for lbl, _, _ in items]
    tot = sum(widths) + gap * (len(items) - 1)
    x = (W - tot) / 2.0
    for idx, ((lbl, col, bg), pw) in enumerate(zip(items, widths)):
        is_hi = idx <= active_idx
        is_cur = idx == active_idx
        dr.rounded_rectangle(
            [x, y0, x + pw, y0 + 38],
            radius=19,
            fill=bg if is_hi else CARD,
            outline=col if is_hi else RULE,
            width=3 if is_cur else (2 if is_hi else 1),
        )
        dr.text((x + 18, y0 + 10), lbl, fill=col if is_hi else FAINT, font=F(13, "bold"))
        x += pw + gap


def make_calm_title_card(preview_fr: Dict[str, Any]) -> Image.Image:
    """Minimalist, relaxing DisneyResearchHub-style title card with one quiet live preview."""
    img = Image.new("RGB", (W, H), PAPER)
    dr = ImageDraw.Draw(img, "RGBA")

    dr.rounded_rectangle([(W - 48) // 2, 54, (W + 48) // 2, 59], radius=2, fill=TEAL)
    draw_centered(dr, W / 2, 74, "CORELLIALAB  ·  SHORT OVERVIEW", F(13, "mono"), TEAL)
    draw_centered(dr, W / 2, 106, "Learning to Live Online", F(50, "serif"), INK)
    draw_centered(dr, W / 2, 174, "Teaching a blind digital creature to forage, cache, and wait — in one unbroken life", F(19, "serif_reg"), MUTED)

    # Single spacious, serene preview window (the 16.7s Marshmallow Gate moment!)
    draw_demo043_arena(
        dr, (280, 232, 1000, 634), preview_fr,
        "Real Unmodified Simulation · Zero Human Demos · Zero Rules",
        accent=PURPLE_LT,
    )

    draw_centered(dr, W / 2, H - 48, "Von Simmons with Gemini  ·  corellialab.github.io/dexterity", F(14, "reg"), MUTED)
    return img


def make_calm_outro_card() -> Image.Image:
    """Serene, spacious closing card — zero clutter."""
    img = Image.new("RGB", (W, H), PAPER)
    dr = ImageDraw.Draw(img, "RGBA")

    dr.rounded_rectangle([(W - 52) // 2, 186, (W + 52) // 2, 191], radius=2, fill=TEAL)
    draw_centered(dr, W / 2, 214, "Learning to Live Online", F(46, "serif"), INK)
    draw_centered(dr, W / 2, 282, "An early step in a quiet 2D world — with open questions still ahead.", F(19, "serif_reg"), MUTED)
    draw_centered(dr, W / 2, 316, "Watch the live simulations, edit the coaching curriculum, or read the full lab notes:", F(16, "reg"), MUTED)

    url = "corellialab.github.io/dexterity"
    wu = dr.textlength(url, font=F(24, "mono"))
    ux = (W - wu - 56) / 2.0
    dr.rounded_rectangle([ux, 384, ux + wu + 56, 440], radius=28, fill=INK)
    dr.text((ux + 28, 398), url, fill=WHITE, font=F(24, "mono"))

    draw_centered(dr, W / 2, 494, "Real zero-oracle simulations  ·  Open source  ·  Von Simmons with Gemini", F(14, "reg"), FAINT)
    return img


def main() -> None:
    tracks_path = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("/tmp/dexterity_video_tracks.json")
    vo_dir = Path(sys.argv[2]) if len(sys.argv) > 2 else Path("/tmp/dexterity_vo_short")

    data = json.loads(tracks_path.read_text(encoding="utf-8"))
    vo = json.loads((vo_dir / "manifest.json").read_text(encoding="utf-8"))

    d044 = data.get("demo044") or data["demo043"]
    clips044 = d044["clips"]
    dpat = data.get("demo044_patience") or {}
    clips_pat = dpat.get("clips") or {}
    d042 = data["demo042"]

    c_blind = clips044["day0_blind"]
    c_g1 = clips044["g1_forage"]
    c_g2 = clips044["g2_hold"]
    c_g3 = clips044["g3_carry"]
    v3_entry = d042.get("v32") or d042.get("v31") or {}
    raw_rel = v3_entry.get("clip_relay") or clips044.get("g5r_relay") or c_g3
    c_v32_rel = [f for f in raw_rel if f["cls"] in ("g4", "g5r")] or raw_rel
    c_v20_wall = d042["v20"]["clip_wall"]

    # Pure uninterrupted Demo 04.4 Unseen-Reward Wait Pad win (walking past closer 1x -> dwell -> 3x burst!)
    raw_wait = clips_pat.get("g6_unseen_wait") or clips_pat.get("g6_charge") or clips044.get("g6_marshmallow") or c_g1
    wait_delay_sec = float((dpat.get("milestones") or {}).get("g6_unseen_wait_delay_sec", 5.0))
    spawn_i = next((idx for idx, f in enumerate(raw_wait) if f["gate"] and len(f["gate"]) > 10 and f["gate"][10]), -1)
    if spawn_i > 0:
        start_i = 0
        for idx in range(spawn_i - 1, -1, -1):
            g = raw_wait[idx]["gate"]
            if g and len(g) > 9 and float(g[9]) <= 0.05:
                start_i = max(0, idx - 30)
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

    # Decode all 8 calm voiceover segments cleanly
    seg_pcm: Dict[str, bytes] = {}
    seg_meta: Dict[str, Dict[str, Any]] = {}
    for s in vo["segments"]:
        pcm = decode_mp3_to_s16_mono_48k(s["file"])
        seg_pcm[s["id"]] = pcm
        seg_meta[s["id"]] = {"dur": len(pcm) / (2.0 * AUDIO_RATE), "text": s["text"]}

    def d(sid: str) -> float:
        return seg_meta[sid]["dur"]

    # Serene, unhurried timeline locked directly to measured narration durations
    SCENE_PLAN = [
        ("hook",     d("s01_hook") + 2.0,                       [(0.8, "s01_hook")]),
        ("alive",    d("s02_alive") + 1.4,                      [(0.5, "s02_alive")]),
        ("coach",    d("s03_coach") + 1.4,                      [(0.5, "s03_coach")]),
        ("stack",    d("s04_stack") + 1.4,                      [(0.5, "s04_stack")]),
        ("wall",     d("s05_wall") + 1.6,                       [(0.5, "s05_wall")]),
        ("patience", d("s06_patience") + d("s07_meaning") + 2.6,
                     [(0.5, "s06_patience"), (0.5 + d("s06_patience") + 0.9, "s07_meaning")]),
        ("outro",    d("s08_outro") + 2.8,                      [(0.6, "s08_outro")]),
    ]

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

    vtt_path = MEDIA_DIR / "dexterity_short.vtt"
    vtt_path.write_text("\n".join(vtt_lines), encoding="utf-8")
    print(f"Wrote {vtt_path} ({cue_idx - 1} cues, total {total_sec:.1f}s = {int(total_sec//60)}m {int(total_sec%60):02d}s)", flush=True)
    print("Chapters:", chapter_times, flush=True)

    # Pre-render minimalist title card (poster_short.jpg) and closing card
    title_img = make_calm_title_card(c_wait[clip_idx(c_wait, 0.48)])
    title_img.save(MEDIA_DIR / "poster_short.jpg", quality=92)
    outro_img = make_calm_outro_card()
    print(f"Saved {MEDIA_DIR / 'poster_short.jpg'}", flush=True)

    audit_dir = Path("/tmp/dexterity_short_stills")
    audit_dir.mkdir(parents=True, exist_ok=True)
    saved_stills: set = set()

    out_mp4 = MEDIA_DIR / "dexterity_short.mp4"
    container = av.open(str(out_mp4), mode="w", options={"movflags": "+faststart"})
    vstream = container.add_stream("libx264", rate=FPS)
    vstream.width = W
    vstream.height = H
    vstream.pix_fmt = "yuv420p"
    vstream.options = {"crf": "21", "preset": "veryfast"}

    astream = container.add_stream("aac", rate=AUDIO_RATE)
    astream.layout = "stereo"
    astream.bit_rate = 128000
    a_resampler = av.AudioResampler(format="fltp", layout="stereo", rate=AUDIO_RATE)

    FADE_N = 15  # 0.5 s calm, silky dissolves!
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

    # Wide serene centered stage rect for single-arena shots (840 x 554 -> crisp 1.35x scale!)
    STAGE_RECT = (220, 74, 1060, 626)

    for sc_idx, (name, nf, start_t, cues) in enumerate(scene_frames):
        print(f"Rendering short scene {sc_idx+1}/{len(scene_frames)}: {name} ({nf} frames)...", flush=True)
        last_img: Optional[Image.Image] = None
        last_key: Any = None
        cached_img: Optional[Image.Image] = None

        if name == "hook":
            title_nf = int(4.4 * FPS)
            for i in range(nf):
                if i < title_nf:
                    last_img = emit_video(title_img, False, i, tag="00_title" if i == 15 else "")
                else:
                    pi = i - title_nf
                    ci = clip_idx(c_blind, pi / float(max(1, nf - title_nf - 1)))
                    key = (ci, pi < FADE_N and pi)
                    if key != last_key:
                        fr = c_blind[ci]
                        img = Image.new("RGB", (W, H), PAPER)
                        dr = ImageDraw.Draw(img, "RGBA")
                        draw_quiet_topbar(dr, "One Unbroken Life", "Day 0 · Starting Completely Blind", AMBER)
                        draw_demo043_arena(dr, STAGE_RECT, fr, "Day 0 · Zero Knowledge of Wheels, Jaw, or Food", accent=AMBER_LT)
                        draw_bottom_pills(
                            dr,
                            [("No Offline Pre-Training", AMBER, AMBER_BG), ("No Cloned Lifetimes", TEAL, TEAL_BG), ("Learns While Living", GREEN, GREEN_BG)],
                            active_idx=min(2, int((pi / float(max(1, nf - title_nf))) * 3.0)),
                        )
                        draw_progress_line(dr, f_global / float(total_frames), TEAL)
                        if pi < FADE_N:
                            img = Image.blend(title_img, img, (pi + 1) / float(FADE_N))
                        cached_img = img
                        last_key = key
                    last_img = emit_video(cached_img, False, i, tag="01_blind" if i == title_nf + 60 else "")

        elif name == "alive":
            for i in range(nf):
                lf = i / float(max(1, nf - 1))
                ci = clip_idx(c_g1, lf * 0.65)
                act_p = min(2, int(lf * 3.2))
                key = (ci, act_p)
                if key != last_key:
                    fr = c_g1[ci]
                    img = Image.new("RGB", (W, H), PAPER)
                    dr = ImageDraw.Draw(img, "RGBA")
                    draw_quiet_topbar(dr, "Staying Alive Is the Whole Reason It Learns", f"Energy: {int(round(fr['es']*100))}%  ·  Sleep: {int(round(fr['ps']*100))}%", GREEN)
                    draw_demo043_arena(dr, STAGE_RECT, fr, "Real Internal Stakes · No External Task Score", accent=GREEN_LT)
                    draw_bottom_pills(
                        dr,
                        [("Living Burns Energy", AMBER, AMBER_BG), ("Bumping Walls Hurts", CORAL, CORAL_BG), ("Sleep Clears Clutter", BLUE, BLUE_BG)],
                        active_idx=act_p,
                    )
                    draw_progress_line(dr, f_global / float(total_frames), GREEN)
                    cached_img = img
                    last_key = key
                last_img = emit_video(cached_img, True, i, tag="02_alive" if i == int(nf * 0.65) else "")

        elif name == "coach":
            for i in range(nf):
                lf = i / float(max(1, nf - 1))
                ci = clip_idx(c_g1, 0.20 + lf * 0.80)
                act_p = min(2, int(lf * 3.1))
                key = (ci, act_p)
                if key != last_key:
                    fr = c_g1[ci]
                    img = Image.new("RGB", (W, H), PAPER)
                    dr = ImageDraw.Draw(img, "RGBA")
                    draw_quiet_topbar(dr, "Coaching the World — Gently First, Then Faster", "Zero Rules Hardcoded · Zero Pain to Teach", TEAL)
                    draw_demo043_arena(dr, STAGE_RECT, fr, "Grade 1 · Food Bolted to Floor -> Gentle Start, Accelerating Steps", accent=TEAL_LT)
                    draw_bottom_pills(
                        dr,
                        [("1. Gentle Start -> Faster Ramp", TEAL, TEAL_BG), ("2. Bolted Food & Zero Pain", GREEN, GREEN_BG), ("3. Well-Fed -> Curious", AMBER, AMBER_BG)],
                        active_idx=act_p,
                    )
                    draw_progress_line(dr, f_global / float(total_frames), TEAL)
                    cached_img = img
                    last_key = key
                last_img = emit_video(cached_img, True, i, tag="03_coach" if i == int(nf * 0.72) else "")

        elif name == "stack":
            split = int(nf * 0.48)
            g2_end_img: Optional[Image.Image] = None
            for i in range(nf):
                if i < split:
                    ci = clip_idx(c_g2, i / float(max(1, split - 1)))
                    key = (0, ci)
                    if key != last_key:
                        fr = c_g2[ci]
                        img = Image.new("RGB", (W, H), PAPER)
                        dr = ImageDraw.Draw(img, "RGBA")
                        draw_quiet_topbar(dr, "How Skills Stack Organically", "Step 2 · Holding Steady for 4 Seconds", BLUE)
                        draw_demo043_arena(dr, STAGE_RECT, fr, "Grade 2 · Pure Grip Endurance (Zero Premature Drops)", accent=CYAN)
                        draw_bottom_pills(
                            dr,
                            [("1. Eat vs. Grab", TEAL, TEAL_BG), ("2. Hold Steady (4 s)", BLUE, BLUE_BG), ("3. Carry to Doorway", GREEN, GREEN_BG)],
                            active_idx=1,
                        )
                        draw_progress_line(dr, f_global / float(total_frames), BLUE)
                        cached_img = img
                        last_key = key
                    g2_end_img = cached_img
                    last_img = emit_video(cached_img, True, i, tag="04_hold" if i == int(split * 0.68) else "")
                else:
                    pi = i - split
                    ci = clip_idx(c_g3, pi / float(max(1, nf - split - 1)))
                    key = (1, ci, pi < FADE_N and pi)
                    if key != last_key:
                        fr = c_g3[ci]
                        img = Image.new("RGB", (W, H), PAPER)
                        dr = ImageDraw.Draw(img, "RGBA")
                        draw_quiet_topbar(dr, "How Skills Stack Organically", "Step 3 · Carrying by Doorway Scent", TEAL)
                        draw_demo043_arena(dr, STAGE_RECT, fr, "Grade 3 · Combining Steady Grip + Corner Navigation", accent=TEAL_LT)
                        draw_bottom_pills(
                            dr,
                            [("1. Eat vs. Grab", TEAL, TEAL_BG), ("2. Hold Steady (4 s)", BLUE, BLUE_BG), ("3. Carry to Doorway", GREEN, GREEN_BG)],
                            active_idx=2,
                        )
                        draw_progress_line(dr, f_global / float(total_frames), TEAL)
                        if pi < FADE_N and g2_end_img is not None:
                            img = Image.blend(g2_end_img, img, (pi + 1) / float(FADE_N))
                        cached_img = img
                        last_key = key
                    last_img = emit_video(cached_img, False, i, tag="05_carry" if pi == int((nf - split) * 0.65) else "")

        elif name == "wall":
            for i in range(nf):
                lf = i / float(max(1, nf - 1))
                iL = clip_idx(c_v32_rel, lf)
                iR = clip_idx(c_v20_wall, lf)
                hi_left = lf >= 0.50
                key = (iL, iR, hi_left)
                if key != last_key:
                    fL = c_v32_rel[iL]
                    fR = c_v20_wall[iR]
                    img = Image.new("RGB", (W, H), PAPER)
                    dr = ImageDraw.Draw(img, "RGBA")
                    draw_quiet_topbar(dr, "Breaking the Two-Step Wall", "Same Test · Same Starting Seed", GREEN if hi_left else CORAL)
                    draw_demo043_arena(dr, (36, 76, 626, 616), fL, "With Small Planning Layer · Continuous Multi-Trip Relays", accent=GREEN_LT)
                    draw_demo043_arena(dr, (654, 76, 1244, 616), fR, "Reflexes & Habits Only · Lingers Near Last Reward", accent=CORAL_LT)

                    dr.rounded_rectangle([36, 632, 626, 686], radius=12, fill=GREEN_BG, outline=GREEN, width=3 if hi_left else 2)
                    draw_centered(dr, 331, 650, "Learns from mistakes & looks 2 moves ahead  ·  Turns straight back out", F(13, "bold"), GREEN)

                    dr.rounded_rectangle([654, 632, 1244, 686], radius=12, fill=CORAL_BG, outline=CORAL, width=2 if hi_left else 3)
                    draw_centered(dr, 949, 650, "Gets stuck when Step 1 pays zero reward  ·  0 / 6 runs succeed", F(13, "bold"), CORAL)

                    draw_progress_line(dr, f_global / float(total_frames), GREEN if hi_left else CORAL)
                    cached_img = img
                    last_key = key
                last_img = emit_video(cached_img, True, i, tag="06_wall" if i == int(nf * 0.62) else "")

        elif name == "patience":
            meaning_start_f = int(round((0.5 + d("s06_patience") + 0.55) * FPS))
            wait_end_img: Optional[Image.Image] = None
            for i in range(nf):
                if i < meaning_start_f or not (c_probe_sated and c_probe_hungry):
                    # Beat 1 (s06_patience): Wide serene live shot of walking past closer 1x snack onto EMPTY Wait Pad!
                    cf = i / float(max(1, meaning_start_f - 1))
                    ci = clip_idx(c_wait, cf)
                    key = (0, ci)
                    if key != last_key:
                        fr = c_wait[ci]
                        g = fr["gate"]
                        is_sp = bool(g and len(g) > 10 and g[10])
                        wdw = float(g[9]) if (g and len(g) > 9) else 0.0
                        dtot = float(g[8]) if (g and len(g) > 8) else wait_delay_sec
                        if is_sp:
                            pill_txt = "Patience Paid Off!  ·  3× Meals"
                            pill_col = GREEN
                        elif wdw > 0.05:
                            pill_txt = f"Holding Calmly on Empty Pad  ·  {wdw:.1f} / {dtot:.1f}s"
                            pill_col = PURPLE
                        else:
                            pill_txt = "Walking Past Closer 1× Snack"
                            pill_col = PURPLE

                        img = Image.new("RGB", (W, H), PAPER)
                        dr = ImageDraw.Draw(img, "RGBA")
                        draw_quiet_topbar(dr, "The Quiet Milestone: Genuine Delayed Gratification", pill_txt, pill_col)
                        draw_demo043_arena(
                            dr, STAGE_RECT, fr,
                            f"Real Unmodified Run · Closer 1× Snack vs. Empty Wait Pad ({dtot:.1f}s · 0 Food Inside)",
                            accent=GREEN_LT if is_sp else PURPLE_LT,
                        )
                        draw_centered(
                            dr, W / 2, 652,
                            "Zero food sits inside the pad before waiting completes — yet it passes the closer snack and waits calmly",
                            F(14, "serif_reg"), MUTED,
                        )
                        draw_progress_line(dr, f_global / float(total_frames), pill_col)
                        cached_img = img
                        last_key = key
                    wait_end_img = cached_img
                    tag = ""
                    if i == int(meaning_start_f * 0.45):
                        tag = "07_patience_wait"
                    elif i == int(meaning_start_f * 0.86):
                        tag = "07b_patience_burst"
                    last_img = emit_video(cached_img, True, i, tag=tag)
                else:
                    # Beat 2 (s07_meaning): Silky dissolve into matched frozen-weight Sated vs. Hungry split-screen!
                    pi = i - meaning_start_f
                    lf = pi / float(max(1, nf - meaning_start_f - 1))
                    iL = clip_idx(c_probe_sated, lf)
                    iR = clip_idx(c_probe_hungry, lf)
                    key = (1, iL, iR, pi < FADE_N and pi)
                    if key != last_key:
                        fL = c_probe_sated[iL]
                        fR = c_probe_hungry[iR]
                        img = Image.new("RGB", (W, H), PAPER)
                        dr = ImageDraw.Draw(img, "RGBA")
                        draw_quiet_topbar(dr, "The Same Frozen Brain — Shaped by How the Body Feels", "Exact Same Starting Layout", PURPLE)
                        draw_demo043_arena(dr, (36, 76, 626, 616), fL, "Well-Fed  ·  Calmly Waits on Empty Pad for 3×", accent=GREEN_LT)
                        draw_demo043_arena(dr, (654, 76, 1244, 616), fR, "Hungry  ·  Darts Straight for 1× Snack Now", accent=CORAL_LT)

                        dr.rounded_rectangle([36, 632, 626, 686], radius=12, fill=GREEN_BG, outline=GREEN, width=3)
                        draw_centered(dr, 331, 650, "Same frozen weights · well-fed -> waits calmly for unseen 3×", F(13, "bold"), GREEN)

                        dr.rounded_rectangle([654, 632, 1244, 686], radius=12, fill=CORAL_BG, outline=CORAL, width=3)
                        draw_centered(dr, 949, 650, "Same frozen weights · hungry -> takes immediate 1× right now", F(13, "bold"), CORAL)

                        draw_progress_line(dr, f_global / float(total_frames), PURPLE)
                        if pi < FADE_N and wait_end_img is not None:
                            img = Image.blend(wait_end_img, img, (pi + 1) / float(FADE_N))
                        cached_img = img
                        last_key = key
                    last_img = emit_video(cached_img, False, i, tag="08_patience_meaning" if pi == int((nf - meaning_start_f) * 0.62) else "")

        elif name == "outro":
            for i in range(nf):
                last_img = emit_video(outro_img, True, i, tag="09_outro" if i == 30 else "")

        prev_last = last_img

    # Flush video stream
    for pkt in vstream.encode():
        container.mux(pkt)

    # Clean 48kHz stereo AAC mux (exact 1024-sample chunks, zero padding glitches)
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

    audit_encoded_mp4(out_mp4, total_sec)

    meta_out = MEDIA_DIR / "dexterity_short_chapters.json"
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
    print(f"Saved short chapter map -> {meta_out}", flush=True)


if __name__ == "__main__":
    main()
