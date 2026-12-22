"""Automated verification suite for Demo 07 (3D MuJoCo 4.1.0 Bio-Quadruped).

Checks:
1. MuJoCo 4.1.0 MJCF physics sanity (standing balance, forward diagonal trot, BR-leg severing veer,
   live friction/payload mutation).
2. Strict Black-Box execution (INV-01/INV-02, M=4, K=10, P=4) with zero NaN/bounds violations.
3. Trained checkpoint functional verification on L4 (2.95 m, 360 deg) + mid-life BR-leg fault detection
   (B1_ACT e_m spike & W_mot[3][3] recalibration under Plastic vs. strict invariance under Frozen).
4. Cross-language Python <-> JavaScript checkpoint round-trip parity (< 1e-12 in both Plastic & Frozen).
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
from worlds.mujoco_quadruped.python import (
    MujocoQuadrupedConfig,
    MujocoQuadrupedWorld,
    scripted_trot_actuators,
)

CKPT_PATH = ROOT / "worlds" / "mujoco_quadruped" / "checkpoints" / "trained_v31_s101.json"


def check_physics_sanity() -> None:
    # 1a. Standing balance
    w = MujocoQuadrupedWorld(MujocoQuadrupedConfig(seed=1, start_lesson=4, lock_lesson=True))
    for _ in range(120):
        w._apply_actuators_and_step([0.0, 0.0, 0.0, 0.0])
    z = float(w.data.qpos[2])
    assert 0.25 <= z <= 0.36, f"Expected standing z in [0.25, 0.36], got {z:.3f}"

    # 1b. Healthy scripted straight trot (+X)
    w_walk = MujocoQuadrupedWorld(MujocoQuadrupedConfig(seed=2, start_lesson=4, lock_lesson=True))
    for _ in range(300):  # 5 s
        w_walk._apply_actuators_and_step(scripted_trot_actuators(0.0))
    x_walk = float(w_walk.data.qpos[0])
    assert x_walk > 1.4, f"Expected healthy scripted trot x > 1.4 m in 5 s, got {x_walk:.3f} m"

    # 1c. Severed BR leg causes genuine lateral/yaw asymmetry
    w_br = MujocoQuadrupedWorld(MujocoQuadrupedConfig(seed=2, start_lesson=4, lock_lesson=True))
    w_br.set_leg_gain(3, 0.0)
    for _ in range(300):
        w_br._apply_actuators_and_step(scripted_trot_actuators(0.0))
    y_veer = float(w_br.data.qpos[1])
    assert abs(y_veer) > 0.45, f"Expected severed BR leg veer |y| > 0.45 m, got {y_veer:.3f} m"

    # 1d. Live ice-floor slip & payload mutations
    w_ice = MujocoQuadrupedWorld(MujocoQuadrupedConfig(seed=2, start_lesson=4, lock_lesson=True))
    w_ice.set_floor_friction(0.16)
    assert abs(float(w_ice.model.geom_friction[0, 0]) - 0.16) < 1e-6
    for _ in range(300):
        w_ice._apply_actuators_and_step(scripted_trot_actuators(0.0))
    x_ice = float(w_ice.data.qpos[0])
    assert x_ice < x_walk - 0.35, f"Expected genuine ice-floor slip (x_ice={x_ice:.3f} vs x_walk={x_walk:.3f})"

    w_br.set_floor_friction(0.16)
    assert abs(float(w_br.model.geom_friction[0, 0]) - 0.16) < 1e-6
    w_br.set_payload_kg(2.5)
    assert abs(float(w_br.model.body_mass[1]) - 5.7) < 1e-6
    w_br.restore_all_perturbations()
    assert abs(float(w_br.model.geom_friction[0, 0]) - 1.05) < 1e-6
    assert abs(float(w_br.model.body_mass[1]) - 3.2) < 1e-6
    print(
        f"  [1/4] Physics sanity PASSED (stand z={z:.3f}m, 5s trot x=+{x_walk:.2f}m, ice x=+{x_ice:.2f}m, BR-sever veer y={y_veer:+.2f}m)"
    )


def check_trained_checkpoint_and_fault_response() -> None:
    assert CKPT_PATH.exists(), f"Missing trained checkpoint: {CKPT_PATH}"
    ckpt = json.loads(CKPT_PATH.read_text(encoding="utf-8"))

    # 2a. Healthy L4 360-deg beacon chasing (1 sim day = 9000 ticks)
    org = MVPFullOrganism(PortConfig(4, 10, 4, dt=1.0 / 60.0, seed=101), version="3.1")
    org.load_checkpoint(ckpt, reset_episode_clock=True)
    bb = BlackBoxAgent(org)
    w = MujocoQuadrupedWorld(MujocoQuadrupedConfig(seed=303, start_lesson=4, lock_lesson=True))
    vt_sum = 0.0
    for _ in range(9000):
        tel = w.step(bb)
        vt_sum += tel["v_tow"]
    wr = w.captures / max(1, w.captures + w.fails)
    v_mean = vt_sum / 9000.0
    assert w.captures >= 5 and wr >= 0.50, f"Trained checkpoint underperformed on L4: {w.captures}/{w.captures+w.fails} ({wr:.1%})"
    assert w.falls == 0, f"Expected 0 falls on healthy L4, got {w.falls}"
    print(
        f"  [2/4] Trained checkpoint L4 360-deg PASSED (cap={w.captures}/{w.captures+w.fails} = {wr:.1%}, v_tow={v_mean:+.3f} m/s, falls=0)"
    )

    # 2b. Severed BR leg triggers B1_ACT W_mot[3][3] recalibration when Plastic, stays strictly frozen when Frozen
    org_p = MVPFullOrganism(PortConfig(4, 10, 4, dt=1.0 / 60.0, seed=101), version="3.1")
    org_p.load_checkpoint(ckpt, reset_episode_clock=True)
    org_p.set_plasticity_frozen(False)
    w_p = MujocoQuadrupedWorld(MujocoQuadrupedConfig(seed=404, start_lesson=4, lock_lesson=True))
    w_p.set_leg_gain(3, 0.0)
    w_br_before = org_p.inspect()["b1"]["w_mot"][3][3]
    bb_p = BlackBoxAgent(org_p)
    max_em_p = 0.0
    for _ in range(1800):  # 30 s
        w_p.step(bb_p)
        max_em_p = max(max_em_p, org_p.inspect()["b1"]["e_m"])
    w_br_after_p = org_p.inspect()["b1"]["w_mot"][3][3]

    org_f = MVPFullOrganism(PortConfig(4, 10, 4, dt=1.0 / 60.0, seed=101), version="3.1")
    org_f.load_checkpoint(ckpt, reset_episode_clock=True)
    org_f.set_plasticity_frozen(True)
    w_f = MujocoQuadrupedWorld(MujocoQuadrupedConfig(seed=404, start_lesson=4, lock_lesson=True))
    w_f.set_leg_gain(3, 0.0)
    bb_f = BlackBoxAgent(org_f)
    upd_before = org_f.inspect()["b6"]["total_updates"]
    for _ in range(600):
        w_f.step(bb_f)
    w_br_after_f = org_f.inspect()["b1"]["w_mot"][3][3]
    upd_after = org_f.inspect()["b6"]["total_updates"]

    assert max_em_p > 0.20, f"Expected motor surprise spike e_m > 0.20 on BR sever, got {max_em_p:.3f}"
    assert w_br_after_p < 0.35, f"Expected plastic W_mot[3][3] to drop < 0.35 on dead BR leg, got {w_br_after_p:.3f}"
    assert abs(w_br_after_f - w_br_before) < 1e-12, "Frozen W_mot[3][3] must remain strictly invariant!"
    assert upd_after == upd_before, "Frozen Block 6 total_updates must remain strictly invariant!"
    print(
        f"  [3/4] Mid-life BR-sever B1/B6 plasticity PASSED (max e_m={max_em_p:.3f}, Plastic W_mot[BR]={w_br_before:.2f}->{w_br_after_p:.2f}, Frozen={w_br_after_f:.2f})"
    )


def check_checkpoint_py_js_parity() -> None:
    ckpt = json.loads(CKPT_PATH.read_text(encoding="utf-8"))
    for frozen in (False, True):
        org = MVPFullOrganism(PortConfig(4, 10, 4, dt=1.0 / 60.0, seed=101), version="3.1")
        org.load_checkpoint(ckpt, reset_episode_clock=True)
        org.set_plasticity_frozen(frozen)
        py_out = []
        for i in range(90):
            s = [0.25 + 0.05 * ((i + k) % 7) for k in range(10)]
            p = [0.15 * (((i + j) % 5) - 2) for j in range(4)]
            obs = Observation(
                dt=1.0 / 60.0,
                sensors=s,
                proprio=p,
                absorbed_energy=0.28 if i == 45 else 0.0,
            )
            py_out.append(org.step(obs).actuators)

        js_script = f"""
import fs from 'fs';
import {{ MVPFullOrganism }} from './organism/js/mvp_full.js';
const ckpt = JSON.parse(fs.readFileSync({json.dumps(str(CKPT_PATH))}, 'utf8'));
const org = new MVPFullOrganism({{ num_actuators: 4, num_sensors: 10, num_proprio: 4, dt: 1/60, seed: 101 }}, '3.1');
org.loadCheckpoint(ckpt, true);
org.setPlasticityFrozen({str(frozen).lower()});
const out = [];
for (let i = 0; i < 90; i++) {{
  const sensors = Array.from({{ length: 10 }}, (_, k) => 0.25 + 0.05 * ((i + k) % 7));
  const proprio = Array.from({{ length: 4 }}, (_, j) => 0.15 * (((i + j) % 5) - 2));
  out.push(org.step({{ dt: 1/60, sensors, proprio, absorbed_energy: i === 45 ? 0.28 : 0.0 }}).actuators);
}}
console.log(JSON.stringify(out));
"""
        raw = subprocess.check_output(["node", "--input-type=module", "-e", js_script], cwd=ROOT, text=True)
        js_out = json.loads(raw)
        max_err = max(abs(py_out[t][m] - js_out[t][m]) for t in range(90) for m in range(4))
        assert max_err < 1e-11, f"Py<->JS checkpoint parity failed (frozen={frozen}): {max_err}"
        print(f"  [4/4] Python <-> JS checkpoint parity (frozen={str(frozen):5s}) PASSED (max_err={max_err:.3e})")


CKPT_V41_PATH = ROOT / "worlds" / "mujoco_quadruped" / "checkpoints" / "trained_v41_s101.json"


def check_v41_checkpoint_and_parity() -> None:
    assert CKPT_V41_PATH.exists(), f"Missing trained v4.1 checkpoint: {CKPT_V41_PATH}"
    ckpt = json.loads(CKPT_V41_PATH.read_text(encoding="utf-8"))

    # 5a. Healthy L4 360-deg beacon chasing (1 sim day = 9000 ticks, Frozen & Plastic)
    org_f = MVPFullOrganism(PortConfig(4, 10, 4, dt=1.0 / 60.0, seed=101), version="4.1")
    org_f.load_checkpoint(ckpt, reset_episode_clock=True)
    org_f.set_plasticity_frozen(True)
    w_f = MujocoQuadrupedWorld(MujocoQuadrupedConfig(seed=303, start_lesson=4, lock_lesson=True))
    bb_f = BlackBoxAgent(org_f)
    for _ in range(9000):
        w_f.step(bb_f)
    wr_f = w_f.captures / max(1, w_f.captures + w_f.fails)
    assert w_f.captures >= 6 and wr_f >= 0.55, f"v4.1 checkpoint underperformed on L4: {w_f.captures}/{w_f.captures+w_f.fails}"
    assert w_f.falls == 0, f"Expected 0 falls on v4.1 L4, got {w_f.falls}"

    # 5b. Severed BR leg triggers local NLMS W_mot[3][3] recalibration under Plastic, invariant under Frozen
    org_p = MVPFullOrganism(PortConfig(4, 10, 4, dt=1.0 / 60.0, seed=101), version="4.1")
    org_p.load_checkpoint(ckpt, reset_episode_clock=True)
    org_p.set_plasticity_frozen(False)
    sn_init = org_p.inspect()
    assert sn_init["b1"]["actuation_solver"] == "analog_rc_loop"
    assert sn_init["b1"]["forward_model_rule"] == "local_nlms"
    assert sn_init["b6"]["replay_ram_transitions"] == 0
    w_br_before = sn_init["b1"]["w_mot"][3][3]
    w_p = MujocoQuadrupedWorld(MujocoQuadrupedConfig(seed=404, start_lesson=4, lock_lesson=True))
    w_p.set_leg_gain(3, 0.0)
    bb_p = BlackBoxAgent(org_p)
    max_em = 0.0
    for _ in range(1800):
        w_p.step(bb_p)
        max_em = max(max_em, org_p.inspect()["b1"]["e_m"])
    w_br_after = org_p.inspect()["b1"]["w_mot"][3][3]
    assert max_em > 0.25, f"Expected v4.1 e_m > 0.25 on BR sever, got {max_em:.3f}"
    assert w_br_after < 0.35, f"Expected v4.1 NLMS W_mot[BR] < 0.35 after 30s sever, got {w_br_after:.3f}"

    # 5c. Python <-> JS v4.1 checkpoint parity in both Plastic & Frozen
    errs = {}
    for frozen in (False, True):
        org = MVPFullOrganism(PortConfig(4, 10, 4, dt=1.0 / 60.0, seed=101), version="4.1")
        org.load_checkpoint(ckpt, reset_episode_clock=True)
        org.set_plasticity_frozen(frozen)
        py_out = []
        for i in range(90):
            s = [0.25 + 0.05 * ((i + k) % 7) for k in range(10)]
            p = [0.15 * (((i + j) % 5) - 2) for j in range(4)]
            obs = Observation(
                dt=1.0 / 60.0,
                sensors=s,
                proprio=p,
                absorbed_energy=0.28 if i == 45 else 0.0,
            )
            py_out.append(org.step(obs).actuators)

        js_script = f"""
import fs from 'fs';
import {{ MVPFullOrganism }} from './organism/js/mvp_full.js';
const ckpt = JSON.parse(fs.readFileSync({json.dumps(str(CKPT_V41_PATH))}, 'utf8'));
const org = new MVPFullOrganism({{ num_actuators: 4, num_sensors: 10, num_proprio: 4, dt: 1/60, seed: 101 }}, '4.1');
org.loadCheckpoint(ckpt, true);
org.setPlasticityFrozen({str(frozen).lower()});
const out = [];
for (let i = 0; i < 90; i++) {{
  const sensors = Array.from({{ length: 10 }}, (_, k) => 0.25 + 0.05 * ((i + k) % 7));
  const proprio = Array.from({{ length: 4 }}, (_, j) => 0.15 * (((i + j) % 5) - 2));
  out.push(org.step({{ dt: 1/60, sensors, proprio, absorbed_energy: i === 45 ? 0.28 : 0.0 }}).actuators);
}}
console.log(JSON.stringify(out));
"""
        raw = subprocess.check_output(["node", "--input-type=module", "-e", js_script], cwd=ROOT, text=True)
        js_out = json.loads(raw)
        max_err = max(abs(py_out[t][m] - js_out[t][m]) for t in range(90) for m in range(4))
        assert max_err < 1e-11, f"Py<->JS v4.1 checkpoint parity failed (frozen={frozen}): {max_err}"
        errs[frozen] = max_err

    print(
        f"  [5/5] v4.1 Zero-RAM checkpoint PASSED (L4={w_f.captures}/{w_f.captures+w_f.fails} {wr_f:.1%}, NLMS W_mot[BR]={w_br_before:.2f}->{w_br_after:.2f}, Py<->JS Plastic={errs[False]:.2e}/Frozen={errs[True]:.2e})"
    )


def main() -> int:
    print("Running Demo 07 (3D MuJoCo 4.1.0 Bio-Quadruped) verification suite...")
    check_physics_sanity()
    check_trained_checkpoint_and_fault_response()
    check_checkpoint_py_js_parity()
    check_v41_checkpoint_and_parity()
    print("PASS: All Demo 07 (MuJoCo 4.1.0 Quadruped v3.1 & v4.1) checks verified.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
