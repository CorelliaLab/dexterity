"""Interchangeable Narrow-Waist Pilots (Plane 1) for World 09 Symbiotic Two-Robot Teleop.

Every pilot sees ONLY `GogglesFrame` and emits ONLY `GamepadCommand(u_steer, u_pace)`.
This guarantees strict Human ~= LLM ~= Synthetic operator interchangeability:
1. `NoRiderPilot`           : Zero reins (INV-06 unplug & 50% chance ceiling control).
2. `ParametricSimPilot`     : Tunable steering gain/bias/inversion, noise, and online
                              adaptation rate `eta_pilot` for coupled-oscillator sweeps
                              (Symb-Bench 01, 02, 03).
3. `AsyncPlaybookLLMPilot`  : Authentic asynchronous low-Hz semantic pilot implementing
                              the three Paper 21 upstream adaptation tiers:
                              - Tier L0: Static rule-of-thumb prompt (zero adaptation)
                              - Tier L1: Live contrastive middleware HUD responsiveness
                              - Tier L2: Persistent Episodic Pilot Playbook (continuous or
                                         dock-time synchronized sleep consolidation)
                              plus an optional `LiveHTTPVLMBackend` hook for connecting
                              any OpenAI/Gemini-compatible frontier API live.
"""

from __future__ import annotations

from dataclasses import dataclass, field
import json
import math
import urllib.request
from typing import Any, Callable, Dict, List, Optional

from .world import GamepadCommand, GogglesFrame, Mulberry32, _clamp


class NarrowWaistPilot:
    """Minimal narrow-waist operator protocol (identical for Human, Sim, and LLM)."""

    def act(self, goggles: GogglesFrame) -> GamepadCommand:
        raise NotImplementedError

    def on_episode_outcome(self, outcome: str, goggles: GogglesFrame) -> None:
        pass

    def on_sleep_cycle(self) -> None:
        pass

    def get_pilot_state(self) -> Dict[str, Any]:
        return {}


class NoRiderPilot(NarrowWaistPilot):
    """Unplugged / hands-off pilot emitting strictly zero reins (INV-06 control)."""

    def act(self, goggles: GogglesFrame) -> GamepadCommand:
        return GamepadCommand(0.0, 0.0)

    def get_pilot_state(self) -> Dict[str, Any]:
        return {"kind": "no_rider"}


# =============================================================================
# 1. Parametric Synthetic Learner (`Pilot-Sim` for Coupled-Oscillator Sweeps)
# =============================================================================


@dataclass
class ParametricSimPilotConfig:
    seed: int = 101
    init_steer_gain: float = 1.05      # Positive = normal, negative = inverted reins
    init_steer_bias: float = 0.0       # Initial constant steering offset error
    init_pace_gain: float = 0.90       # Baseline forward urge
    eta_pilot: float = 0.0             # Online pilot adaptation rate (0 = frozen rider)
    noise_std: float = 0.0             # Additive Gaussian command tremor
    decoy_repel: float = 0.45          # Steering repulsion away from decoy if close ahead
    use_coaching_cues: bool = True     # Respond to middleware contrastive HUD cues
    drift_log_window: int = 40


class ParametricSimPilot(NarrowWaistPilot):
    """Parametric co-adaptive pilot exposing explicit learning rate `eta_pilot`."""

    def __init__(self, config: Optional[ParametricSimPilotConfig] = None) -> None:
        self.config = config or ParametricSimPilotConfig()
        self._rng = Mulberry32(self.config.seed ^ 0x5A17B3)
        self.k_steer: float = float(self.config.init_steer_gain)
        self.b_steer: float = float(self.config.init_steer_bias)
        self.k_pace: float = float(self.config.init_pace_gain)
        # Online estimate of effective chassis yaw-per-rein-unit sensitivity (g_hat)
        self.g_hat: float = 1.10 if self.k_steer >= 0.0 else -1.10
        self._prev_cmd: Optional[GamepadCommand] = None
        self._prev_bearing: Optional[float] = None
        self._param_delta_sum: float = 0.0
        self._param_updates: int = 0
        self._recent_k: List[float] = []

    def act(self, goggles: GogglesFrame) -> GamepadCommand:
        # 1. Online upstream pilot adaptation using ONLY public GogglesFrame kinematics
        eta = float(self.config.eta_pilot)
        if eta > 0.0 and self._prev_cmd is not None and not goggles.pain_flag:
            u_prev = self._prev_cmd.u_steer
            wz = goggles.yaw_rate
            # (a) Estimate chassis steering sensitivity g_hat: wz ~= g_hat * u_prev + bias_phys
            if abs(u_prev) > 0.15:
                err_g = wz - self.g_hat * u_prev
                self.g_hat = _clamp(self.g_hat + 0.35 * eta * err_g * u_prev, -2.5, 2.5)
                if abs(self.g_hat) < 0.25:
                    self.g_hat = 0.25 if self.g_hat >= 0.0 else -0.25

            # (b) Desired yaw rate toward target vs realized yaw rate -> adapt k_steer & b_steer
            desired_wz = _clamp(1.25 * goggles.target_bearing, -1.35, 1.35)
            wz_err = desired_wz - wz
            sign_g = 1.0 if self.g_hat >= 0.0 else -1.0
            old_k, old_b = self.k_steer, self.b_steer
            # Trim steering bias to cancel systematic drift (e.g. leg injury or initial bias)
            self.b_steer = _clamp(self.b_steer + 0.28 * eta * sign_g * wz_err, -0.75, 0.75)
            # Tune steering gain smoothly using normalized bearing
            b_norm = _clamp(goggles.target_bearing, -1.2, 1.2)
            if abs(b_norm) > 0.12:
                self.k_steer = _clamp(self.k_steer + 0.40 * eta * sign_g * wz_err * b_norm, -2.0, 2.0)

            delta = abs(self.k_steer - old_k) + abs(self.b_steer - old_b)
            self._param_delta_sum += delta
            self._param_updates += 1
            self._recent_k.append(self.k_steer + self.b_steer)
            if len(self._recent_k) > self.config.drift_log_window:
                self._recent_k.pop(0)

        # 2. Compute narrow-waist 2-knob command from GogglesFrame
        bearing = goggles.target_bearing
        # Gently steer away from decoy if decoy sits directly along our line of travel
        decoy_bias = 0.0
        if (
            goggles.decoy_bearing is not None
            and goggles.decoy_dist is not None
            and goggles.decoy_dist < 1.15
            and abs(goggles.decoy_bearing) < 0.75
        ):
            repel_dir = -1.0 if goggles.decoy_bearing >= 0.0 else 1.0
            decoy_bias = repel_dir * self.config.decoy_repel * (1.15 - goggles.decoy_dist)

        raw_steer = self.k_steer * math.tanh(1.15 * bearing) + self.b_steer + decoy_bias
        # Pace knob: brisk when aligned, calmer on sharp turns so chassis doesn't overshoot
        align_factor = max(0.0, math.cos(_clamp(bearing, -math.pi, math.pi)))
        raw_pace = self.k_pace * (0.30 + 0.70 * align_factor)

        # Optional contrastive HUD cue response
        if self.config.use_coaching_cues:
            cue = goggles.coaching_cue
            if cue == "CAPSIZE_CAUTION":
                raw_steer *= 0.35
                raw_pace = -0.35
            elif cue in ("OVERSTEER_LEFT_EASE_REIN", "OVERSTEER_RIGHT_EASE_REIN"):
                raw_steer *= 0.60
            elif cue == "PHASE_LAG_PULSE_GENTLY":
                raw_steer *= 0.65
            elif cue == "STALL_BOOST_PACE":
                raw_pace = min(1.0, raw_pace + 0.25)

        if self.config.noise_std > 0.0:
            raw_steer += self._rng.gaussian() * self.config.noise_std
            raw_pace += self._rng.gaussian() * self.config.noise_std * 0.5

        cmd = GamepadCommand(
            u_steer=_clamp(raw_steer, -1.0, 1.0),
            u_pace=_clamp(raw_pace, -1.0, 1.0),
        )
        self._prev_cmd = cmd
        self._prev_bearing = bearing
        return cmd

    def get_pilot_state(self) -> Dict[str, Any]:
        drift_osc = 0.0
        if len(self._recent_k) >= 6:
            diffs = [abs(self._recent_k[i] - self._recent_k[i - 1]) for i in range(1, len(self._recent_k))]
            drift_osc = sum(diffs) / len(diffs)
        return {
            "kind": "parametric_sim",
            "k_steer": round(self.k_steer, 4),
            "b_steer": round(self.b_steer, 4),
            "g_hat": round(self.g_hat, 4),
            "drift_chase": round(drift_osc, 5),
            "updates": self._param_updates,
        }


# =============================================================================
# 2. Asynchronous Episodic-Playbook LLM / VLM Pilot (`Pilot-LLM` L0 / L1 / L2)
# =============================================================================


@dataclass
class PlaybookRule:
    """Compact body-specific operational heuristic learned without weight updates."""

    key: str
    value: float
    confidence: float
    note: str


@dataclass
class AsyncPlaybookLLMConfig:
    tier: str = "L2"                    # "L0" (static), "L1" (live HUD), "L2" (Episodic Playbook)
    sleep_sync_only: bool = False       # If True, consolidate playbook ONLY on dock/sleep boundary
    seed: int = 101
    init_polarity_error: bool = False   # Stress test: rookie LLM starts with wrong rein polarity/gain
    init_oversteer: float = 1.35        # Rookie LLM tends to over-command hard bangs at 1 Hz
    live_llm_callback: Optional[Callable[[str], Optional[Dict[str, float]]]] = None


def format_goggles_prompt(goggles: GogglesFrame, playbook_notes: List[str]) -> str:
    """Compact ~110-token Narrow-Waist HUD prompt usable by any frontier LLM/VLM."""
    dec_str = (
        f"decoy_bearing={goggles.decoy_bearing:+.2f}rad decoy_dist={goggles.decoy_dist:.2f}m"
        if goggles.decoy_bearing is not None and goggles.decoy_dist is not None
        else "decoy=none"
    )
    rules_txt = "; ".join(playbook_notes) if playbook_notes else "none yet"
    return (
        f"FPV_GOGGLES t={goggles.sim_time:.1f}s stage=S{goggles.stage} | "
        f"target_bearing={goggles.target_bearing:+.2f}rad target_dist={goggles.target_dist:.2f}m | "
        f"{dec_str} | speed={goggles.speed_fwd:+.2f}m/s yaw_rate={goggles.yaw_rate:+.2f}rad/s | "
        f"foot_load={[round(x, 2) for x in goggles.foot_load]} weak_leg={goggles.suspected_weak_leg or 'none'} | "
        f"sync={goggles.sync_corr:+.2f} lag={goggles.sync_lag_s:.2f}s lambda={goggles.lambda_auth:.2f} | "
        f"cue={goggles.coaching_cue} | PLAYBOOK=[{rules_txt}] | "
        f"Respond JSON {{\"u_steer\": [-1,1], \"u_pace\": [-1,1]}}."
    )


def make_openai_compatible_callback(
    api_url: str,
    api_key: str,
    model: str,
    timeout_s: float = 4.0,
) -> Callable[[str], Optional[Dict[str, float]]]:
    """Zero-dependency HTTP adapter for connecting a live frontier LLM to the Narrow-Waist port."""

    def _call(prompt: str) -> Optional[Dict[str, float]]:
        payload = json.dumps({
            "model": model,
            "temperature": 0.1,
            "max_tokens": 60,
            "messages": [
                {
                    "role": "system",
                    "content": (
                        "You are teleoperating a 4-legged autopoietic robot through FPV goggles and a "
                        "2-knob gamepad. Output ONLY valid JSON {\"u_steer\": float, \"u_pace\": float} "
                        "where +u_steer pulls left rein (CCW) and +u_pace urges forward."
                    ),
                },
                {"role": "user", "content": prompt},
            ],
        }).encode("utf-8")
        req = urllib.request.Request(
            api_url,
            data=payload,
            headers={
                "Content-Type": "application/json",
                "Authorization": f"Bearer {api_key}",
            },
            method="POST",
        )
        try:
            with urllib.request.urlopen(req, timeout=timeout_s) as resp:
                body = json.loads(resp.read().decode("utf-8"))
                txt = body["choices"][0]["message"]["content"]
                start = txt.find("{")
                end = txt.rfind("}")
                if start != -1 and end > start:
                    obj = json.loads(txt[start : end + 1])
                    return {"u_steer": float(obj.get("u_steer", 0.0)), "u_pace": float(obj.get("u_pace", 0.5))}
        except Exception:
            return None
        return None

    return _call


class AsyncPlaybookLLMPilot(NarrowWaistPilot):
    """Asynchronous semantic pilot with Paper 21's L0 / L1 / L2 upstream adaptation ladder.

    - Tier L0: Static rookie prompt rules (tends to over-bang steering at 0.5-1.5 Hz lag,
      ignores contrastive cues, never updates playbook).
    - Tier L1: Reads live middleware `coaching_cue` to dampen oversteer, avoid decoys, and
      pulse commands under lag, with no cross-episode memory.
    - Tier L2: Maintains a compact **Episodic Pilot Playbook** (learned steering gain,
      lag-anticipation damping, somatic-drift trim, decoy avoidance margin) distilled
      either continuously per episode or strictly during synchronized dock-time sleep!
    """

    def __init__(self, config: Optional[AsyncPlaybookLLMConfig] = None) -> None:
        self.config = config or AsyncPlaybookLLMConfig()
        self._rng = Mulberry32(self.config.seed ^ 0x71B09)
        self.tier: str = str(self.config.tier).upper()
        self.sleep_sync_only: bool = bool(self.config.sleep_sync_only)

        # Playbook parameters (explicit human-readable operational rules)
        init_pol = -1.0 if self.config.init_polarity_error else 1.0
        self.pb_steer_gain: float = init_pol * float(self.config.init_oversteer)
        self.pb_steer_trim: float = 0.0
        self.pb_lag_damp: float = 0.0       # Predictive yaw-rate damping (learned via playbook!)
        self.pb_decoy_margin: float = 0.25  # Decoy repulsion learned from decoy touches
        self.pb_pace_base: float = 0.85

        # Session friction buffer (pending reflection logs for L2 / sleep distillation)
        self._friction_log: List[Dict[str, Any]] = []
        self._episode_yaw_errs: List[float] = []
        self._episode_oversteers: int = 0
        self._episode_lag_events: int = 0
        self._episode_weak_leg: Optional[str] = None
        self._episode_signed_drift: float = 0.0
        self._prev_cmd: Optional[GamepadCommand] = None
        self._last_prompt: str = ""
        self.playbook_revisions: int = 0
        self.sleep_distillations: int = 0

    def get_playbook_notes(self) -> List[str]:
        if self.tier != "L2":
            return []
        notes = [
            f"steer_gain={self.pb_steer_gain:+.2f}",
            f"trim={self.pb_steer_trim:+.2f}",
            f"lag_damp={self.pb_lag_damp:.2f}",
            f"decoy_repel={self.pb_decoy_margin:.2f}",
        ]
        if self._episode_weak_leg:
            notes.append(f"watch_asym={self._episode_weak_leg}")
        return notes

    def _distill_playbook(self) -> None:
        if self.tier != "L2" or not self._friction_log:
            return
        n = len(self._friction_log)
        avg_sync = sum(r["sync_corr"] for r in self._friction_log) / n
        avg_lag = sum(r["sync_lag_s"] for r in self._friction_log) / n
        tot_over = sum(r["oversteers"] for r in self._friction_log)
        tot_dec = sum(1 for r in self._friction_log if r["outcome"] == "decoy")
        tot_to = sum(1 for r in self._friction_log if r["outcome"] == "timeout")
        avg_drift = sum(r["signed_drift"] for r in self._friction_log) / n

        # Rule 1: Flip polarity if persistently anti-correlated
        if avg_sync < -0.25 and abs(self.pb_steer_gain) > 0.2:
            self.pb_steer_gain = -0.85 * math.copysign(1.0, self.pb_steer_gain)

        # Rule 2: Reduce oversteer bangs and increase lag-predictive damping under async lag
        if tot_over >= 1 or avg_lag >= 0.45 or tot_to >= 1:
            mag = max(0.55, abs(self.pb_steer_gain) * 0.88)
            self.pb_steer_gain = math.copysign(mag, self.pb_steer_gain)
            self.pb_lag_damp = _clamp(self.pb_lag_damp + 0.14, 0.0, 0.55)

        # Rule 3: Strengthen decoy repulsion after decoy hits
        if tot_dec >= 1:
            self.pb_decoy_margin = _clamp(self.pb_decoy_margin + 0.18, 0.25, 0.95)

        # Rule 4: Calibrate gentle somatic trim if horse exhibits persistent directional drift
        # (Auto-decays toward 0 if horse NREM/NLMS heals the pull — prevents stale fossilization!)
        if abs(avg_drift) > 0.12:
            self.pb_steer_trim = _clamp(self.pb_steer_trim + 0.15 * avg_drift, -0.45, 0.45)
        else:
            self.pb_steer_trim *= 0.80

        self._friction_log.clear()
        self.playbook_revisions += 1

    def on_episode_outcome(self, outcome: str, goggles: GogglesFrame) -> None:
        if self.tier != "L2":
            return
        self._friction_log.append({
            "outcome": outcome,
            "sync_corr": goggles.sync_corr,
            "sync_lag_s": goggles.sync_lag_s,
            "oversteers": self._episode_oversteers,
            "lag_events": self._episode_lag_events,
            "signed_drift": self._episode_signed_drift,
            "weak_leg": self._episode_weak_leg,
        })
        self._episode_oversteers = 0
        self._episode_lag_events = 0
        self._episode_signed_drift = 0.0
        if not self.sleep_sync_only:
            self._distill_playbook()

    def on_sleep_cycle(self) -> None:
        if self.tier == "L2" and self.sleep_sync_only and self._friction_log:
            self._distill_playbook()
            self.sleep_distillations += 1

    def act(self, goggles: GogglesFrame) -> GamepadCommand:
        self._last_prompt = format_goggles_prompt(goggles, self.get_playbook_notes())

        # Optional live frontier LLM/VLM backend via HTTP callback
        if self.config.live_llm_callback is not None:
            res = self.config.live_llm_callback(self._last_prompt)
            if res is not None:
                cmd = GamepadCommand(
                    u_steer=_clamp(float(res.get("u_steer", 0.0)), -1.0, 1.0),
                    u_pace=_clamp(float(res.get("u_pace", 0.5)), -1.0, 1.0),
                )
                self._prev_cmd = cmd
                return cmd

        # Track episode friction statistics for L2 reflection
        cue = goggles.coaching_cue
        if cue in ("OVERSTEER_LEFT_EASE_REIN", "OVERSTEER_RIGHT_EASE_REIN"):
            self._episode_oversteers += 1
        if cue == "PHASE_LAG_PULSE_GENTLY":
            self._episode_lag_events += 1
        if goggles.suspected_weak_leg:
            self._episode_weak_leg = goggles.suspected_weak_leg
        # Estimate signed directional drift when trying to go straight
        if abs(goggles.target_bearing) < 0.35:
            drift_sample = _clamp(goggles.target_bearing - 0.35 * goggles.yaw_rate, -1.0, 1.0)
            self._episode_signed_drift = 0.85 * self._episode_signed_drift + 0.15 * drift_sample

        bearing = goggles.target_bearing
        # Predictive lead/lag compensation (only active in L2 once learned in playbook)
        eff_bearing = bearing - (self.pb_lag_damp * goggles.yaw_rate if self.tier == "L2" else 0.0)

        # Decoy avoidance term
        dec_bias = 0.0
        if (
            goggles.decoy_bearing is not None
            and goggles.decoy_dist is not None
            and goggles.decoy_dist < 1.25
            and abs(goggles.decoy_bearing) < 0.80
        ):
            repel = self.pb_decoy_margin if self.tier == "L2" else 0.20
            dec_dir = -1.0 if goggles.decoy_bearing >= 0.0 else 1.0
            dec_bias = dec_dir * repel * (1.25 - goggles.decoy_dist)

        if self.tier == "L0":
            # Static rookie LLM: coarse bang-like quantization, ignores coaching cues
            u_s = math.tanh(self.config.init_oversteer * bearing) * (-1.0 if self.config.init_polarity_error else 1.0)
            u_s = round(u_s * 2.0) / 2.0  # Coarse discrete-feeling token quantization
            u_p = 0.85 if abs(bearing) < 1.2 else 0.35
        else:
            gain = self.pb_steer_gain if self.tier == "L2" else (
                -self.config.init_oversteer if self.config.init_polarity_error else 0.95
            )
            trim = self.pb_steer_trim if self.tier == "L2" else 0.0
            u_s = gain * math.tanh(1.10 * eff_bearing) + trim + dec_bias
            u_p = self.pb_pace_base * (0.28 + 0.72 * max(0.0, math.cos(_clamp(bearing, -math.pi, math.pi))))

            # Live Tier L1 / L2 contrastive HUD mediation
            if cue == "CAPSIZE_CAUTION":
                u_s *= 0.30
                u_p = -0.35
            elif cue in ("OVERSTEER_LEFT_EASE_REIN", "OVERSTEER_RIGHT_EASE_REIN"):
                u_s *= 0.55
            elif cue == "PHASE_LAG_PULSE_GENTLY":
                u_s *= 0.58
            elif cue == "DECOY_RISK_STEER_AWAY" and goggles.decoy_bearing is not None:
                u_s += (-0.55 if goggles.decoy_bearing >= 0.0 else 0.55)
            elif cue == "STALL_BOOST_PACE":
                u_p = min(1.0, u_p + 0.25)

        cmd = GamepadCommand(
            u_steer=_clamp(u_s, -1.0, 1.0),
            u_pace=_clamp(u_p, -1.0, 1.0),
        )
        self._prev_cmd = cmd
        return cmd

    def get_pilot_state(self) -> Dict[str, Any]:
        return {
            "kind": f"async_llm_{self.tier}",
            "sleep_sync_only": self.sleep_sync_only,
            "pb_steer_gain": round(self.pb_steer_gain, 3),
            "pb_steer_trim": round(self.pb_steer_trim, 3),
            "pb_lag_damp": round(self.pb_lag_damp, 3),
            "pb_decoy_margin": round(self.pb_decoy_margin, 3),
            "playbook_revisions": self.playbook_revisions,
            "sleep_distillations": self.sleep_distillations,
            "last_prompt": self._last_prompt,
        }
