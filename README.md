# Dexterity — 2-Agent Curious Pinch-and-Carry Simulation

A decentralized bimanual variant of [`CorelliaLab/curious_tpush`](https://github.com/CorelliaLab/curious_tpush) where **two independent, zero-oracle curious agents** share a 2D workspace with a rigid T-block (or unseen `L`, `C`, `U`, `I` shapes) and learn to **pinch the object and carry it cooperatively into the goal zone**.

- **Live 60 FPS Simulation (GitHub Pages):** https://corellialab.github.io/dexterity/

## What This Simulation Tests

Two completely independent curious controllers (`Agent A` and `Agent B`) operate in the same physical arena with **zero telepathy, zero centralized planner, zero shape geometry, and zero contact/pinch oracles**:

1. **Naive Independent Agents (Arena C — Blind to Partner):** Two single-agent minds dropped together without modeling each other. They converge on the same push spots, collide/trip (`24.3` trips/run), deadlock squeezing opposite sides, block each other, and occasionally shove each other toward the goal pad (`2.0` partner-toward-goal shoves/run).
2. **Partner-as-World-Dynamics (Arenas A, B, D — Online Coupled RLS):** Each agent treats the other agent's externally observed kinematics + residual object acceleration as **world dynamics**:
   - Fits an online 3-feature RLS predictor of its partner's local velocity (`PinchG`, `CarryG`, `Persistence`), tracking `Partner Surprise` whenever the partner's dynamics shift.
   - Disambiguates partner collisions from solid object geometry so partner bumps don't corrupt its touch-built `bumpGrid`.
   - Discovers cooperative mobility gain (`LiftEst`) online from acceleration residuals when opposing pinches engage.
   - Plans coupled bimanual rollouts (`simulateBimanualPush`) that naturally split onto opposing sides, close into a friction-cone pinch, and execute Raibert-Craig hybrid normal-squeeze / tangential-velocity carry + torque-couple rotation into the goal zone.
3. **Physical Bimanual Coaching (Arena B & `Coach Pinch 15s` button):** An external physical teacher guides both bumpers (never touching internal weights) for 15 seconds so both sparse-reward agents experience opposing pinch-carries and goal rewards organically, then releases them to operate solo.

## 6-Seed Verified Benchmark (`node verify.js`, 200 s / run)

- **Static Zero-Oracle & Decentralization Leak Guard:** **PASS** (`0` violations across `24` forbidden shape, contact/pinch/gust, and telepathy tokens inside `sim.js` agent code).

| Scenario (6 seeds, 200 s each) | Goals (Full `≥78%`) | Pinch Solves | Pinch Time / Carry | Learned `LiftEst` | Deadlocks | Trips | Block | Goal-Shoves |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **A. Partner-Dynamics + Textbook** *(Sparse, Coop Mat)* | `12.0` (`1.0`, Ch. `3.17`) | `83.7%` | `32.9 s` / `17.7 m` | `1.59×` | `0.33` (`0.9 s`) | `3.2` | `0.1 s` | `0.50` |
| **B. 15s Physical Coach → Solo** *(Sparse, Coop Mat)* | `4.67` (`4.67`) | **`100%`** | `36.8 s` / `13.4 m` | `1.76×` | `0.33` (`0.2 s`) | `3.2` | `0.0 s` | `1.17` |
| **C. Naive Independent Baseline** *(Blind, Oracle Goal)* | `1.00` (`1.00`) | `29.2%` | `29.6 s` / `12.8 m` | `1.00×` | `0.67` (`2.1 s`) | **`24.3`** | `0.8 s` | **`2.00`** |
| **D. Unstructured Partner-Dynamics** *(Oracle Goal, Coop Mat)* | `4.67` (`4.67`) | **`100%`** | `32.2 s` / `11.0 m` | `1.63×` | **`0.00`** | `3.7` | `0.1 s` | `0.83` |
| **E. Pure Planar Tabletop** *(No Micro-Lift, Oracle Goal)* | `4.50` (`4.50`) | `94.8%` | `30.2 s` / `10.2 m` | `1.05×` | **`0.00`** | `5.2` | `0.0 s` | `1.33` |
| **F. Partner B Reversed at `t=100s`** *(Online Partner Shift)* | `2.67` (`2.67`) | **`100%`** | `17.6 s` / `6.1 m` | `1.40×` | `0.17` (`0.1 s`) | `2.8` | `0.0 s` | `0.33` |

In **Scenario F**, when Partner B's motors suddenly invert and rotate `25°` at `t = 100 s`, Agent A's partner prediction error spikes (`79%` peak Partner Surprise) and re-converges online from `0.094` pre-shift down to `0.043` post-shift.

## Running Locally

```bash
# Run static leak guard + 6-scenario multi-seed verification suite
node verify.js

# Serve the interactive simulation locally
python3 -m http.server 8000
```

## Files

- [`index.html`](index.html) — Live 60 FPS 2×2 & Focus simulation sandbox + Dual-Mind Partner-Dynamics & Pathology Inspector.
- [`sim.js`](sim.js) — 2-agent soft-finger pinch physics, external physical coach, 5-chapter bimanual textbook, and zero-oracle decentralized curious agents.
- [`verify.js`](verify.js) — Automated Zero-Oracle & Decentralization Static Leak Guard + 6-scenario benchmark runner.
- [`.github/workflows/pages.yml`](.github/workflows/pages.yml) — GitHub Actions workflow deploying the simulation to GitHub Pages on push to `main`.

## License

MIT ([`LICENSE`](LICENSE))
