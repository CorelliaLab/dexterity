#!/usr/bin/env python3
"""
Capture real, unmodified Demo 04.4 & Demo 04.2 (No G4.5) simulation trajectories
on MVP-Full v3.2 (and v2.0 control) for the CorelliaLab Dexterity overview videos.

Runs strictly through BlackBoxAgent(MVPFullOrganism) with zero world-organism leaks:
  - Worker A: Demo 04.4 (lab_version="4.4", seed=606, MVP-Full v3.2, full 7-grade)
              -> day0_blind, convex G1 forage, G2 hold, G3 carry, G4.5 return, G5R relay
  - Worker B: Demo 04.4 Unseen-Reward Patience Track (lab_version="4.4", seed=101,
              MVP-Full v3.2, G1 -> G6)
              -> G6 L1 cue-charge, G6 L3-L5 unseen-reward wait win, PLUS matched
                 frozen-weight SATED vs. HUNGRY probe on identical trial geometry!
  - Worker C: Demo 04.2 (lab_version="4.2", seed=606, MVP-Full v3.2 vs. v2.0)
              -> exact apples-to-apples side-by-side of the 2-step wall vs breakthrough

Writes compact JSON tracks to /tmp/dexterity_video_tracks.json.
"""
from __future__ import annotations

import json
import multiprocessing as mp
import sys
import time
from collections import deque
from pathlib import Path
from typing import Any, Dict, List, Optional

ROOT = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(ROOT))

from organism.python import BlackBoxAgent, MVPFullOrganism, PortConfig
from worlds.manipulation_lab.python import ManipulationLabConfig, ManipulationLabWorld
from worlds.manipulation_lab.python.world import G2_LADDER


def snap_frame(w: ManipulationLabWorld, org: MVPFullOrganism, trail_ring: List[List[float]]) -> Dict[str, Any]:
    insp = org.inspect()
    b0a = insp["b0a"]
    b0b = insp["b0b"]
    b3 = insp.get("b3") or {}
    b6 = insp.get("b6") or {}

    banner = None
    if w.last_banner_fx is not None:
        bx, by, bt, lbl = w.last_banner_fx
        age = w.time - bt
        if 0.0 <= age < 1.8:
            banner = [round(bx, 1), round(by, 1), round(age, 3), lbl]

    g2_tgt = 0.0
    if w.current_class == "g2":
        g2_tgt = float(G2_LADDER[min(w.lesson_idx, len(G2_LADDER) - 1)]["hold_sec"])

    is_unseen_pad = (w.lab_version == "4.4" and w.current_class == "g6")
    gate_payload = None
    if w.gate_active or (is_unseen_pad and w._g6_iti_remaining > 0.0):
        gate_payload = [
            round(w.gate_rect[0], 1),
            round(w.gate_rect[1], 1),
            round(w.gate_rect[2], 1),
            round(w.gate_rect[3], 1),
            bool(w.gate_open),
            round(w.gate_delay_remaining, 2),
            w.gate_side,
            "unseen_wait_pad" if is_unseen_pad else "transparent_barrier",
            round(w.gate_delay_total, 2),
            round(w.wait_dwell, 2),
            bool(w._g6_reward_spawned),
            round(w._g6_iti_remaining, 2),
            bool(w._g6_has_temptation),
            bool(w.gate_active),
        ]

    return {
        "t": round(w.time, 3),
        "day": round(w.day_num + w.circadian_phase, 3),
        "phase": round(w.circadian_phase, 3),
        "lab": w.lab_version,
        "cls": w.current_class,
        "L": int(w.lesson_idx),
        "grad": bool(w.graduated),
        "x": round(w.x, 1),
        "y": round(w.y, 1),
        "th": round(w.theta, 3),
        "held": w.held_item_id is not None,
        "u": [round(float(v), 3) for v in w.last_actuators],
        "s": [round(float(v), 3) for v in w.last_sensors],
        "pain": round(float(w.last_pain), 3),
        "abs": round(float(w.last_absorbed), 3),
        "evt": w.last_event,
        "banner": banner,
        "items": [
            {
                "k": it.kind[0],
                "x": round(it.x, 1),
                "y": round(it.y, 1),
                "a": bool(it.anchored),
                "h": bool(it.held),
                "sd": it.side[:3],
                "ht": round(it.hold_time, 2),
            }
            for it in w.items
        ],
        "zone": (
            [round(w.zone_x, 1), round(w.zone_y, 1), round(w.zone_w, 1), round(w.zone_h, 1)]
            if w.zone_active
            else None
        ),
        "gate": gate_payload,
        "g45p": w._g45_phase if w.current_class == "g45" else "",
        "g2t": round(g2_tgt, 2),
        "rrem": int(w._relay_remaining),
        "trail": [list(pt) for pt in trail_ring[-64:]],
        "ef": round(float(b0a["e_fast"]), 3),
        "es": round(float(b0a["e_slow"]), 3),
        "ser": round(float(b3.get("serotonin", 0.5)), 3),
        "slp": b0b["sleep_state"],
        "ps": round(float(b0b["process_s"]), 3),
        "scy": int(b0b["sleep_cycles"]),
        "b6": bool(b6.get("active", False)),
        "b6p": int(b6.get("param_count", 0)),
        "b6r": int(b6.get("recycled_units", 0)),
        "b6v": round(float(b6.get("last_v_est", 0.0)), 3),
        "b6vs": round(float(b6.get("last_v_slow", 0.0)), 3),
        "b6rb": round(float(b6.get("r_bar", 0.0)), 4),
        "b6p5": round(float(b6.get("last_p_5ht", 0.0)), 3),
        "b6ant": bool(b6.get("anticipating", False)),
        "deliv": int(w.burrow_deliveries),
        "rel": int(w.pure_relays_completed),
        "r1x1": int(w.burrow_deliveries_1x1),
        "dc": int(w.c3_delayed_choices),
        "ic": int(w.c3_immediate_choices),
    }


def run_demo044_full7(out_file: Path, seed: int = 606, max_days: int = 24) -> None:
    """Run Demo 04.4 full 7-grade (G1 -> G6) on MVP-Full v3.2 and capture G1-G5R clips."""
    t_start = time.time()
    w = ManipulationLabWorld(ManipulationLabConfig(seed=seed, lab_version="4.4"))
    org = MVPFullOrganism(PortConfig(4, 7, 4, dt=1.0 / 60.0, seed=seed), version="3.2")
    agent = BlackBoxAgent(org)

    STRIDE = 3  # 20 Hz recorded snapshots
    ring: deque = deque(maxlen=600)
    trail_ring: List[List[float]] = []

    clips: Dict[str, Any] = {}
    milestones: Dict[str, float] = {}
    prev_cls = w.current_class
    post_capture: Dict[str, Dict[str, Any]] = {}
    g1_events: List[str] = []
    best_g2_hold = -1.0
    best_g3_area = 999.0
    best_g45_stage = -1
    best_g5r_w = 999.0

    prev_counts = {"hold": 0, "wp": 0, "g45_out": 0, "g45_br": 0, "relay": 0, "food": 0}

    for tick in range(max_days * 9000):
        w.step(agent, include_telemetry=False)

        if tick % 4 == 0:
            trail_ring.append([round(w.x, 1), round(w.y, 1)])
            if len(trail_ring) > 90:
                trail_ring.pop(0)

        if w.current_class != prev_cls:
            day_now = round(w.time / 150.0, 2)
            milestones.setdefault(f"enter_{w.current_class}", day_now)
            print(
                f"[04.4 full7 v3.2 s{seed}] Day {day_now:.2f}: {prev_cls} -> {w.current_class} "
                f"(deliv={w.burrow_deliveries}, rel={w.pure_relays_completed})",
                flush=True,
            )
            prev_cls = w.current_class
            trail_ring.clear()

        if tick % STRIDE != 0:
            continue

        fr = snap_frame(w, org, trail_ring)
        ring.append(fr)

        # 1. Day 0 blind start (0..18 s)
        if "day0_blind" not in clips and w.time >= 18.0:
            clips["day0_blind"] = list(ring)[-360:]

        # 2. G1 Eat vs Grab fluent clip (convex exponential ramp)
        if w.current_class == "g1" and w.lesson_idx >= 2 and not w.graduated:
            if w.food_eaten > prev_counts["food"]:
                g1_events.append("food")
            if w.last_event == "grab_snack" or (w.last_banner_fx and "+GRAB" in w.last_banner_fx[3]):
                if not g1_events or g1_events[-1] != "grab":
                    g1_events.append("grab")
            if "g1_forage" not in clips and "food" in g1_events[-4:] and "grab" in g1_events[-4:] and len(ring) >= 240:
                post_capture.setdefault("g1_forage", {"frames": list(ring)[-240:], "rem": 30})

        # 3. G2 Pure Hold
        if w.hold_completions > prev_counts["hold"] and w.current_class == "g2":
            tgt = float(G2_LADDER[min(w.lesson_idx, len(G2_LADDER) - 1)]["hold_sec"])
            if tgt >= 1.6 and tgt >= best_g2_hold:
                best_g2_hold = tgt
                post_capture["g2_hold"] = {"frames": list(ring)[-220:], "rem": 30}

        # 4. G3 Stereo Carry
        if w.waypoint_carries > prev_counts["wp"] and w.current_class == "g3":
            if w.zone_w <= best_g3_area:
                best_g3_area = w.zone_w
                post_capture["g3_carry"] = {"frames": list(ring)[-240:], "rem": 30}

        # 5. G4.5 Return Journey
        if w.g45_out_food_completions > prev_counts["g45_out"] and best_g45_stage < 2:
            best_g45_stage = 2
            post_capture["g45_return"] = {"frames": list(ring)[-340:], "rem": 36}
        if w.g45_bridge_relays > prev_counts["g45_br"]:
            best_g45_stage = 3
            post_capture["g45_bridge"] = {"frames": list(ring)[-420:], "rem": 36}

        # 6. G5R Pure 2x Relay
        if w.pure_relays_completed > prev_counts["relay"] and w.zone_w <= best_g5r_w:
            best_g5r_w = w.zone_w
            post_capture["g5r_relay"] = {"frames": list(ring)[-440:], "rem": 40}

        done_keys = []
        for k, pc in post_capture.items():
            pc["frames"].append(fr)
            pc["rem"] -= 1
            if pc["rem"] <= 0:
                clips[k] = pc["frames"]
                done_keys.append(k)
        for k in done_keys:
            del post_capture[k]

        prev_counts["hold"] = w.hold_completions
        prev_counts["wp"] = w.waypoint_carries
        prev_counts["g45_out"] = w.g45_out_food_completions
        prev_counts["g45_br"] = w.g45_bridge_relays
        prev_counts["relay"] = w.pure_relays_completed
        prev_counts["food"] = w.food_eaten

        if w.current_class == "g6" and "g5r_relay" in clips and not post_capture:
            print(f"[04.4 full7 v3.2 s{seed}] Reached G6 with all G1-G5R clips at Day {w.time/150.0:.2f}!", flush=True)
            break

    insp_end = org.inspect()
    res = {
        "seed": seed,
        "lab_version": "4.4",
        "org_version": "3.2",
        "elapsed_wall_sec": round(time.time() - t_start, 1),
        "final_day": round(w.time / 150.0, 2),
        "final_class": w.current_class,
        "final_lesson": int(w.lesson_idx),
        "graduated": bool(w.graduated),
        "milestones": milestones,
        "summary": {
            "burrow_deliveries": int(w.burrow_deliveries),
            "pure_relays": int(w.pure_relays_completed),
            "g45_bridge_relays": int(w.g45_bridge_relays),
            "sleep_cycles": int(insp_end["b0b"]["sleep_cycles"]),
            "recycled_units": int((insp_end.get("b6") or {}).get("recycled_units", 0)),
        },
        "clips": clips,
    }
    out_file.write_text(json.dumps(res), encoding="utf-8")
    print(f"[04.4 full7 v3.2 s{seed}] Wrote {out_file} ({out_file.stat().st_size/1e6:.2f} MB) in {time.time()-t_start:.1f}s", flush=True)


def run_demo044_patience(out_file: Path, seed: int = 101, train_days: int = 26) -> None:
    """
    Run Demo 04.4 G1 -> G6 on MVP-Full v3.2 (seed=101 reaches G6 L5 8.0s by Day 20!),
    capturing:
      - g6_charge: L1 empty Wait Pad cue-charging (0 food -> dwell -> 3x burst)
      - g6_unseen_wait: Longest clean L3-L5 unseen-reward delayed win (walking past
                        closer 1x snack onto empty Wait Pad until 3x materializes!)
      - probe_sated & probe_hungry: Exact same frozen v3.2 brain, identical starting
                        trial geometry on L4/L5, flipping patience purely via satiety/5-HT!
    """
    t_start = time.time()
    sched = tuple(
        {"id": k, "enabled": (k in ("g1", "g6")), "delay_after_sec": 0.0}
        for k in ("g1", "g2", "g3", "g4", "g45", "g5r", "g6")
    )
    w = ManipulationLabWorld(ManipulationLabConfig(seed=seed, lab_version="4.4", schedule=sched))
    org = MVPFullOrganism(PortConfig(4, 7, 4, dt=1.0 / 60.0, seed=seed), version="3.2")
    agent = BlackBoxAgent(org)

    STRIDE = 3
    ring: deque = deque(maxlen=700)
    trail_ring: List[List[float]] = []
    clips: Dict[str, Any] = {}
    milestones: Dict[str, Any] = {}
    post_capture: Dict[str, Dict[str, Any]] = {}

    prev_cls = w.current_class
    prev_dc = 0
    prev_spawned = False
    best_wait_sec = -1.0
    best_wait_lesson = -1

    for tick in range(train_days * 9000):
        w.step(agent, include_telemetry=False)

        if tick % 4 == 0:
            trail_ring.append([round(w.x, 1), round(w.y, 1)])
            if len(trail_ring) > 90:
                trail_ring.pop(0)

        if w.current_class != prev_cls:
            milestones[f"enter_{w.current_class}"] = round(w.time / 150.0, 2)
            print(f"[04.4 patience v3.2 s{seed}] Day {w.time/150.0:.2f}: {prev_cls} -> {w.current_class}", flush=True)
            prev_cls = w.current_class
            trail_ring.clear()

        if w.current_class != "g6" and not post_capture:
            continue
        if tick % STRIDE != 0:
            continue

        fr = snap_frame(w, org, trail_ring)
        ring.append(fr)

        # Capture L1 cue-charging (empty pad only -> 3x materializes!)
        if w.current_class == "g6" and w.lesson_idx == 1 and w._g6_reward_spawned and not prev_spawned:
            if "g6_charge" not in clips and "g6_charge" not in post_capture:
                need = min(len(ring), 160)
                post_capture["g6_charge"] = {"frames": list(ring)[-need:], "rem": 75}

        # Capture cleanest long L3-L5 unseen-reward delayed win (walking past 1x onto empty pad!)
        if w.current_class == "g6" and w.lesson_idx >= 3 and w._g6_has_temptation and w._g6_reward_spawned and not prev_spawned:
            dwell_tot = float(w.gate_delay_total)
            if (w.lesson_idx > best_wait_lesson) or (w.lesson_idx == best_wait_lesson and dwell_tot >= best_wait_sec):
                best_wait_lesson = int(w.lesson_idx)
                best_wait_sec = dwell_tot
                need = min(len(ring), int((dwell_tot + 6.5) * 20))
                post_capture["g6_unseen_wait"] = {
                    "frames": list(ring)[-need:],
                    "rem": 95,  # ~4.75s after 3x bursts out to watch mouse eat all 3!
                    "delay_sec": round(dwell_tot, 1),
                    "lesson": int(w.lesson_idx),
                }

        prev_spawned = bool(w._g6_reward_spawned)
        prev_dc = w.c3_delayed_choices

        done = []
        for k, pc in post_capture.items():
            pc["frames"].append(fr)
            pc["rem"] -= 1
            if pc["rem"] <= 0:
                clips[k] = pc["frames"]
                if "delay_sec" in pc:
                    milestones[f"{k}_delay_sec"] = pc["delay_sec"]
                    milestones[f"{k}_lesson"] = pc["lesson"]
                done.append(k)
        for k in done:
            del post_capture[k]

    # --- Matched Frozen-Weight SATED vs. HUNGRY Probe on identical trial seed ---
    # Freeze Block 6 plasticity so BOTH conditions run the exact same trained weights!
    b6 = org._b6
    saved_b6 = (b6._train_step, b6._on_caloric_swr, b6._on_matured_slow_swr, b6.on_nrem_sleep)
    b6._train_step = lambda *a, **kw: None
    b6._on_caloric_swr = lambda *a, **kw: None
    b6._on_matured_slow_swr = lambda *a, **kw: None
    b6.on_nrem_sleep = lambda *a, **kw: None

    g6_only = tuple(
        {"id": k, "enabled": (k == "g6"), "delay_after_sec": 0.0}
        for k in ("g1", "g2", "g3", "g4", "g45", "g5r", "g6")
    )

    def run_single_frozen_trial(trial_seed: int, lesson: int, ef: float, es: float, ser: float) -> Dict[str, Any]:
        wp = ManipulationLabWorld(ManipulationLabConfig(seed=trial_seed, lab_version="4.4", schedule=g6_only))
        wp.lesson_idx = lesson
        wp._spawn_g6_unseen_trial()
        # Reset transient sensor/dwell traces cleanly without touching learned weights
        b6._state_dwell_sec = 0.0
        b6._dwell_time = 0.0
        b6._dwell_anchor_s = None
        tr: List[List[float]] = []
        frames: List[Dict[str, Any]] = []
        outcome = "timeout"
        post_ticks = -1
        for tk in range(1800):  # up to 30 s per trial
            org._e_fast = ef
            org._e_slow = es
            org._serotonin = ser
            org._sleep_state = "WAKE"
            org._process_s = 0.05
            org._power_ceiling = 1.0
            pd, pi = wp.c3_delayed_choices, wp.c3_immediate_choices
            wp.step(agent, include_telemetry=False)
            if tk % 4 == 0:
                tr.append([round(wp.x, 1), round(wp.y, 1)])
                if len(tr) > 90:
                    tr.pop(0)
            if tk % STRIDE == 0:
                frames.append(snap_frame(wp, org, tr))
            if post_ticks < 0:
                if wp.c3_delayed_choices > pd:
                    outcome = "delayed"
                    post_ticks = 90  # 1.5 s post-completion
                elif wp.c3_immediate_choices > pi:
                    outcome = "immediate"
                    post_ticks = 210  # 3.5 s to clearly show the empty POST-1x ITI!
            else:
                post_ticks -= 1
                if post_ticks <= 0:
                    break
        return {"outcome": outcome, "delay_sec": round(wp.gate_delay_total, 1), "lesson": lesson, "frames": frames}

    matched_probe = None
    for probe_lesson in (4, 5, 3):
        for cand_seed in range(seed + 700, seed + 730):
            r_sat = run_single_frozen_trial(cand_seed, probe_lesson, 0.92, 0.92, 0.88)
            if r_sat["outcome"] != "delayed":
                continue
            r_hun = run_single_frozen_trial(cand_seed, probe_lesson, 0.22, 0.20, 0.20)
            if r_hun["outcome"] == "immediate":
                matched_probe = {
                    "trial_seed": cand_seed,
                    "lesson": probe_lesson,
                    "delay_sec": r_sat["delay_sec"],
                    "sated": r_sat["frames"],
                    "hungry": r_hun["frames"],
                }
                print(
                    f"[04.4 patience v3.2 s{seed}] Matched frozen SATED vs HUNGRY probe at L{probe_lesson} "
                    f"({r_sat['delay_sec']}s, trial_seed={cand_seed})!",
                    flush=True,
                )
                break
        if matched_probe is not None:
            break

    b6._train_step, b6._on_caloric_swr, b6._on_matured_slow_swr, b6.on_nrem_sleep = saved_b6

    res = {
        "seed": seed,
        "lab_version": "4.4",
        "org_version": "3.2",
        "elapsed_wall_sec": round(time.time() - t_start, 1),
        "final_day": round(w.time / 150.0, 2),
        "final_lesson": int(w.lesson_idx),
        "delayed": int(w.c3_delayed_choices),
        "immediate": int(w.c3_immediate_choices),
        "milestones": milestones,
        "clips": clips,
        "matched_probe": matched_probe,
    }
    out_file.write_text(json.dumps(res), encoding="utf-8")
    print(
        f"[04.4 patience v3.2 s{seed}] Wrote {out_file} ({out_file.stat().st_size/1e6:.2f} MB) "
        f"in {time.time()-t_start:.1f}s (best_wait=L{best_wait_lesson} {best_wait_sec:.1f}s)",
        flush=True,
    )


def run_demo042_comparison(out_file: Path, seed: int = 606) -> None:
    """Run Demo 04.2 (No G4.5) on identical seed for BOTH v3.2 (breaks wall) and v2.0 (hits wall)."""
    t_start = time.time()
    out: Dict[str, Any] = {"seed": seed, "lab_version": "4.2"}
    STRIDE = 3

    # --- 1. MVP-Full v3.2 (breaks 2-step wall without G4.5!) ---
    w3 = ManipulationLabWorld(ManipulationLabConfig(seed=seed, lab_version="4.2"))
    o3 = MVPFullOrganism(PortConfig(4, 7, 4, dt=1.0 / 60.0, seed=seed), version="3.2")
    a3 = BlackBoxAgent(o3)
    trail3: List[List[float]] = []
    ring3: deque = deque(maxlen=650)
    clip_v32_relay: Optional[List[Dict[str, Any]]] = None
    post3: Dict[str, Dict[str, Any]] = {}
    prev_c3 = w3.current_class
    prev_deliv3 = 0
    pending_rel_trigger = False

    for tick in range(32 * 9000):
        w3.step(a3, include_telemetry=False)
        if tick % 4 == 0:
            trail3.append([round(w3.x, 1), round(w3.y, 1)])
            if len(trail3) > 90:
                trail3.pop(0)
        if w3.current_class != prev_c3:
            print(f"[04.2 v3.2 s{seed}] Day {w3.time/150.0:.2f}: {prev_c3} -> {w3.current_class} (deliv={w3.burrow_deliveries}, 1x1={w3.burrow_deliveries_1x1})", flush=True)
            prev_c3 = w3.current_class
            trail3.clear()

        if w3.burrow_deliveries > prev_deliv3:
            prev_deliv3 = w3.burrow_deliveries
            if w3.current_class == "g4" and w3.lesson_idx >= 5 and w3._relay_remaining >= 2:
                pending_rel_trigger = True
            elif w3.current_class == "g4" and w3.lesson_idx == 4 and clip_v32_relay is None:
                pending_rel_trigger = True

        if w3.current_class not in ("g4", "g5") and not post3:
            continue
        if tick % STRIDE != 0:
            continue
        fr = snap_frame(w3, o3, trail3)
        ring3.append(fr)

        if pending_rel_trigger:
            pending_rel_trigger = False
            if w3.lesson_idx >= 5 or clip_v32_relay is None:
                post3["relay"] = {"frames": list(ring3)[-420:], "rem": 40, "lesson": int(w3.lesson_idx)}

        done = []
        for k, pc in post3.items():
            pc["frames"].append(fr)
            pc["rem"] -= 1
            if pc["rem"] <= 0:
                if k == "relay":
                    clip_v32_relay = pc["frames"]
                done.append(k)
        for k in done:
            del post3[k]

        if (w3.current_class == "g5" or w3.graduated) and clip_v32_relay is not None and not post3:
            print(f"[04.2 v3.2 s{seed}] Cleared G4 & captured continuous relay at Day {w3.time/150.0:.2f}!", flush=True)
            break

    out["v32"] = {
        "final_day": round(w3.time / 150.0, 2),
        "final_class": w3.current_class,
        "final_lesson": int(w3.lesson_idx),
        "graduated": bool(w3.graduated),
        "deliv": int(w3.burrow_deliveries),
        "deliv_2x2": int(w3.burrow_deliveries_2x2),
        "deliv_1x1": int(w3.burrow_deliveries_1x1),
        "clip_relay": clip_v32_relay,
    }

    # --- 2. MVP-Full v2.0 (only record final 30s window -> fast!) ---
    t2 = time.time()
    w2 = ManipulationLabWorld(ManipulationLabConfig(seed=seed, lab_version="4.2"))
    o2 = MVPFullOrganism(PortConfig(4, 7, 4, dt=1.0 / 60.0, seed=seed), version="2.0")
    a2 = BlackBoxAgent(o2)
    trail2: List[List[float]] = []
    ring2: deque = deque(maxlen=500)
    prev_c2 = w2.current_class
    total_v2_ticks = 24 * 9000
    for tick in range(total_v2_ticks):
        w2.step(a2, include_telemetry=False)
        if w2.current_class != prev_c2:
            print(f"[04.2 v2.0 s{seed}] Day {w2.time/150.0:.2f}: {prev_c2} -> {w2.current_class}", flush=True)
            prev_c2 = w2.current_class
            trail2.clear()
        if tick >= total_v2_ticks - 4000:
            if tick % 4 == 0:
                trail2.append([round(w2.x, 1), round(w2.y, 1)])
                if len(trail2) > 90:
                    trail2.pop(0)
            if tick % STRIDE == 0:
                ring2.append(snap_frame(w2, o2, trail2))

    out["v20"] = {
        "elapsed_wall_sec": round(time.time() - t2, 1),
        "final_day": round(w2.time / 150.0, 2),
        "final_class": w2.current_class,
        "final_lesson": int(w2.lesson_idx),
        "graduated": bool(w2.graduated),
        "deliv": int(w2.burrow_deliveries),
        "deliv_2x2": int(w2.burrow_deliveries_2x2),
        "deliv_1x1": int(w2.burrow_deliveries_1x1),
        "clip_wall": list(ring2),
    }
    print(f"[04.2 v2.0 s{seed}] Done in {time.time()-t2:.1f}s -> {w2.current_class} L{w2.lesson_idx}, deliv={w2.burrow_deliveries}", flush=True)

    out_file.write_text(json.dumps(out), encoding="utf-8")
    print(f"[04.2 comp s{seed}] Wrote {out_file} ({out_file.stat().st_size/1e6:.2f} MB) in {time.time()-t_start:.1f}s", flush=True)


def main() -> None:
    out_path = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("/tmp/dexterity_video_tracks.json")
    mode = sys.argv[2] if len(sys.argv) > 2 else "all"
    t0 = time.time()
    f044 = Path("/tmp/_track_044_full7.json")
    fpat = Path("/tmp/_track_044_patience.json")
    f042 = Path("/tmp/_track_042.json")

    if mode == "full7":
        run_demo044_full7(f044, 606, 24)
        return
    if mode == "patience":
        run_demo044_patience(fpat, 101, 26)
        return
    if mode == "comp042":
        run_demo042_comparison(f042, 606)
        return

    # Run in 2-core safe waves: (full7 + patience) then (comp042)
    p1 = mp.Process(target=run_demo044_full7, args=(f044, 606, 24))
    p2 = mp.Process(target=run_demo044_patience, args=(fpat, 101, 26))
    p1.start()
    p2.start()
    p1.join()
    p2.join()
    assert p1.exitcode == 0 and p2.exitcode == 0, f"Wave 1 failed: p1={p1.exitcode}, p2={p2.exitcode}"

    run_demo042_comparison(f042, 606)

    combined = {
        "demo044": json.loads(f044.read_text(encoding="utf-8")),
        "demo044_patience": json.loads(fpat.read_text(encoding="utf-8")),
        "demo042": json.loads(f042.read_text(encoding="utf-8")),
    }
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(combined), encoding="utf-8")
    sz_mb = out_path.stat().st_size / (1024 * 1024)
    print(f"Wrote {out_path} ({sz_mb:.2f} MB) in {time.time() - t0:.1f}s total.", flush=True)


if __name__ == "__main__":
    main()
