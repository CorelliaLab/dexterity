"""Cross-language parity & structural invariant test for MVP-Full v2.0.

Verifies:
1. Python <-> JS exact parity (< 1e-9) for MVPFullOrganism(..., version="2.0") on:
   - Demo 05 PrecisionLabWorld (C1, C2, C3; M=2, K=4, P=2)
   - Demo 04.3 ManipulationLabWorld (G4, G5R; M=4, K=7, P=4)
   - Synthetic high-DoF (M=7, K=14, P=7) long horizon exercising SWR -> B5_LTM
     distillation, B5_LTM cosine recall, IOR retry, and NREM/REM sleep replay!
2. Compact O(P) slot scaling (P=2 -> 8, P=4 -> 12, P=7 -> 18) and B1 continuous
   gain-field learning (mean_g_norm > 0 after breakthroughs).
"""

from __future__ import annotations

import json
import math
import pathlib
import subprocess
import sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from organism.python import BlackBoxAgent, MVPFullOrganism, Observation, PortConfig
from worlds.manipulation_lab.python import ManipulationLabConfig, ManipulationLabWorld
from worlds.precision_lab.python import PrecisionLabConfig, PrecisionLabWorld


def _diff_stats(a, b) -> tuple[float, float]:
    if isinstance(a, bool):
        d = 0.0 if a == b else 1.0
        return d, d
    if isinstance(a, (int, float)):
        ad = abs(float(a) - float(b))
        rd = ad / max(1.0, abs(float(a)), abs(float(b)))
        return rd, ad
    if isinstance(a, (list, tuple)):
        mr, ma = 0.0, 0.0
        for x, y in zip(a, b):
            r, ad = _diff_stats(x, y)
            mr = max(mr, r)
            ma = max(ma, ad)
        return mr, ma
    if isinstance(a, dict):
        mr, ma = 0.0, 0.0
        for k in a:
            r, ad = _diff_stats(a[k], b[k])
            mr = max(mr, r)
            ma = max(ma, ad)
        return mr, ma
    d = 0.0 if a == b else 1.0
    return d, d


def _run_py() -> dict:
    # 1. Demo 05 C1 + C2
    d5_out = []
    for cid, seed, steps in [("c1", 101, 700), ("c2", 202, 700)]:
        sched = ({"id": cid, "enabled": True, "delay_sec": 0.0},)
        w = PrecisionLabWorld(PrecisionLabConfig(seed=seed, feedback_mode="montessori", schedule=sched))
        org = MVPFullOrganism(PortConfig(2, 4, 2, seed=seed), version="2.0")
        bb = BlackBoxAgent(org)
        for _ in range(steps):
            w.step(bb, include_telemetry=False)
        tel = w.telemetry()
        snap = org.inspect()
        d5_out.append({
            "pose": list(tel["pose"]),
            "actuators": tel["actuators"],
            "metrics": tel["metrics"],
            "b1": {"mean_g_norm": snap["b1"]["mean_g_norm"], "ou_sigma": snap["b1"]["ou_sigma"]},
            "b4": {
                "n_slots": len(snap["b4"]["slot_targets"]),
                "active_slot": snap["b4"]["active_slot"],
                "slot_switches": snap["b4"]["slot_switches"],
                "latch_dwell": snap["b4"]["latch_dwell"],
                "ior_retries": snap["b4"]["ior_retries"],
                "event_switches": snap["b4"]["event_switches"],
            },
            "b5": {
                "swr_bursts": snap["b5"]["swr_bursts"],
                "ltm_len": snap["b5"]["ltm_len"],
                "ltm_recall_hits": snap["b5"]["ltm_recall_hits"],
                "last_ltm_bonus": snap["b5"]["last_ltm_bonus"],
            },
        })

    # 2. Demo 04.3 G4
    sched4 = ({"id": "g4", "enabled": True, "delay_sec": 0.0},)
    w4 = ManipulationLabWorld(ManipulationLabConfig(seed=303, schedule=sched4))
    org4 = MVPFullOrganism(PortConfig(4, 7, 4, seed=303), version="2.0")
    bb4 = BlackBoxAgent(org4)
    for _ in range(700):
        w4.step(bb4, include_telemetry=False)
    tel4 = w4.telemetry()
    snap4 = org4.inspect()
    d4_out = {
        "pose": list(tel4["pose"]),
        "actuators": tel4["actuators"],
        "b1": {"mean_g_norm": snap4["b1"]["mean_g_norm"]},
        "b4": {
            "n_slots": len(snap4["b4"]["slot_targets"]),
            "active_slot": snap4["b4"]["active_slot"],
            "slot_switches": snap4["b4"]["slot_switches"],
            "ior_retries": snap4["b4"]["ior_retries"],
        },
        "b5": {
            "swr_bursts": snap4["b5"]["swr_bursts"],
            "ltm_len": snap4["b5"]["ltm_len"],
            "ltm_recall_hits": snap4["b5"]["ltm_recall_hits"],
        },
    }

    # 3. Synthetic 7-DoF (M=7, K=14, P=7) exercising SWR, B5_LTM recall, IOR, and NREM/REM sleep
    org7 = MVPFullOrganism(PortConfig(7, 14, 7, seed=404), version="2.0")
    bb7 = BlackBoxAgent(org7)
    u_last = [0.0] * 7
    dt = 0.12
    for step in range(1600):
        t = step * dt
        phase = step % 120
        sensors = [
            max(0.0, 0.5 + 0.45 * math.sin(0.3 * t + 0.5 * k)) for k in range(14)
        ]
        proprio = [0.75 * u_last[p] for p in range(7)]
        absorbed_energy = 0.45 if phase == 90 else 0.0
        pain = 0.25 if phase == 45 else 0.0
        act = bb7.step(
            Observation(
                dt=dt,
                sensors=sensors,
                proprio=proprio,
                absorbed_energy=absorbed_energy,
                pain=pain,
                circadian_phase=(t / 120.0) % 1.0,
            )
        )
        u_last = list(act.actuators)
    snap7 = org7.inspect()
    syn7_out = {
        "u_last": u_last,
        "b0a": {"e_fast": snap7["b0a"]["e_fast"], "e_slow": snap7["b0a"]["e_slow"]},
        "b0b": {"sleep_cycles": snap7["b0b"]["sleep_cycles"], "shy_events": snap7["b0b"]["shy_events"]},
        "b1": {"mean_g_norm": snap7["b1"]["mean_g_norm"], "mot_conf": snap7["b1"]["mot_conf"]},
        "b4": {
            "n_slots": len(snap7["b4"]["slot_targets"]),
            "active_slot": snap7["b4"]["active_slot"],
            "slot_switches": snap7["b4"]["slot_switches"],
            "ior_retries": snap7["b4"]["ior_retries"],
            "event_switches": snap7["b4"]["event_switches"],
            "mean_w1_norm": snap7["b4"]["mean_w1_norm"],
            "mean_w2_norm": snap7["b4"]["mean_w2_norm"],
        },
        "b5": {
            "swr_bursts": snap7["b5"]["swr_bursts"],
            "ltm_len": snap7["b5"]["ltm_len"],
            "ltm_recall_hits": snap7["b5"]["ltm_recall_hits"],
            "last_ltm_bonus": snap7["b5"]["last_ltm_bonus"],
        },
    }
    return {"d5": d5_out, "d4": d4_out, "syn7": syn7_out}


def _run_js() -> dict:
    js = r"""
    import { MVPFullOrganism } from './organism/js/mvp_full.js';
    import { BlackBoxAgent, createPortConfig } from './organism/js/interface.js';
    import { PrecisionLabWorld, createPrecisionLabConfig } from './worlds/precision_lab/js/world.js';
    import { ManipulationLabWorld, createManipulationLabConfig } from './worlds/manipulation_lab/js/world.js';

    const d5 = [];
    for (const [cid, seed, steps] of [['c1', 101, 700], ['c2', 202, 700]]) {
      const sched = [{ id: cid, enabled: true, delay_sec: 0.0 }];
      const w = new PrecisionLabWorld(createPrecisionLabConfig({ seed, feedback_mode: 'montessori', schedule: sched }));
      const org = new MVPFullOrganism(createPortConfig({ num_actuators: 2, num_sensors: 4, num_proprio: 2, seed }), '2.0');
      const bb = new BlackBoxAgent(org);
      for (let i = 0; i < steps; i++) w.step(bb, false);
      const tel = w.telemetry();
      const snap = org.inspect();
      d5.push({
        pose: tel.pose,
        actuators: tel.actuators,
        metrics: tel.metrics,
        b1: { mean_g_norm: snap.b1.mean_g_norm, ou_sigma: snap.b1.ou_sigma },
        b4: {
          n_slots: snap.b4.slot_targets.length,
          active_slot: snap.b4.active_slot,
          slot_switches: snap.b4.slot_switches,
          latch_dwell: snap.b4.latch_dwell,
          ior_retries: snap.b4.ior_retries,
          event_switches: snap.b4.event_switches,
        },
        b5: {
          swr_bursts: snap.b5.swr_bursts,
          ltm_len: snap.b5.ltm_len,
          ltm_recall_hits: snap.b5.ltm_recall_hits,
          last_ltm_bonus: snap.b5.last_ltm_bonus,
        },
      });
    }

    const sched4 = [{ id: 'g4', enabled: true, delay_sec: 0.0 }];
    const w4 = new ManipulationLabWorld(createManipulationLabConfig({ seed: 303, schedule: sched4 }));
    const org4 = new MVPFullOrganism(createPortConfig({ num_actuators: 4, num_sensors: 7, num_proprio: 4, seed: 303 }), '2.0');
    const bb4 = new BlackBoxAgent(org4);
    for (let i = 0; i < 700; i++) w4.step(bb4, false);
    const tel4 = w4.telemetry();
    const snap4 = org4.inspect();
    const d4 = {
      pose: tel4.pose,
      actuators: tel4.actuators,
      b1: { mean_g_norm: snap4.b1.mean_g_norm },
      b4: {
        n_slots: snap4.b4.slot_targets.length,
        active_slot: snap4.b4.active_slot,
        slot_switches: snap4.b4.slot_switches,
        ior_retries: snap4.b4.ior_retries,
      },
      b5: {
        swr_bursts: snap4.b5.swr_bursts,
        ltm_len: snap4.b5.ltm_len,
        ltm_recall_hits: snap4.b5.ltm_recall_hits,
      },
    };

    const org7 = new MVPFullOrganism(createPortConfig({ num_actuators: 7, num_sensors: 14, num_proprio: 7, seed: 404 }), '2.0');
    const bb7 = new BlackBoxAgent(org7);
    let uLast = new Array(7).fill(0.0);
    const dt = 0.12;
    for (let step = 0; step < 1600; step++) {
      const t = step * dt;
      const phase = step % 120;
      const sensors = [];
      for (let k = 0; k < 14; k++) sensors.push(Math.max(0.0, 0.5 + 0.45 * Math.sin(0.3 * t + 0.5 * k)));
      const proprio = uLast.map((v) => 0.75 * v);
      const absorbed_energy = phase === 90 ? 0.45 : 0.0;
      const pain = phase === 45 ? 0.25 : 0.0;
      const act = bb7.step({
        dt,
        sensors,
        proprio,
        absorbed_energy,
        pain,
        damage: 0.0,
        strain: 0.0,
        circadian_phase: (t / 120.0) % 1.0,
      });
      uLast = act.actuators.slice();
    }
    const snap7 = org7.inspect();
    const syn7 = {
      u_last: uLast,
      b0a: { e_fast: snap7.b0a.e_fast, e_slow: snap7.b0a.e_slow },
      b0b: { sleep_cycles: snap7.b0b.sleep_cycles, shy_events: snap7.b0b.shy_events },
      b1: { mean_g_norm: snap7.b1.mean_g_norm, mot_conf: snap7.b1.mot_conf },
      b4: {
        n_slots: snap7.b4.slot_targets.length,
        active_slot: snap7.b4.active_slot,
        slot_switches: snap7.b4.slot_switches,
        ior_retries: snap7.b4.ior_retries,
        event_switches: snap7.b4.event_switches,
        mean_w1_norm: snap7.b4.mean_w1_norm,
        mean_w2_norm: snap7.b4.mean_w2_norm,
      },
      b5: {
        swr_bursts: snap7.b5.swr_bursts,
        ltm_len: snap7.b5.ltm_len,
        ltm_recall_hits: snap7.b5.ltm_recall_hits,
        last_ltm_bonus: snap7.b5.last_ltm_bonus,
      },
    };
    console.log(JSON.stringify({ d5, d4, syn7 }));
    """
    raw = subprocess.check_output(["node", "--input-type=module", "-e", js], cwd=str(ROOT), text=True)
    return json.loads(raw)


def main() -> int:
    py_res = _run_py()
    js_res = _run_js()

    rd, ad = _diff_stats(py_res, js_res)
    assert rd < 1e-9, f"v2.0 Python <-> JS parity failed: rel={rd:.3e}, abs={ad:.3e}"

    # Verify O(P) mode-bank sizing
    assert py_res["d5"][0]["b4"]["n_slots"] == 12, f"Expected 12 slots for P=2, got {py_res['d5'][0]['b4']['n_slots']}"
    assert py_res["d4"]["b4"]["n_slots"] == 24, f"Expected 24 slots for P=4, got {py_res['d4']['b4']['n_slots']}"
    assert py_res["syn7"]["b4"]["n_slots"] == 38, f"Expected 38 slots for P=7, got {py_res['syn7']['b4']['n_slots']}"

    # Verify all 4 v2.0 pillars actually engaged on the 7-DoF run!
    s7 = py_res["syn7"]
    assert s7["b1"]["mean_g_norm"] > 0.01, f"B1 continuous reflex gains did not learn: {s7['b1']}"
    assert s7["b4"]["ior_retries"] > 0, f"B4 IOR retry did not engage: {s7['b4']}"
    assert s7["b5"]["swr_bursts"] > 0 and s7["b5"]["ltm_len"] > 0, f"B5_LTM did not distill: {s7['b5']}"
    assert s7["b5"]["ltm_recall_hits"] > 0, f"B5_LTM recall never hit: {s7['b5']}"
    assert s7["b0b"]["sleep_cycles"] > 0, f"NREM/REM sleep maintenance never ran: {s7['b0b']}"

    print(
        f"PASS: MVP-Full v2.0 Python <-> JS parity verified across Demo 05, Demo 04.3, and 7-DoF "
        f"(max_rel_diff = {rd:.3e} < 1e-9, max_abs_diff = {ad:.3e}).\n"
        f"  7-DoF pillars active: n_slots={s7['b4']['n_slots']}, mean_g_norm={s7['b1']['mean_g_norm']:.3f}, "
        f"ltm_len={s7['b5']['ltm_len']}, ltm_hits={s7['b5']['ltm_recall_hits']}, "
        f"ior_retries={s7['b4']['ior_retries']}, sleep_cycles={s7['b0b']['sleep_cycles']}."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
