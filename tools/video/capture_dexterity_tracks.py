#!/usr/bin/env python3
"""
Capture real, unmodified Demo 04.3 & Demo 04.2 (No G4.5) simulation trajectories
for the CorelliaLab Dexterity narrated walkthrough video.

Runs strictly through BlackBoxAgent(MVPFullOrganism) with zero world-organism leaks:
  - Worker A: Demo 04.3 (lab_version="4.3", seed=606, MVP-Full v3.1) -> full G1..G6
  - Worker B: Demo 04.2 (lab_version="4.2", seed=606, MVP-Full v3.1 & v2.0)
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

    return {
        "t": round(w.time, 3),
        "day": round(w.day_num + w.circadian_phase, 3),
        "phase": round(w.circadian_phase, 3),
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
        "gate": (
            [
                round(w.gate_rect[0], 1),
                round(w.gate_rect[1], 1),
                round(w.gate_rect[2], 1),
                round(w.gate_rect[3], 1),
                bool(w.gate_open),
                round(w.gate_delay_remaining, 2),
                w.gate_side,
            ]
            if w.gate_active
            else None
        ),
        "g45p": w._g45_phase if w.current_class == "g45" else "",
        "g2t": round(g2_tgt, 2),
        "rrem": int(w._relay_remaining),
        "trail": [list(pt) for pt in trail_ring[-64:]],
        "ef": round(float(b0a["e_fast"]), 3),
        "es": round(float(b0a["e_slow"]), 3),
        "slp": b0b["sleep_state"],
        "ps": round(float(b0b["process_s"]), 3),
        "scy": int(b0b["sleep_cycles"]),
        "b6": bool(b6.get("active", False)),
        "b6p": int(b6.get("param_count", 0)),
        "b6r": int(b6.get("recycled_units", 0)),
        "b6v": round(float(b6.get("last_v_est", 0.0)), 3),
        "deliv": int(w.burrow_deliveries),
        "rel": int(w.pure_relays_completed),
        "r1x1": int(w.burrow_deliveries_1x1),
        "dc": int(w.c3_delayed_choices),
        "ic": int(w.c3_immediate_choices),
    }


def run_demo043_v31(out_file: Path, seed: int = 606, max_days: int = 21) -> None:
    """Run full Demo 04.3 (G1 -> G6) on MVP-Full v3.1 and save crisp real clips to out_file."""
    t_start = time.time()
    w = ManipulationLabWorld(ManipulationLabConfig(seed=seed, lab_version="4.3"))
    org = MVPFullOrganism(PortConfig(4, 7, 4, dt=1.0 / 60.0, seed=seed), version="3.1")
    agent = BlackBoxAgent(org)

    STRIDE = 3  # 20 Hz recorded snapshots
    ring: deque = deque(maxlen=600)  # 30 sim seconds rolling buffer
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
    best_g6_delay = -1.0
    cur_g6_delay = 0.0
    prev_gate_open = True
    prev_trial_t = 999.0

    prev_counts = {
        "hold": 0, "wp": 0, "g45_out": 0, "g45_br": 0, "relay": 0, "dc": 0, "food": 0,
    }

    for tick in range(max_days * 9000):
        w.step(agent, include_telemetry=False)

        if tick % 4 == 0:
            trail_ring.append([round(w.x, 1), round(w.y, 1)])
            if len(trail_ring) > 90:
                trail_ring.pop(0)

        if w.current_class != prev_cls:
            day_now = round(w.time / 150.0, 2)
            milestones.setdefault(f"enter_{w.current_class}", day_now)
            print(f"[04.3 v3.1 s{seed}] Day {day_now:.2f}: {prev_cls} -> {w.current_class} (deliv={w.burrow_deliveries}, rel={w.pure_relays_completed}, dc={w.c3_delayed_choices}/{w.c3_delayed_choices+w.c3_immediate_choices})", flush=True)
            prev_cls = w.current_class
            trail_ring.clear()

        # Track start of each Marshmallow Gate trial cleanly
        if w.current_class == "g6" and w.gate_active:
            if w.trial_active_time < prev_trial_t or (prev_gate_open and not w.gate_open):
                cur_g6_delay = float(w.gate_delay_remaining)
            prev_gate_open = bool(w.gate_open)
            prev_trial_t = float(w.trial_active_time)
        else:
            prev_gate_open = True
            prev_trial_t = 999.0

        if tick % STRIDE != 0:
            continue

        fr = snap_frame(w, org, trail_ring)
        ring.append(fr)

        # 1. Day 0 blind start (0..18 s)
        if "day0_blind" not in clips and w.time >= 18.0:
            clips["day0_blind"] = list(ring)[-360:]

        # 2. G1 Eat vs Grab fluent clip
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

        # 7. G6 Marshmallow Gate (capture longest clean DELAYED WIN!)
        if w.c3_delayed_choices > prev_counts["dc"] and w.current_class == "g6":
            if cur_g6_delay >= 3.0 and cur_g6_delay >= best_g6_delay:
                best_g6_delay = cur_g6_delay
                need_h = min(len(ring), int((cur_g6_delay + 6.5) * 20))
                post_capture["g6_marshmallow"] = {
                    "frames": list(ring)[-need_h:],
                    "rem": 100,  # ~5 s after first delayed bite to watch all 3 foods eaten!
                    "delay_sec": round(cur_g6_delay, 1),
                }

        done_keys = []
        for k, pc in post_capture.items():
            pc["frames"].append(fr)
            pc["rem"] -= 1
            if pc["rem"] <= 0:
                clips[k] = pc["frames"]
                if "delay_sec" in pc:
                    milestones[f"{k}_delay_sec"] = pc["delay_sec"]
                done_keys.append(k)
        for k in done_keys:
            del post_capture[k]

        prev_counts["hold"] = w.hold_completions
        prev_counts["wp"] = w.waypoint_carries
        prev_counts["g45_out"] = w.g45_out_food_completions
        prev_counts["g45_br"] = w.g45_bridge_relays
        prev_counts["relay"] = w.pure_relays_completed
        prev_counts["dc"] = w.c3_delayed_choices
        prev_counts["food"] = w.food_eaten

        if w.graduated and "g6_marshmallow" in clips and not post_capture:
            milestones["graduated_all"] = round(w.time / 150.0, 2)
            print(f"[04.3 v3.1 s{seed}] Graduated & captured all clips at Day {w.time/150.0:.2f} (g6_delay={best_g6_delay:.1f}s)!", flush=True)
            break

    insp_end = org.inspect()
    res = {
        "seed": seed,
        "lab_version": "4.3",
        "org_version": "3.1",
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
            "c3_delayed": int(w.c3_delayed_choices),
            "c3_immediate": int(w.c3_immediate_choices),
            "sleep_cycles": int(insp_end["b0b"]["sleep_cycles"]),
            "recycled_units": int((insp_end.get("b6") or {}).get("recycled_units", 0)),
        },
        "clips": clips,
    }
    out_file.write_text(json.dumps(res), encoding="utf-8")
    print(f"[04.3 v3.1 s{seed}] Wrote {out_file} ({out_file.stat().st_size/1e6:.2f} MB) in {time.time()-t_start:.1f}s", flush=True)


def run_demo042_comparison(out_file: Path, seed: int = 606) -> None:
    """Run Demo 04.2 (No G4.5) on identical seed for BOTH v3.1 (breaks wall) and v2.0 (hits wall)."""
    t_start = time.time()
    out: Dict[str, Any] = {"seed": seed, "lab_version": "4.2"}
    STRIDE = 3

    # --- 1. MVP-Full v3.1 (graduates all 5 grades by Day ~12!) ---
    w3 = ManipulationLabWorld(ManipulationLabConfig(seed=seed, lab_version="4.2"))
    o3 = MVPFullOrganism(PortConfig(4, 7, 4, dt=1.0 / 60.0, seed=seed), version="3.1")
    a3 = BlackBoxAgent(o3)
    trail3: List[List[float]] = []
    ring3: deque = deque(maxlen=650)
    clip_v31_relay: Optional[List[Dict[str, Any]]] = None
    clip_v31_gate: Optional[List[Dict[str, Any]]] = None
    post3: Dict[str, Dict[str, Any]] = {}
    prev_c3 = w3.current_class
    prev_dc3 = 0
    cur_g5_delay = 0.0
    best_g5_delay = -1.0
    prev_gate_open = True
    prev_trial_t = 999.0

    for tick in range(15 * 9000):
        w3.step(a3, include_telemetry=False)
        if tick % 4 == 0:
            trail3.append([round(w3.x, 1), round(w3.y, 1)])
            if len(trail3) > 90:
                trail3.pop(0)
        if w3.current_class != prev_c3:
            print(f"[04.2 v3.1 s{seed}] Day {w3.time/150.0:.2f}: {prev_c3} -> {w3.current_class} (deliv={w3.burrow_deliveries}, 1x1={w3.burrow_deliveries_1x1})", flush=True)
            prev_c3 = w3.current_class
            trail3.clear()

        if w3.current_class == "g5" and w3.gate_active:
            if w3.trial_active_time < prev_trial_t or (prev_gate_open and not w3.gate_open):
                cur_g5_delay = float(w3.gate_delay_remaining)
            prev_gate_open = bool(w3.gate_open)
            prev_trial_t = float(w3.trial_active_time)
        else:
            prev_gate_open = True
            prev_trial_t = 999.0

        # Only record snapshots once in G4/G5 (saves huge CPU in G1-G3!)
        if w3.current_class not in ("g4", "g5") and not post3:
            continue
        if tick % STRIDE != 0:
            continue
        fr = snap_frame(w3, o3, trail3)
        ring3.append(fr)

        # Capture crisp G4 continuous 2-object relay (L5 2x2 or L6 1x1!)
        if w3.current_class == "g4" and w3.lesson_idx >= 5 and w3.last_event == "delivered_burrow" and w3._relay_remaining == 0:
            if w3.lesson_idx == 6 or clip_v31_relay is None:
                post3["relay"] = {"frames": list(ring3)[-420:], "rem": 40}

        if w3.c3_delayed_choices > prev_dc3 and w3.current_class == "g5":
            if cur_g5_delay >= 3.0 and cur_g5_delay >= best_g5_delay:
                best_g5_delay = cur_g5_delay
                need_h = min(len(ring3), int((cur_g5_delay + 6.5) * 20))
                post3["gate"] = {"frames": list(ring3)[-need_h:], "rem": 100, "delay_sec": round(cur_g5_delay, 1)}

        done = []
        for k, pc in post3.items():
            pc["frames"].append(fr)
            pc["rem"] -= 1
            if pc["rem"] <= 0:
                if k == "relay":
                    clip_v31_relay = pc["frames"]
                elif k == "gate":
                    clip_v31_gate = pc["frames"]
                    out["v31_gate_delay_sec"] = pc["delay_sec"]
                done.append(k)
        for k in done:
            del post3[k]

        prev_dc3 = w3.c3_delayed_choices
        if w3.graduated and clip_v31_relay is not None and clip_v31_gate is not None and not post3:
            print(f"[04.2 v3.1 s{seed}] Graduated & captured relay + gate ({best_g5_delay:.1f}s) at Day {w3.time/150.0:.2f}!", flush=True)
            break

    out["v31"] = {
        "final_day": round(w3.time / 150.0, 2),
        "final_class": w3.current_class,
        "final_lesson": int(w3.lesson_idx),
        "graduated": bool(w3.graduated),
        "deliv": int(w3.burrow_deliveries),
        "deliv_2x2": int(w3.burrow_deliveries_2x2),
        "deliv_1x1": int(w3.burrow_deliveries_1x1),
        "dc": int(w3.c3_delayed_choices),
        "ic": int(w3.c3_immediate_choices),
        "clip_relay": clip_v31_relay,
        "clip_gate": clip_v31_gate,
    }

    # --- 2. MVP-Full v2.0 (only record final 30s window -> super fast!) ---
    t2 = time.time()
    w2 = ManipulationLabWorld(ManipulationLabConfig(seed=seed, lab_version="4.2"))
    o2 = MVPFullOrganism(PortConfig(4, 7, 4, dt=1.0 / 60.0, seed=seed), version="2.0")
    a2 = BlackBoxAgent(o2)
    trail2: List[List[float]] = []
    ring2: deque = deque(maxlen=500)
    prev_c2 = w2.current_class
    total_v2_ticks = 24 * 9000  # reaches G4 around Day 22.7 and stalls there!
    for tick in range(total_v2_ticks):
        w2.step(a2, include_telemetry=False)
        if w2.current_class != prev_c2:
            print(f"[04.2 v2.0 s{seed}] Day {w2.time/150.0:.2f}: {prev_c2} -> {w2.current_class}", flush=True)
            prev_c2 = w2.current_class
            trail2.clear()
        # Only capture trail & snapshots near the end (Day 23.2..24.0 in G4!)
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
    print(f"[04.2 v2.0 s{seed}] Done in {time.time()-t2:.1f}s -> {w2.current_class} L{w2.lesson_idx}, deliv={w2.burrow_deliveries}, 1x1={w2.burrow_deliveries_1x1}", flush=True)

    out_file.write_text(json.dumps(out), encoding="utf-8")
    print(f"[04.2 comp s{seed}] Wrote {out_file} ({out_file.stat().st_size/1e6:.2f} MB) in {time.time()-t_start:.1f}s", flush=True)


def main() -> None:
    out_path = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("/tmp/dexterity_video_tracks.json")
    t0 = time.time()
    f043 = Path("/tmp/_track_043.json")
    f042 = Path("/tmp/_track_042.json")

    p1 = mp.Process(target=run_demo043_v31, args=(f043, 606, 21))
    p2 = mp.Process(target=run_demo042_comparison, args=(f042, 606))
    p1.start()
    p2.start()
    p1.join()
    p2.join()
    assert p1.exitcode == 0 and p2.exitcode == 0, f"Worker failed: p1={p1.exitcode}, p2={p2.exitcode}"

    combined = {
        "demo043": json.loads(f043.read_text(encoding="utf-8")),
        "demo042": json.loads(f042.read_text(encoding="utf-8")),
    }
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(combined), encoding="utf-8")
    sz_mb = out_path.stat().st_size / (1024 * 1024)
    print(f"Wrote {out_path} ({sz_mb:.2f} MB) in {time.time() - t0:.1f}s total.", flush=True)


if __name__ == "__main__":
    main()
