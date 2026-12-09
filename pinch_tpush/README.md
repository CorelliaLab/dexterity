# Dexterity — 2-Agent Coupled Pinch-and-Carry Simulation

A 2-agent bimanual variant of [`CorelliaLab/curious_tpush`](https://github.com/CorelliaLab/curious_tpush) where **two zero-oracle curious fingers** share a 2D workspace with a rigid T-block (or unseen `L`, `C`, `U`, `I` shapes) and learn to **pinch the object and carry it cooperatively into the goal zone** — comparing **Minimal Hand Bus Coupling** side-by-side against **Uncoupled Visual-Only** and **Naive Independent** agents.

- **Live 60 FPS Simulation (GitHub Pages):** https://corellialab.github.io/dexterity/

## Why Minimal Coupling Matters

Two purely visual, uncoupled agents in the same workspace often drift into **adversarial fighting** — grabbing misaligned corners that cancel each other's torque, kicking the block away before the partner arrives, or firing competing twists near the goal pad.

`Dexterity` adds a minimal, zero-oracle **Hand Intent Bus** (`view.partnerSignal`) between the two fingers while keeping **zero shape geometry, zero contact/pinch/gust oracles, and zero private-weight sharing**:

1. **Coupled Hand Bus (Arenas A & B):**
   - **Anchor / Complement Role Negotiation:** One finger commits as `ANCHOR` on a wall-clear, core-centered, goal-aligned face (exploring fresh faces if bored without a clean antipodal pair); the `COMPLEMENT` finger selects the collinear antipodal face (`opp = -(n_A · n_B)`, minimizing shear moment arm) or runs a targeted antipodal poke across from Anchor.
   - **Synchronized Wait-for-Pinch Handshake:** The first finger to arrive holds soft light contact (`R_PUSH + 0.010 m`) instead of kicking the block away while its partner orbits into position.
   - **Shared Consensus Twist + Compliant Bilateral Pinch:** Both fingers blend their proposed target twists `(vx, vy, ω)` into one agreed twist and execute Raibert–Craig hybrid normal-squeeze / tangential-velocity carry with leading-finger compliance, an upper proprioceptive force-relief valve (preventing crushing deadlocks), and critically damped landing capture.
   - **Online Coupling Trust Gate:** Each finger continuously verifies its partner's physical behavior against its broadcast intent via online RLS `Partner Surprise` and stall detection. If Partner B is sabotaged (`Partner B: REVERSED`), trust automatically drops (`100% → 1%`) and the healthy finger gracefully decouples.
   - **Optional Shared Touch Map Toggle:** Live checkbox fuses both fingers' touch-discovered surface maps into a single somatosensory map (100% learned from their own physical bumps).
2. **Uncoupled Visual-Only (Arena C — Partner-as-World-Dynamics RLS):** Each finger models its partner purely from externally observed kinematics and residual object acceleration without any shared intent bus.
3. **Naive Independent (Arena D — Blind to Partner):** Two single-agent minds dropped together without modeling each other — exhibiting heavy adversarial fighting, tripping (`24.3` trips/run), deadlocks, and partner-toward-goal shoves.

## 6-Seed Verified Benchmark (`node verify.js`, 200 s / run)

- **Static Zero-Oracle Leak Guard:** **PASS** (`0` violations across `24` forbidden shape, contact/pinch/gust, and direct agent-mind tokens inside `sim.js` agent code).

| Scenario (6 seeds, 200 s each) | Goals (Full `≥78%`) | Pinch Solves | Pinch Time / Carry | Fights (Count / Time) | Deadlocks | Trips | Overshoots | Shoves |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **A. Coupled Hand Bus + Textbook** *(Sparse, Coop Mat)* | **`17.50`** (`4.50`, Ch. `4.17`) | **`100%`** | `76.1 s` / `24.1 m` | `53.7` (`25.2 s`) | `1.17` (`2.3 s`) | `3.2` | `4.2` | `1.00` |
| **B. Coupled Hand Bus — Unstructured** *(Oracle Goal)* | **`9.50`** (`9.50`) | **`9.50`** | **`77.6 s`** / **`18.7 m`** | **`39.5` (`11.8 s`)** | **`0.50` (`0.4 s`)** | **`2.2`** | **`6.5`** | **`0.50`** |
| **C. Uncoupled Visual-Only** *(Partner RLS, Oracle)* | `6.50` (`6.50`) | `6.33` | `29.2 s` / `9.1 m` | `62.3` (`19.1 s`) | `0.17` (`1.6 s`) | `3.7` | `12.3` | `1.00` |
| **D. Naive Independent** *(Blind, Oracle Goal)* | `1.00` (`1.00`) | `0.83` | `29.6 s` / `12.8 m` | `75.2` (`37.1 s`) | `0.67` (`2.1 s`) | **`24.3`** | `3.8` | **`2.00`** |
| **E. Coupled + 15s Physical Coach → Solo** *(Sparse)* | **`14.17`** (`14.17`) | **`100%`** | **`109.0 s`** / **`27.2 m`** | `51.3` (`27.3 s`) | `1.50` (`2.2 s`) | **`1.0`** | `8.5` | `0.33` |
| **F. Coupled on Pure Planar Tabletop** *(No Micro-Lift)* | **`10.33`** (`10.33`) | **`100%`** | `91.3 s` / `20.9 m` | `45.3` (`20.5 s`) | `2.17` (`2.8 s`) | `2.8` | `10.5` | `0.83` |
| **G. Coupled + Partner B Reversed at `t=100s`** *(Trust Gate)* | **`9.33`** (`9.33`) | `9.33` | `78.7 s` / `18.7 m` | `39.0` (`12.8 s`) | `0.67` (`0.6 s`) | `3.3` | `5.8` | `0.17` |

- Comparing identical unstructured conditions (**B vs C vs D**), the minimal **Coupled Hand Bus** delivers **+46% more full goals than Visual-Only (`9.50` vs `6.50`)** and **9.5× more than Naive (`1.00`)**, **2.7× more active pinch time (`77.6 s` vs `29.2 s`)**, **−38% fight time vs Visual-Only / −68% vs Naive**, **−47% landing overshoots vs Visual-Only**, and **−91% fewer trips vs Naive**.
- In **Scenario G**, when Partner B's motors suddenly invert and rotate `25°` at `t = 100 s`, the online **Coupling Trust Gate** detects `100%` peak Partner Surprise and drops coupling trust from **`100% → 1%`**, auto-decoupling safely while still scoring `9.33` full goals.

## Running Locally

```bash
# Run static zero-oracle leak guard + 7-scenario multi-seed verification suite
node verify.js

# Serve the interactive simulation locally
python3 -m http.server 8000
```

## Files

- [`index.html`](index.html) — Live 60 FPS 2×2 & Focus simulation sandbox + Dual-Mind Hand-Coupling & Pathology Inspector.
- [`sim.js`](sim.js) — 2-agent soft-finger pinch physics, minimal Hand Bus coupling, Trust Gate, external physical coach, 5-chapter bimanual textbook, and zero-oracle curious agents.
- [`verify.js`](verify.js) — Automated Zero-Oracle Static Leak Guard + 7-scenario multi-seed coupling comparison benchmark.
- [`.github/workflows/pages.yml`](.github/workflows/pages.yml) — GitHub Actions workflow deploying the simulation to GitHub Pages on push to `main`.

## License

MIT ([`LICENSE`](LICENSE))
