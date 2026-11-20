"""Standalone Verification Suite: X-Band SAR Backprojection & DRFM False-Scene Injection."""

from __future__ import annotations

import sys
import unittest
from pathlib import Path

import numpy as np

REPO_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO_ROOT / "src"))

from aegis_sar import PointScatterer, SARConfig, sar_backprojection_image, simulate_sar_raw


class TestSARImagingAndDRFMDeception(unittest.TestCase):
    def test_sar_backprojection_and_drfm_false_scene_injection(self) -> None:
        cfg = SARConfig(num_pulses=48, aperture_m=90.0)
        real_pt = [PointScatterer(az_m=-10.0, rng_m=-6.0, reflectivity=1.0)]
        decoy_pt = [PointScatterer(az_m=+12.0, rng_m=+8.0, reflectivity=1.0)]

        az_grid = np.linspace(-20.0, 20.0, 81)
        rng_grid = np.linspace(-16.0, 16.0, 65)
        rng = np.random.default_rng(11)

        raw, tx, r0_s = simulate_sar_raw(
            real_pt, cfg, drfm_decoy_scatterers=decoy_pt, drfm_jsr_db=6.0, drfm_adc_bits=8, snr_db=20.0, rng=rng
        )
        img = sar_backprojection_image(raw, tx, cfg, r0_s, az_grid, rng_grid)

        pk_r, pk_a = np.unravel_index(int(np.argmax(img)), img.shape)
        self.assertAlmostEqual(float(az_grid[pk_a]), +12.0, delta=1.5)
        self.assertAlmostEqual(float(rng_grid[pk_r]), +8.0, delta=1.5)

        idx_a = int(np.argmin(np.abs(az_grid - (-10.0))))
        idx_r = int(np.argmin(np.abs(rng_grid - (-6.0))))
        self.assertGreater(float(img[idx_r, idx_a]), -12.0)


if __name__ == "__main__":
    unittest.main()
