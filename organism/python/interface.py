"""Strict zero-cheat Black-Box Organism <-> World interface types and proxy."""

from __future__ import annotations

import math
from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional, Protocol


@dataclass(frozen=True)
class PortConfig:
    """Anonymous port handshake between a blind world and an embodiment-agnostic organism."""

    num_actuators: int
    num_sensors: int
    num_proprio: int
    dt: float = 1.0 / 60.0
    seed: int = 42

    def __post_init__(self) -> None:
        if self.num_actuators < 1:
            raise ValueError("num_actuators must be >= 1")
        if self.num_sensors < 1:
            raise ValueError("num_sensors must be >= 1")
        if self.num_proprio < 1:
            raise ValueError("num_proprio must be >= 1")
        if not (math.isfinite(self.dt) and self.dt > 0.0):
            raise ValueError("dt must be a finite positive float")


@dataclass(frozen=True)
class Observation:
    """Per-tick anonymous sensory and physiological input from World -> Organism."""

    dt: float
    sensors: List[float]
    proprio: List[float]
    absorbed_energy: float = 0.0
    pain: float = 0.0
    damage: float = 0.0
    strain: float = 0.0
    circadian_phase: Optional[float] = None


@dataclass(frozen=True)
class Action:
    """Per-tick anonymous effector drive vector from Organism -> World."""

    actuators: List[float] = field(default_factory=list)


class OrganismProtocol(Protocol):
    config: PortConfig

    def step(self, obs: Observation) -> Action: ...

    def inspect(self) -> Dict[str, Any]: ...


class BlackBoxAgent:
    """Opaque wrapper passed to test-bench worlds.

    Enforces the zero-cheat boundary: exposes ONLY `port_config` and `step(obs) -> Action`.
    Internal organism attributes and `inspect()` are strictly hidden from world code.
    """

    __slots__ = ("_inner", "_port_config")

    def __init__(self, organism: OrganismProtocol) -> None:
        self._inner = organism
        self._port_config = organism.config

    @property
    def port_config(self) -> PortConfig:
        return self._port_config

    def step(self, obs: Observation) -> Action:
        if len(obs.sensors) != self._port_config.num_sensors:
            raise ValueError(
                f"Expected {self._port_config.num_sensors} sensors, got {len(obs.sensors)}"
            )
        if len(obs.proprio) != self._port_config.num_proprio:
            raise ValueError(
                f"Expected {self._port_config.num_proprio} proprio channels, got {len(obs.proprio)}"
            )
        action = self._inner.step(obs)
        # Return a fresh clamped copy so world mutations cannot corrupt organism buffers.
        clamped = [
            -1.0 if v < -1.0 else (1.0 if v > 1.0 else float(v))
            for v in action.actuators
        ]
        return Action(actuators=clamped)
