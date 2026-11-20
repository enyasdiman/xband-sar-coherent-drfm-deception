"""AEGIS-DRFM Extension 5: SAR / ISAR Imaging Radar & DRFM False-Scene Deception."""

from .sar_engine import (
    PointScatterer,
    SARConfig,
    make_aircraft_target,
    sar_backprojection_image,
    simulate_sar_raw,
)

__all__ = [
    "SARConfig",
    "PointScatterer",
    "make_aircraft_target",
    "simulate_sar_raw",
    "sar_backprojection_image",
]
