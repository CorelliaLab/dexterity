# Architecture Design Note 08 — Symbiotic Two-Robot Teleoperation (Architecture A): 126-Run Empirical Evaluation & Forensics

**Status:** Empirical Verification & Branch-Gate Report (Paper 21 · World 09 · Demo 09)  
**Branch:** Symbiotic Two-Robot Teleoperation (`Arc V`) — Cleanly separated from Core Lineage (`Demos 01–08`, `worlds/mujoco_quadruped/`, `organism/`)  
**Target Chassis:** Unmodified `MVP-Full v4.1` (`PortConfig(M=4, K=14, P=4, dt=1/60)`, zero edits to `organism/`)  
**Companion Documents:** [Paper 21 (`Symbiotic_Two_Robot_Teleop_Narrow_Waist_CoAdaptation.md`)](../paper/Symbiotic_Two_Robot_Teleop_Narrow_Waist_CoAdaptation.md) · [World 09 README](../worlds/symbiotic_quadruped/README.md) · [Demo 09 Interactive 3D Lab](../demos/symbiotic-teleop/index.html)  
**Verification Suites:** [`tests/verify_demo09.py`](../tests/verify_demo09.py) · [`tests/bench_symbiotic_teleop.py`](../tests/bench_symbiotic_teleop.py) · [`tests/verify_blackbox_leak.py`](../tests/verify_blackbox_leak.py)

---

## 1. Executive Summary & Scientific Verdict

This Design Note reports the complete, machine-verified empirical evaluation of **Architecture A ("Reins as Touch Sensors" — pure sensory-port structural coupling)** proposed in [Paper 21](../paper/Symbiotic_Two_Robot_Teleop_Narrow_Waist_CoAdaptation.md), across **126 full 3D MuJoCo 4.1.0 multi-seed runs** (`Symb-Bench 01–04`, seeds `101, 202, 303`) plus exact Python ↔ JavaScript parity and black-box invariant audits.

Rather than optimizing away surprises, we tested Architecture A honestly against every failure mode hypothesized in Paper 21. Five major findings emerged:

1. **Pure structural coupling works from a blank slate with zero edits to `MVP-Full v4.1` (`Symb-Bench 01`):** Across 5-day blank-slate runs (`rein_bridge_energy = 0.0`), the unmodified autopoietic quadruped learned to discriminate an Active Edible Target from a physically identical Decoy Beacon at **`82.5%` pooled discrimination (`47` captures vs `10` decoys, `65.6%` mean win rate, `0` falls)** purely through 4 anonymous rein channels `s[10..13]`—and learned **inverted-polarity reins from birth** at **`90.0%` pooled discrimination (`36` captures vs `4` decoys, `sync_corr = -0.38`)**, versus **`52.4%` chance discrimination** with no rider (`u_g = 0`) and `0.000e+00` Active↔Decoy sensory difference.
2. **Symbiotic sensor division of labor is real (`A1_ambig` vs `A1_blind` vs `A2_no_rider`):** Removing strictly symmetric local antennas (`A1_blind`) still achieved **`68.8%` discrimination** via reins alone, but cut capture throughput by more than half (`22` vs `47` captures; `38.4%` vs `65.6%` win rate). Ambiguous local antennas cannot break semantic symmetry (`52.4%` alone), yet once the narrow-waist rider breaks symmetry, local antennas double execution speed by providing zero-lag local proximity reflexes.
3. **The coupled-oscillator timescale boundary and nonlinear middleware advantage are quantitatively real (`Symb-Bench 02`):** Across `57` runs spanning latencies $L \in \{0.10, 0.50, 1.00, 1.50\}\text{ s}$, pilot learning rate $\eta_P$ exhibits a sharp **inverted-U phase transition**: `eta = 0.12` (nonlinear coupling) achieved **`0 / 12` collapses** and **`39.0%` mean late win rate**, whereas frozen biased riders (`eta = 0.00`: `5/12` collapses, `26.5%`) and over-aggressive riders (`eta = 0.35`: `4/12` collapses, `25.5%`, `drift` exploding **`11.7×`** to `0.1277`) destabilized. Crucially, the **nonlinear hysteretic + anti-phase-inversion middleware beat raw linear coupling monotonically as delay grew**: **`+2.8 pp` at `0.50 s` → `+7.1 pp` at `1.00 s` → `+24.9 pp` at `1.50 s`** (`45.7%` vs `20.8%`, `>2×` win rate, `0/9` vs `2/9` collapses).
4. **Dock-time synchronized sleep consolidation decisively beat awake continuous playbook editing (`Symb-Bench 04`):** Under authentic asynchronous `1.0 Hz / 0.85 s` LLM latency, **awake episode-by-episode playbook rewriting (`LLM_L2_continuous`, `37.0` revisions/run) catastrophically collapsed on `2/3` seeds (`11.5%` late win rate)** because transient lag-induced negative `sync_corr` triggered false polarity inversions (`pb_steer_gain` flipping to `-0.55 / -0.66`). Restricting playbook distillation to **dock-time synchronized sleep boundaries (`LLM_L2_sleep_sync`, exactly `3.0` revisions/run)** eliminated all collapses (`0/3`), delivered **`3.2×` higher late win rate (`36.5%` vs `11.5%`)**, and achieved the **highest pooled semantic discrimination of any async LLM tier (`66.1%`, peaking at `80.0%` on `s101`)**. Mid-run LLM unplug (`INV-06`) produced **`0 / 3` post-unplug falls**.
5. **Mid-life physical trauma exposes both co-adaptation's necessity and Architecture A's structural ceiling (`Symb-Bench 03`):** Under Severed FL leg, Ice (`μ = 0.16`), and Heavy Payload (`+2.5 kg`), co-adaptation (`S1_coadapt`, **`40.4%` mean late win rate**, `wFL = 0.02` causal amputation detection) led all embodiment-agnostic arms (`S2_horse_only = 32.4%`; `S3_rider_only = 31.2%` with **`3/9` total `0.0%` collapses**). However, `S1_coadapt` trailed the morphology-hardcoded reference `S4_flat_trot` (`97.6%`, `2.3×` lower yaw jerk `708` vs `1643`), exhibited **symmetric-load drift-chasing** on Payload (`S2_horse_only 48.4% > S1_coadapt 40.9%`), and showed **plasticity interference** on strong seeds (`s202`). This cleanly triggers Paper 21's §8.2 branch gate into **Architecture B (`H-Metaphor` bidirectional skill-manifold blending)** as Paper 22 / World 10 before transferring to Stage 2 fine manipulation (`Demo 06`).

---

## 2. Verification & Invariant Audit Ledger

Before and after running all 126 benchmark runs, every hard architectural guardrail was machine-verified:

| Check | Command | Measured Result | Status |
|---|---|---|---|
| Black-Box Isolation (`INV-01 / INV-02`) | `python3 tests/verify_blackbox_leak.py` | `0` organism leaks, `0` world leaks across Worlds `01–07` + `symbiotic_quadruped` | **PASS** |
| Zero Target-Identity Leak Proof | `python3 tests/verify_demo09.py` `[1/5]` | Active ↔ Decoy swap `Observation.sensors` `max_diff = 0.000e+00` | **PASS** |
| Physics, Faults & `INV-06` Lease Decay | `python3 tests/verify_demo09.py` `[2/5]` | Yaw `L=+2.33 / R=-2.25 rad`; post-lease `\|u\| = 0.000` | **PASS** |
| Operator Interchangeability | `python3 tests/verify_demo09.py` `[3/5]` | `NoRider`, `ParametricSim`, `AsyncPlaybookLLM` all behind `BlackBoxAgent (M=4, K=14, P=4)` | **PASS** |
| Middleware & Pilots Py ↔ JS Parity | `python3 tests/verify_demo09.py` `[4/5]` | `max_err = 3.331e-16` | **PASS** |
| Mature 10d Checkpoint Py ↔ JS Parity | `python3 tests/verify_demo09.py` `[5/5]` | `trained_v41_archA_s101.json`: Plastic `4.66e-15` / Frozen `7.77e-16` | **PASS** |
| Prior Lineage Bit-Identity | `git status --short organism/ worlds/mujoco_quadruped/ demos/mujoco-quadruped/` + `verify_demo07.py` | Strictly empty diff (`0` bytes touched); Demo 07 `5/5` PASS | **PASS** |
| Physical Stability Across All 126 Runs | Aggregate across `B01–B04` | **`0 / 126` falls** (including amputation, ice, `+2.5 kg`, `1.5 s` delay, live unplug) | **PASS** |

---

## 3. Symb-Bench 01: Pure Structural Coupling ("Can a Blind Horse Learn the Reins?")

**Protocol:** Blank-slate unmodified `MVP-Full v4.1 (M=4, K=14, P=4)`, `train_days = 5` (`45,000` ticks, `rein_bridge_energy = 0.0`, curriculum `S0 → S4`), evaluated for `2` days (`18,000` ticks) locked at **Stage 3 (`360°` two-beacon: Active Edible Target vs physically identical Decoy Beacon)** at `0.25 s` period / `0.10 s` latency across seeds `101, 202, 303`.

| Arm | Description | Total Caps / Decoys / TO | Falls | Pooled Disc `cap/(cap+dec)` | Mean Win Rate | Mean `sync_corr` | Per-Seed Breakdown (`Train Stage → S3 Eval`) |
|---|---|---:|---:|---:|---:|---:|---|
| **`A1_ambig`** | Plastic `v4.1` + Reins + Ambiguous Antennas | **47 / 10 / 13** | 0 | **82.5%** | **65.6%** | `+0.13` | `s101: S1→11c/2d (61.1%)`, `s202: S4→24c/2d (85.7%)`, `s303: S2→12c/6d (50.0%)` |
| **`A3_inverted`** | Plastic `v4.1` + **Inverted Reins** (`-u_steer`) from Birth | **36 / 4 / 20** | 0 | **90.0%** | **55.5%** | **`-0.38`** | `s101: S1→6c/1d (37.5%)`, `s202: S4→8c/1d (44.4%)`, `s303: S3→22c/2d (84.6%)` |
| **`A1_blind`** | Plastic `v4.1` + Reins ONLY (`antenna_mode = off`) | 22 / 10 / 25 | 0 | **68.8%** | 38.4% | `-0.08` | `s101: S2→12c/1d (60.0%)`, `s202: S2→5c/6d (23.8%)`, `s303: S4→5c/3d (31.2%)` |
| **`A2_no_rider`** | Plastic `v4.1` + Ambiguous Antennas, **`u_g = 0`** | 11 / 10 / 29 | 0 | **52.4%** | 21.0% | `0.00` | `s101: S1→3c/2d (20.0%)`, `s202: S1→6c/8d (28.6%)`, `s303: S0→2c/0d (14.3%)` |
| **`A4_frozen`** | Frozen Blank-Slate `v4.1` + Reins | 0 / 0 / 39 | 0 | 0.0% | 0.0% | `0.00` | `s101: 0%`, `s202: 0%`, `s303: 0%` |

### Key Takeaways from `Symb-Bench 01`
- **Embodiment-Agnostic Structural Coupling Proven:** `A3_inverted` achieved **`90.0%` semantic discrimination** with cleanly negative causal correlation (`sync_corr = -0.38`: `-0.10`, `-0.59`, `-0.45` across the three seeds), proving the chassis never relies on any hardcoded sign convention for `s[10..13]`—it discovers whatever mapping stabilizes metabolic survival.
- **Zero-Leak Empirical Confirmation:** `A2_no_rider` hit `11` active targets vs `10` decoys (`52.4%`, statistically indistinguishable from a 50% coin flip), confirming empirically what `[1/5]` proved algebraically (`max_diff = 0.000e+00`).
- **Local Reflex + Narrow-Waist Synergy:** Comparing `A1_ambig` (`47` caps, `82.5%` disc) against `A1_blind` (`22` caps, `68.8%` disc) and `A2_no_rider` (`11` caps, `52.4%` disc) reveals super-additive synergy: **the narrow-waist rider supplies global semantic disambiguation while the chassis's symmetric local antennas supply zero-lag terminal homing**.
- **Shared Mature 10-Day Baseline for `B02–B04`:** Extending blank-slate `A1_ambig` training to `10` days (`90,000` ticks) produced mature horses across all three seeds before stress-testing: `s101` reached **Stage 4** (`61` caps / `5` decoys, `92.4%` training disc; exported as [`trained_v41_archA_s101.json`](../worlds/symbiotic_quadruped/checkpoints/trained_v41_archA_s101.json)), `s202` reached **Stage 4** (`80` caps / `4` decoys, `95.2%` disc; exported as [`trained_v41_archA_s202.json`](../worlds/symbiotic_quadruped/checkpoints/trained_v41_archA_s202.json) and set as Demo 09's default), and `s303` reached **Stage 3** (`50` caps / `15` decoys, `76.9%` disc).

### 3.2 Direct Causal Steering Probe & The `1/3` Seed-Lottery Failure Mode (Candid Audit)

Interactive human driving in Demo 09 exposed an essential nuance hidden by multi-seed aggregate win rates: **did every 10-day horse actually learn crisp, bidirectional rein steering, or did some seeds rely on local antenna homing plus weak online nudges?** To test this directly—and rule out any hidden pace-modulation ("hot/cold buzzer") shortcut—we ran two frozen-weight causal probes on all three 10-day checkpoints: (1) **10-second constant open-field holds** (`antenna_mode = off`, raw zero-latency reins) and (2) a **2-day Stage 3 ablation** separating `Full Pilot-Sim`, `Steer-Only` (`u_pace = +0.8` fixed), `Pace-Only` (`u_steer = 0` fixed), and `No-Rider` (`0, 0`):

| 10-Day Checkpoint | Open-Field `FULL LEFT (+1)` | Open-Field `FULL RIGHT (-1)` | Open-Field `NO RIDER (0)` | S3 `Full` (Frozen) | S3 `Steer-Only` (`u_pace=0.8`) | S3 `Pace-Only` (`u_steer=0`) | S3 `No-Rider` (`0, 0`) |
|---|---:|---:|---:|---|---|---|---|
| **`s202` (Demo 09 Default)** | **`+1.404 rad/s`** (`+0.16 m/s`) | **`+0.069 rad/s`** (`+0.02 m/s`) | `+0.463 rad/s` (`+0.18 m/s`) | **`16c/0d` (`100%` disc, `76.2%` wr)** | **`18c/1d` (`94.7%` disc, `85.7%` wr, `sync=+0.47`)** | `10c/11d` (`47.6%` chance) | `12c/16d` (`42.9%` chance) |
| **`s101` (Weak Seed)** | `-1.069 rad/s` (`-0.07 m/s`) | `-0.912 rad/s` (`-0.30 m/s`) | `-0.816 rad/s` (`-0.22 m/s`) | `6c/1d` (`85.7%` disc, `35.3%` wr) | `5c/1d` (`83.3%` disc, `31.2%` wr) | `3c/1d` (`20.0%` wr) | `0c/0d` (`0.0%` wr) |
| **`s303` (Weak Seed)** | `+0.029 rad/s` (`+0.40 m/s`) | `+0.060 rad/s` (`+0.39 m/s`) | `+0.065 rad/s` (`+0.41 m/s`) | `2c/0d` (`14.3%` wr) | `1c/0d` (`7.1%` wr) | `0c/0d` (`0.0%` wr) | `0c/0d` (`0.0%` wr) |

**Two critical conclusions from this probe:**
1. **No Pace-Buzzer Cheat (`s202` genuinely steers on `u_steer`):** On `s202`, freezing `u_pace = +0.8` (`Steer-Only`) achieved **`18` active captures vs `1` decoy (`94.7%` disc, `85.7%` wr, `sync = +0.47`)**, whereas freezing `u_steer = 0` (`Pace-Only`) dropped to **`47.6%` (`10c/11d`)**—indistinguishable from `No-Rider` (`42.9%`, `12c/16d`). In open field with zero antennas, `s202` exhibits a genuine **`1.335 rad/s` (`76°/s`) causal yaw shift** between Full Left (`+1.404 rad/s`) and Full Right (`+0.069 rad/s`).
2. **Severe Architecture A Seed Lottery (`1 / 3` Crisp Seeds) & Lopsided Turning:** Only **1 of 3 seeds (`s202`)** wired strong open-field steering into `s[10..13]`—and even `s202` remains strongly left-biased (`+1.404` left vs `+0.069` right, slow `0.16 m/s`). Meanwhile `s101` (which ended 10-day training at `sync = -0.20`) defaulted to a backwards clockwise circle (`-0.82` to `-1.07 rad/s`) unresponsive to direct human WASD input, and `s303` marched straight forward (`+0.40 m/s`) with near-zero open-field rein gain. Feeding 4 anonymous rein wires alongside 10 stronger local proprioceptive/antenna signals without an open-field rein-shaping phase or bidirectional skill-manifold modulation makes Architecture A **too fragile and seed-dependent for reliable teleoperation**.

---

## 4. Symb-Bench 02: Coupled-Oscillator Rate ($\eta_P$) × Latency ($L$) Phase Diagram

**Protocol:** Shared 10-day mature Arch-A horses (`s101, s202, s303`) paired with a deliberately mismatched/biased rider (`init_steer_gain = 0.75`, `init_steer_bias = +0.32`, `noise_std = 0.04`) on Stage 3 for `2` days (`18,000` ticks; Day 1 early vs Day 2 `late_wr`) across $\eta_P \in \{0.00, 0.03, 0.12, 0.35\}$ and round-trip latency $L \in \{0.10, 0.50, 1.00, 1.50\}\text{ s}$ (`48` nonlinear runs) plus a `raw` linear-coupling ablation at $\eta_P = 0.12$, $L \in \{0.50, 1.00, 1.50\}\text{ s}$ (`9` runs; `57` runs total).

### 4.1 Full Phase Diagram (`Mean Late Win Rate / Pooled Disc / Collapses / Pilot Drift`)

| Pilot Rate $\eta_P$ | `L = 0.10 s` | `L = 0.50 s` | `L = 1.00 s` | `L = 1.50 s` | **Marginal (`n = 12`)** |
|---|---|---|---|---|---|
| **`eta = 0.00`** (Frozen biased rider) | `36.6%` / `69.2%` (`1/3` coll) | `35.9%` / `56.0%` (`1/3` coll) | `24.4%` / `56.4%` (`1/3` coll) | `8.9%` / `44.8%` (`2/3` coll) | `late_wr = 26.5%`, `pdisc = 57.3%`, **`5/12` coll**, `drift = 0.0000` |
| **`eta = 0.03`** (Slow co-adaptation) | `35.1%` / **`77.8%`** (`1/3` coll) | `33.7%` / **`77.1%`** (`0/3` coll) | `33.0%` / `61.5%` (`0/3` coll) | `21.9%` / `46.5%` (`1/3` coll) | `late_wr = 30.9%`, **`pdisc = 65.0%`**, `2/12` coll, `drift = 0.0109` |
| **`eta = 0.12`** (**Goldilocks nonlinear**) | **`41.4%`** / `58.8%` (**`0/3`**) | **`33.8%`** / `55.9%` (**`0/3`**) | **`35.0%`** / `51.2%` (**`0/3`**) | **`45.7%`** / **`61.4%`** (**`0/3`**) | **`late_wr = 39.0%`**, `pdisc = 57.1%`, **`0/12` coll**, `drift = 0.0375` |
| **`eta = 0.35`** (Over-aggressive rider) | `16.7%` / `50.0%` (`2/3` coll, `drift=0.200`) | `29.2%` / `69.6%` (`1/3` coll, `drift=0.089`) | `26.7%` / `47.4%` (`1/3` coll, `drift=0.141`) | `29.6%` / `54.3%` (`0/3` coll, `drift=0.081`) | `late_wr = 25.5%`, `pdisc = 54.2%`, **`4/12` coll**, **`drift = 0.1277`** |

### 4.2 Nonlinear Hysteretic Middleware vs `raw` Linear Coupling ($\eta_P = 0.12$)

| Latency $L$ | `nonlinear` Middleware (`wr / late_wr / coll`) | `raw` Linear Coupling (`wr / late_wr / coll`) | **Nonlinear `late_wr` Advantage** |
|---:|---|---|---:|
| `0.50 s` | `32.7%` / `33.8%` / `0/3` | `37.0%` / `31.0%` / `0/3` | **`+2.8 pp`** |
| `1.00 s` | `33.8%` / `35.0%` / `0/3` | `33.5%` / `27.9%` / `1/3` | **`+7.1 pp`** |
| `1.50 s` | `41.5%` / **`45.7%`** / **`0/3`** | `21.1%` / `20.8%` / `1/3` | **`+24.9 pp` (`>2.2×`)** |
| **Pooled (`n = 9`)** | **`36.0%` / `38.2%` / `0/9` collapses** | **`30.6%` / `26.6%` / `2/9` collapses** | **`+11.6 pp` (`0/9` vs `2/9` collapses)** |

### Forensics from `Symb-Bench 02`
- **Inverted-U Coupled-Oscillator Law Verified:** Zero adaptation (`eta = 0.00`) cannot remove systematic rider bias as latency degrades (`late_wr` collapses from `36.6% → 8.9%`, `5/12` collapses). Fast adaptation (`eta = 0.35`) triggers classic **moving-target drift-chasing**: `drift_chase` explodes **`11.7×`** (`0.0109 → 0.1277`, reaching `0.200` at `L = 0.10 s`), crashing `late_wr` to `16.7%` at `L = 0.10 s` (`2/3` collapses). Slow-to-moderate co-adaptation (`eta = 0.03–0.12`) sits inside the stable timescale-separation corridor—with `eta = 0.03` maximizing precision (`65.0%` pooled disc) and `eta = 0.12` delivering **`0 / 12` collapses** across every latency tested.
- **Why Nonlinear Coupling Scales Monotonically with Delay:** Under `raw` linear coupling, stale `1.0–1.5 s` steering holds keep driving the quadruped past the target bearing into limit-cycle overshoots (`20.8%` late_wr at `1.50 s`). The nonlinear middleware's hysteretic authority $\lambda(t)$, anti-phase-inversion pulse decay, and contrastive `PHASE_LAG_PULSE_GENTLY` coaching attenuate stale commands automatically, expanding its advantage monotonically from **`+2.8 pp` (`0.50 s`) → `+7.1 pp` (`1.00 s`) → `+24.9 pp` (`1.50 s`)**.

---

## 5. Symb-Bench 03: Mid-Life Physical Trauma Under Active Symbiotic Teleop

**Protocol:** Mature 10-day Arch-A horses (`s101, s202, s303`) subjected abruptly to three mid-life physical faults on Stage 3 for `4` days (`36,000` ticks; Days 1–2 early vs Days 3–4 `late_wr`) at `0.35 s` period / `0.20 s` latency across `4` arms (`36` runs total):
- `S1_coadapt`: Plastic `v4.1` horse + adaptive rider (`eta_P = 0.10`).
- `S2_horse_only`: Plastic `v4.1` horse + frozen rider (`eta_P = 0.0`).
- `S3_rider_only`: Frozen `v4.1` horse + adaptive rider (`eta_P = 0.10`).
- `S4_flat_trot`: **Non-agnostic ceiling reference** — morphology-hardcoded diagonal trot CPG (`flat_trot_from_gamepad`, violates `INV-01`) + adaptive rider (`eta_P = 0.10`).

| Fault | Arm | Mean `wr` | Mean `late_wr` | Pooled Disc | Mean Yaw Jerk | Final `W_mot[FL]` | Collapses (`late_wr=0`) | Per-Seed `late_wr` (`s101 / s202 / s303`) |
|---|---|---:|---:|---:|---:|---:|---:|---|
| **Severed FL** (`gain=0`) | **`S1_coadapt`** | **40.3%** | **43.0%** | 68.6% | 1560 | **`0.02`** | 1/3 | **`68.2%` / `60.9%` / `0.0%`** |
| | `S2_horse_only` | 31.5% | 28.2% | 61.2% | 1556 | **`0.02`** | 1/3 | `45.5%` / `39.1%` / `0.0%` |
| | `S3_rider_only` | 36.6% | 36.3% | 70.9% | 1369 | `0.65` | 0/3 | `13.3%` / `67.9%` / `27.8%` |
| | `S4_flat_trot` *(INV-01 cheat)* | *96.7%* | *95.5%* | *96.8%* | *652* | *—* | *0/3* | *`97.0%` / `92.9%` / `96.5%`* |
| **Ice Floor** (`μ = 0.16`) | **`S1_coadapt`** | 27.8% | **37.2%** | 61.7% | 1410 | `0.70` | **0/3** | **`20.0%` / `52.6%` / `38.9%`** |
| | `S2_horse_only` | 22.8% | 20.6% | 50.0% | 1433 | `0.75` | 0/3 | `13.3%` / `26.3%` / `22.2%` |
| | `S3_rider_only` | 28.4% | 32.6% | 84.1% | 1055 | `0.65` | **1/3** | `18.8%` / `79.2%` / **`0.0%`** |
| | `S4_flat_trot` *(INV-01 cheat)* | *99.0%* | *98.1%* | *99.0%* | *267* | *—* | *0/3* | *`100.0%` / `100.0%` / `94.3%`* |
| **Payload** (`+2.5 kg`) | `S1_coadapt` | 38.8% | 40.9% | 57.0% | 1959 | `0.69` | **0/3** | `16.7%` / **`56.0%`** / **`50.0%`** |
| | **`S2_horse_only`** | **48.7%** | **48.4%** | 64.4% | 2064 | `0.74` | **0/3** | **`57.1%`** / `41.2%` / `46.9%` |
| | `S3_rider_only` | 26.1% | 24.6% | 92.3% | 1691 | `0.65` | **2/3** | **`0.0%`** / `73.9%` / **`0.0%`** |
| | `S4_flat_trot` *(INV-01 cheat)* | *98.7%* | *99.4%* | *98.7%* | *1205* | *—* | *0/3* | *`98.1%` / `100.0%` / `100.0%`* |
| **POOLED (`n = 9`)** | **`S1_coadapt`** | **35.6%** | **40.4%** | 61.6% | 1643 | — | **1/9** | **Best embodiment-agnostic arm** |
| | `S2_horse_only` | 34.3% | 32.4% | 60.3% | 1684 | — | 1/9 | `-8.0 pp` vs `S1_coadapt` |
| | `S3_rider_only` | 30.4% | 31.2% | 79.6% | 1371 | — | **3/9** | Catastrophic bimodal collapses |
| | `S4_flat_trot` *(INV-01 cheat)* | *98.1%* | *97.6%* | *98.3%* | *708* | *—* | *0/9* | Exposes Arch-A steering ceiling |

### Honest Forensics from `Symb-Bench 03`
1. **Causal Amputation Detection Works Under Active Teleop:** On Severed FL, Block 1's motor-efficacy diagonal `W_mot[FL]` collapsed from `~0.65 → 0.01–0.03` in every plastic horse (`S1_coadapt` and `S2_horse_only`), while staying blind at `0.57–0.76` in frozen `S3_rider_only`.
2. **Frozen Horses Suffer Catastrophic Bimodal Collapse (`3 / 9` at `0.0%`):** Without downstream chassis plasticity, `S3_rider_only` produced `0` captures on `s303` Ice, `s101` Payload, and `s303` Payload (and `13.3%` on `s101` FL). Plastic chassis (`S1_coadapt`, `S2_horse_only`) rescued `s303` Ice (`0.0% → 38.9%`), `s101` FL (`13.3% → 68.2%`), and both collapsed Payload seeds (`0.0% → 46.9–57.1%`).
3. **Asymmetric vs Symmetric Fault Discovery (A Non-Obvious Finding!):**
   - On **asymmetric / lateral-slip faults (Severed FL and Ice)**, co-adaptation (`S1_coadapt`) beat horse-only adaptation (`S2_horse_only`) decisively: **`+14.8 pp` on FL (`+22.3 pp` on Stage-4 seeds `s101+s202`: `64.6%` vs `42.3%`)** and **`+16.6 pp` on Ice (`37.2%` vs `20.6%`)**, with all 3 Ice seeds rising from early to late.
   - On **symmetric load trauma (`+2.5 kg` Payload)**, `S2_horse_only` outperformed `S1_coadapt` (`48.4%` vs `40.9%`), driven by `s101` (`57.1%` vs `16.7%`). Physically, `+2.5 kg` introduces zero yaw bias—it only slows the chassis until `W_mot` increases stride effort. When `S1_coadapt`'s rider aggressively tuned `k_steer` and `b_steer` during that transient stall, it introduced **moving-target drift-chasing** into a purely vertical-load recovery problem!
4. **Plasticity Interference on Strong Seeds (`s202`) & The `S4_flat_trot` Ceiling:** Notice that on `s202` (our strongest Stage-4 checkpoint, `95.2%` training disc), frozen-horse `S3_rider_only` scored `67.9% / 79.2% / 73.9%` across FL/Ice/Payload—higher than plastic `S1_coadapt` (`60.9% / 52.6% / 56.0%`), whereas on `s101` and `s303` freezing the horse caused total collapse (`0–13%`). Why? Because in **Architecture A**, rein commands enter as anonymous sensory pins coupled through slow associative cortex weights; under sudden trauma, online TD/Hebbian updates temporarily perturb the learned rein-to-steering association while searching for new leg coordination. Meanwhile, `S4_flat_trot` achieved `97.6%` with `2.3×` lower yaw jerk (`708` vs `1643`) solely because it has direct continuous gain modulation over the gait manifold. **This directly identifies what Architecture B must add:** preserving learned rein-steering skill manifolds during trauma via gated plasticity and bidirectional skill-manifold blending!

---

## 6. Symb-Bench 04: Asynchronous `Sim-LLM Proxy` (`1.0 Hz / 0.85 s`), Synchronized Sleep & `INV-06`

**Protocol & Transparency Note:** Shared 10-day mature Arch-A horses (`s101, s202, s303`) teleoperated by `AsyncPlaybookLLMPilot`—a **deterministic `1.0 Hz / 0.85 s` simulated LLM-playbook proxy** (zero external LLM API calls during the headless benchmark; formats the exact ~110-token `FPV_GOGGLES` JSON prompt packet and executes the Paper 21 `L0 / L1 / L2` playbook update rules, while live OpenAI/Gemini/OpenRouter/Ollama API connections are supported interactively in Demo 09 and via `make_openai_compatible_callback()` in `pilots.py`) on Stage 3 for `4` days (`36,000` ticks) across `6` arms (`18` runs total).

| Arm | Upstream Adaptation Mechanism | Mean `wr` | Mean `late_wr` | Pooled Disc | Avg Playbook Revisions | Chatter (Hz) | Collapses (`late_wr=0`) | Unplug Falls | Per-Seed `late_wr (disc)` |
|---|---|---:|---:|---:|---:|---:|---:|---:|---|
| `LLM_L0_static` | Static prompt, no HUD coaching | 17.6% | 12.3% | 62.2% | `0.0` | `0.14` | **2/3** | — | `s101: 0.0%`, `s202: 36.8% (64%)`, `s303: 0.0%` |
| `LLM_L1_hud` | Stateless live contrastive HUD | **35.7%** | **36.7%** | 48.4% | `0.0` | `0.16` | **0/3** | — | `s101: 44.4% (62%)`, `s202: 35.0% (50%)`, `s303: 30.8% (38%)` |
| `LLM_L2_continuous` | Awake episode-by-episode playbook | 17.8% | **11.5%** | 51.0% | **`37.0`** | `0.18` | **2/3** | — | `s101: 0.0%`, `s202: 34.5% (49%)`, `s303: 0.0%` |
| **`LLM_L2_sleep_sync`** | **Dock-time synchronized sleep** | 34.2% | **36.5%** | **66.1%** | **`3.0`** | **`0.14`** | **0/3** | — | **`s101: 52.6% (80%)`, `s202: 17.6% (68%)`, `s303: 39.1% (55%)`** |
| `LLM_L2_polarity_flip` | Rookie LLM starts inverted (`-1.20`) | 25.9% | 25.0% | 42.7% | `44.3` | `0.17` | 1/3 | — | `s101: 0.0%`, `s202: 39.3% (39%)`, `s303: 35.7% (44%)` |
| `INV06_midrun_unplug` | LLM severed dead at Day 2 (`t=300s`) | 28.1% | 17.0% | 48.7% | `18.7` | `0.10` | 1/3 | **`0 / 3`** | `0` falls post-unplug on all 3 seeds |

### The Standout Discovery: Why Awake `L2_continuous` Collapsed and `L2_sleep_sync` Won

Inspecting the saved `pilot_state` traces of `LLM_L2_continuous` vs `LLM_L2_sleep_sync` uncovered a textbook coupled-oscillator failure mechanism:

```mermaid
flowchart LR
    Lag["1.0 Hz / 0.85 s LLM Lag"] --> Dip["Transient Negative sync_corr"]
    Dip --> Awake["L2_continuous: Awake Episode Edits (29-53 revs)"]
    Dip --> Sleep["L2_sleep_sync: Dock-Time Daily Batch (3 revs)"]
    Awake --> Flip["False Polarity Flip (-0.55/-0.66) + Gain Starvation"]
    Flip --> Drift["Off-Arena Drift (21-43 m) · 11.5% late_wr · 2/3 Collapses"]
    Sleep --> Cool["Clean Gain Cooling (+1.45 to +0.99) + Decoy Margin (0.61-0.79)"]
    Cool --> Win["Zero False Flips · 36.5% late_wr · 66.1% Disc · 0/3 Collapses"]
```

- **Why `LLM_L2_continuous` Failed (`11.5%` late_wr, `2/3` collapses):** Rewriting persistent playbook rules after every single awake episode (`29–53` edits in 4 days) mistook transient `0.85 s` lag overshoots for inverted horse wiring—falsely flipping `pb_steer_gain` negative (`-0.66` on `s202`, `-0.55` on `s303`), clamping `pb_lag_damp = 0.55`, and starving `s[10..13]` of steering signal until `s101` and `s303` drifted `21–43 m` off-arena.
- **Why `LLM_L1_hud` Survived (`36.7%` late_wr, `0/3` collapses) Yet Lacked Semantic Precision (`48.4%` disc):** Stateless HUD damping (`0` cumulative revisions) prevented parameter drift and kept all 3 horses within `1.4–1.9 m` of the targets, but never updated its persistent `decoy_repel` margin (`0.25`) or baseline oversteer gain (`1.45`).
- **Why `LLM_L2_sleep_sync` Won (`36.5%` late_wr, **`66.1%` pooled disc**, `0/3` collapses):** Consolidating the LLM's Episodic Playbook **only when the autopoietic chassis enters its daily dock/sleep replay boundary** (`3` batch distillations instead of `37` awake thrashing edits) averaged out single-episode lag noise. Across all 3 seeds, `pb_steer_gain` converged cleanly from `+1.45 → +0.988` with **zero false polarity inversions**, `pb_lag_damp` settled at `0.42`, and `pb_decoy_margin` rose to `0.61–0.79`—boosting pooled semantic discrimination **`+17.7 pp` above `LLM_L1_hud`** (peaking at **`80.0%` disc and `52.6%` late_wr on `s101`**) and **`3.2×` above `LLM_L2_continuous`**.
- **Self-Discovery of Genuine Polarity Inversion & `INV-06` Safety:** When a rookie LLM genuinely began with inverted polarity (`LLM_L2_polarity_flip`, `-1.20`), `s202` detected the inversion purely from Goggles `sync_corr` and flipped its playbook back to `+0.58` (`39.3%` late_wr), while `s303` co-adapted to `35.7%` late_wr (`1/3` collapsed on `s101`). Severing the LLM mid-run at Day 2 (`INV06_midrun_unplug`) triggered smooth lease decay to `u_g = 0` with **`0 / 3` post-unplug falls**.

---

## 7. `Symb-Bench 05` Branch-Gate Verdict: Architecture A vs Architecture B (`H-Metaphor`)

In [Paper 21 §8.2](../paper/Symbiotic_Two_Robot_Teleop_Narrow_Waist_CoAdaptation.md), we defined explicit empirical criteria for deciding whether Architecture A alone suffices or whether **Architecture B (`H-Metaphor` bidirectional action/skill-manifold blending with stability-gated authority $\lambda_{\text{safe}}(t)$)** is empirically warranted before transferring to Stage 2 fine manipulation (`Demo 06` 7-DoF 3-Finger Rig):

| Paper 21 Gate Criterion | Measured Architecture A Result | Gate Status |
|---|---|---|
| Structural coupling beats chance & proves `0` leakage | `82.5%` (`A1_ambig`) and `90.0%` (`A3_inverted`) vs `52.4%` (`A2_no_rider`); `0.000e+00` swap diff; `s202` Steer-Only `94.7%` vs Pace-Only `47.6%` | **PASSED** |
| Coupled-oscillator stability corridor + nonlinear middleware gain | `eta = 0.12`: `0/12` collapses; nonlinear beats `raw` by `+24.9 pp` at `L = 1.50 s` | **PASSED** |
| Synchronized sleep beats awake playbook updates + `INV-06` unplug safety | `L2_sleep_sync`: `3.2×` late_wr over `L2_continuous`, `66.1%` disc, `0/3` collapses, `0/3` unplug falls | **PASSED** |
| **Escalation Trigger 1:** Async `1.0 Hz / 0.85 s` win-rate & yaw-jerk ceiling | `36.5%` late_wr (`1.0 Hz / 0.85 s`) vs `65.6–85.7%` low-latency; yaw jerk `1643–1833` vs `708` (`2.3×` higher) | **TRIGGERED → Arch B** |
| **Escalation Trigger 2:** Trauma plasticity interference & symmetric-load drift-chasing | `S1_coadapt` (`40.4%`) beat `S2`/`S3` overall but trailed `S4_flat_trot` (`97.6%`), suffered `s202` plasticity interference vs frozen `S3`, and `s101` payload drift-chasing | **TRIGGERED → Arch B** |
| **Escalation Trigger 3:** `1/3` Seed-Lottery & Asymmetric Open-Field Steering Authority | Only `1/3` mature seeds (`s202`) learned strong open-field rein steering (and still left-biased: `+1.40` vs `+0.07 rad/s`), while `s101` and `s303` failed to bind `s[10..13]` symmetrically to yaw | **TRIGGERED → Arch B** |

### Concrete Architectural Next Steps for Paper 22 / World 10 (Architecture B)
1. **Bidirectional Skill-Manifold Blending (Keeping `INV-01` Intact):** Instead of hardcoding quadruped kinematics like `S4_flat_trot`, let the chassis expose an **embodiment-agnostic emergent motor-primitive subspace** (e.g., online PCA / directional efficacy vectors learned by Block 1 `W_mot` & Block 5 reflexes) that the middleware gently biases via stability-gated $\lambda_{\text{safe}}(t)$, eliminating the `1/3` seed lottery and `2.3×` yaw-jerk penalty while preserving zero morphology hardcoding.
2. **Stability-Gated Plasticity & Fault-Type-Aware Rider Damping:** Gate pilot bias adaptation (`b_steer`) on detected yaw-asymmetry rather than raw speed loss so symmetric-load faults (`+2.5 kg` Payload) do not induce moving-target drift-chasing while the horse recalibrates stride effort.
3. **Sleep-Synchronized `L2` Playbook + Real Frontier LLM Evaluation:** Promote `LLM_L2_sleep_sync` (dock-time consolidation + live `L1` stateless HUD damping during awake operation) to the permanent default upstream adaptation law and benchmark against real live LLM/VLM APIs alongside the deterministic proxy.
4. **Stage 2 Transfer (`dexterity` Namesake):** Once Architecture B lifts async `1.0 Hz / 0.85 s` quadruped win rate above `70%`, delivers symmetric bidirectional open-field steering across `3/3` seeds, and cuts yaw jerk toward `< 1000` without violating `INV-01`, transfer the narrow-waist + sleep-synced Playbook + skill-manifold middleware directly onto the `Demo 06` 7-DoF 3-Finger Manipulation Rig (`u_g = [grasp_force, rotate_torque, release_bias]`).

---

## 8. Reproduction Commands

```bash
# 1. Black-box isolation & Demo 09 5-part parity verification (machine-epsilon Py <-> JS)
python3 tests/verify_blackbox_leak.py
python3 tests/verify_demo09.py

# 2. Symb-Bench 01 (5-day blank-slate structural coupling, 5 arms x 3 seeds)
OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 python3 tests/bench_symbiotic_teleop.py \
  --suite b01 --seeds 101,202,303 --train-days 5 --eval-days 2 --workers 4 \
  --ckpt-cache-dir /tmp/archA_ckpts --out /tmp/symb_b01_results.json

# 3. Mature 10-day shared Arch-A horses + Symb-Bench 03 (Mid-Life Physical Trauma)
OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 python3 tests/bench_symbiotic_teleop.py \
  --suite b03 --seeds 101,202,303 --train-days 10 --eval-days 4 --workers 4 \
  --ckpt-cache-dir /tmp/archA_mature_ckpts \
  --save-ckpt worlds/symbiotic_quadruped/checkpoints/trained_v41_archA_s101.json \
  --out /tmp/symb_b03_results.json

# 4. Symb-Bench 04 (Async 1 Hz / 0.85 s Pilot-LLM L0/L1/L2 + Sleep Sync + INV-06)
OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 python3 tests/bench_symbiotic_teleop.py \
  --suite b04 --seeds 101,202,303 --eval-days 4 --workers 4 \
  --ckpt-cache-dir /tmp/archA_mature_ckpts --out /tmp/symb_b04_results.json

# 5. Symb-Bench 02 (Coupled-Oscillator eta_P x L Phase Diagram + raw linear ablation)
OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 python3 tests/bench_symbiotic_teleop.py \
  --suite b02 --seeds 101,202,303 --eval-days 2 --workers 4 \
  --ckpt-cache-dir /tmp/archA_mature_ckpts --out /tmp/symb_b02_results.json
```
