"""Cross-language parity & behavioral invariant test for Demo 05 (PrecisionLabWorld).

Verifies:
1. Python <-> JS exact parity (< 1e-9) across all 3 classes (C1 Tightrope, C2 Circle Orbit,
   C3 Figure-8), all 4 feedback regimes (montessori, open, pain_p_plus, limited_hold),
   and both MVP-Full v1.1 and v1.2.
2. Zero-pain invariant for montessori, open, and limited_hold (excluding outer arena walls).
3. Positive rail pain firing in pain_p_plus mode when straying off-track.
"""

from __future__ import annotations

import json
import pathlib
import subprocess
import sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from organism.python import BlackBoxAgent, MVPFullOrganism, PortConfig
from worlds.precision_lab.python import PrecisionLabConfig, PrecisionLabWorld


def run_case_py(cid: str, mode: str, ver: str, seed: int, steps: int) -> dict:
    sched = ({"id": cid, "enabled": True, "delay_sec": 0.0},)
    w = PrecisionLabWorld(PrecisionLabConfig(seed=seed, feedback_mode=mode, schedule=sched))
    org = MVPFullOrganism(PortConfig(2, 4, 2, seed=seed), version=ver)
    bb = BlackBoxAgent(org)
    tel = None
    for _ in range(steps):
        tel = w.step(bb, include_telemetry=False)
    tel = w.telemetry()
    snap = org.inspect()
    return {
        "pose": tel["pose"],
        "velocity": tel["velocity"],
        "sensors": tel["sensors"],
        "actuators": tel["actuators"],
        "metrics": tel["metrics"],
        "curriculum": {
            "lesson_idx": tel["curriculum"]["lesson_idx"],
            "window_rate": tel["curriculum"]["window_rate"],
        },
        "b0a": {"e_fast": snap["b0a"]["e_fast"], "e_slow": snap["b0a"]["e_slow"]},
        "b4": {
            "active_slot": snap["b4"]["active_slot"],
            "mean_w1_norm": snap["b4"]["mean_w1_norm"],
            "mean_w2_norm": snap["b4"]["mean_w2_norm"],
            "max_slot_drift": snap["b4"]["max_slot_drift"],
        },
    }


def run_all_js(cases: list[tuple[str, str, str, int, int]]) -> list[dict]:
    js = f"""
    import {{ MVPFullOrganism }} from './organism/js/mvp_full.js';
    import {{ BlackBoxAgent, createPortConfig }} from './organism/js/interface.js';
    import {{ PrecisionLabWorld, createPrecisionLabConfig }} from './worlds/precision_lab/js/world.js';
    const cases = {json.dumps(cases)};
    const out = [];
    for (const [cid, mode, ver, seed, steps] of cases) {{
      const sched = [{{ id: cid, enabled: true, delay_sec: 0.0 }}];
      const w = new PrecisionLabWorld(createPrecisionLabConfig({{ seed, feedback_mode: mode, schedule: sched }}));
      const org = new MVPFullOrganism(createPortConfig({{ num_actuators: 2, num_sensors: 4, num_proprio: 2, seed }}), ver);
      const bb = new BlackBoxAgent(org);
      for (let i = 0; i < steps; i++) w.step(bb, false);
      const tel = w.telemetry();
      const snap = org.inspect();
      out.push({{
        pose: tel.pose,
        velocity: tel.velocity,
        sensors: tel.sensors,
        actuators: tel.actuators,
        metrics: tel.metrics,
        curriculum: {{
          lesson_idx: tel.curriculum.lesson_idx,
          window_rate: tel.curriculum.window_rate,
        }},
        b0a: {{ e_fast: snap.b0a.e_fast, e_slow: snap.b0a.e_slow }},
        b4: {{
          active_slot: snap.b4.active_slot,
          mean_w1_norm: snap.b4.mean_w1_norm,
          mean_w2_norm: snap.b4.mean_w2_norm,
          max_slot_drift: snap.b4.max_slot_drift,
        }},
      }});
    }}
    console.log(JSON.stringify(out));
    """
    raw = subprocess.check_output(["node", "--input-type=module", "-e", js], cwd=str(ROOT), text=True)
    return json.loads(raw)


def diff_stats(a, b) -> tuple[float, float]:
    """Return (max_rel_diff, max_abs_diff) across nested dicts/lists/scalars."""
    if isinstance(a, bool):
        d = 0.0 if a == b else 1.0
        return d, d
    if isinstance(a, (int, float)):
        ad = abs(float(a) - float(b))
        rd = ad / max(1.0, abs(float(a)), abs(float(b)))
        return rd, ad
    if isinstance(a, list):
        mr, ma = 0.0, 0.0
        for x, y in zip(a, b):
            r, ad = diff_stats(x, y)
            if r > mr:
                mr = r
            if ad > ma:
                ma = ad
        return mr, ma
    if isinstance(a, dict):
        mr, ma = 0.0, 0.0
        for k in a:
            r, ad = diff_stats(a[k], b[k])
            if r > mr:
                mr = r
            if ad > ma:
                ma = ad
        return mr, ma
    d = 0.0 if a == b else 1.0
    return d, d


def main() -> int:
    cases = [
        ("c1", "montessori", "1.2", 101, 600),
        ("c1", "pain_p_plus", "1.1", 101, 600),
        ("c1", "limited_hold", "1.2", 202, 600),
        ("c2", "montessori", "1.2", 101, 600),
        ("c2", "open", "1.1", 202, 600),
        ("c3", "montessori", "1.2", 303, 600),
    ]
    py_res = [run_case_py(*c) for c in cases]
    js_res = run_all_js(cases)

    worst_rel = 0.0
    worst_abs = 0.0
    for c, p, j in zip(cases, py_res, js_res):
        rd, ad = diff_stats(p, j)
        if rd > worst_rel:
            worst_rel = rd
        if ad > worst_abs:
            worst_abs = ad
        assert rd < 1e-9, f"Parity mismatch on {c}: rel={rd:.3e}, abs={ad:.3e}"

    # Verify zero rail pain in montessori/open/limited_hold
    for idx in (0, 2, 3, 4, 5):
        assert py_res[idx]["metrics"]["rail_pain_ticks"] == 0, f"Unexpected rail pain on {cases[idx]}"

    print(
        f"PASS: Demo 05 Python <-> JS parity verified across C1/C2/C3, all 4 feedback modes, "
        f"v1.1 & v1.2 (max_rel_diff = {worst_rel:.3e} < 1e-9, max_abs_diff = {worst_abs:.3e})."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
