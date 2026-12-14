"""Python MuJoCo 4.1.0 implementation of World 07 (Bio-Quadruped)."""

from .world import (
    LESSONS,
    MujocoQuadrupedConfig,
    MujocoQuadrupedWorld,
    scripted_trot_actuators,
)

__all__ = [
    "LESSONS",
    "MujocoQuadrupedConfig",
    "MujocoQuadrupedWorld",
    "scripted_trot_actuators",
]
