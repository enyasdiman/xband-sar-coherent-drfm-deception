"""2D Stripmap/Spotlight SAR Simulator, Time-Domain Backprojection, & DRFM False-Scene Injection."""

from __future__ import annotations

from dataclasses import dataclass
from typing import List, Optional, Sequence, Tuple

import numpy as np

from aegis_core import C_LIGHT, add_awgn, apply_fractional_delay, generate_lfm_chirp, matched_filter
from aegis_drfm import quantize_complex_drfm


@dataclass
class SARConfig:
    """X-Band SAR imaging radar parameters (~1.0 m range & cross-range resolution)."""

    fc_hz: float = 10.0e9
    bandwidth_hz: float = 150.0e6     # 150 MHz -> c/(2B) = 1.0 m range resolution
    pulse_width_s: float = 2.0e-6
    fs_hz: float = 200.0e6            # 200 MSPS complex baseband
    r0_m: float = 4000.0              # Scene center slant range (m)
    platform_vel_mps: float = 150.0   # SAR platform velocity (m/s)
    aperture_m: float = 120.0         # Synthetic aperture length (m) -> ~0.5 m azimuth res
    num_pulses: int = 96              # Slow-time aperture pulses

    @property
    def wavelength_m(self) -> float:
        return C_LIGHT / self.fc_hz

    @property
    def az_positions_m(self) -> np.ndarray:
        return np.linspace(-0.5 * self.aperture_m, 0.5 * self.aperture_m, self.num_pulses)


@dataclass
class PointScatterer:
    """2D SAR scene point scatterer relative to scene center (0, r0_m)."""

    az_m: float            # Cross-range / azimuth position (m)
    rng_m: float           # Ground/slant range offset relative to r0_m (m)
    reflectivity: float = 1.0


def make_aircraft_target(
    center_az_m: float = 0.0,
    center_rng_m: float = 0.0,
    scale: float = 1.0,
    reflectivity: float = 1.0,
) -> List[PointScatterer]:
    """Generate a recognizable multi-scatterer fighter aircraft silhouette in (az, rng)."""
    # Local coordinates (az, rng) in meters: fuselage along rng, swept wings along az
    pts = [
        # Nose to tail fuselage
        (0.0, -8.0, 1.2),
        (0.0, -4.5, 1.0),
        (0.0, -1.0, 1.1),
        (0.0, +2.5, 1.0),
        (0.0, +6.0, 1.1),
        (0.0, +9.0, 1.2),
        # Swept left & right main wings
        (-3.0, +0.5, 1.0),
        (-6.0, +2.0, 1.0),
        (-9.0, +3.5, 1.1),
        (+3.0, +0.5, 1.0),
        (+6.0, +2.0, 1.0),
        (+9.0, +3.5, 1.1),
        # Horizontal tail stabilizers
        (-3.5, +8.5, 0.9),
        (+3.5, +8.5, 0.9),
    ]
    return [
        PointScatterer(
            az_m=center_az_m + az * scale,
            rng_m=center_rng_m + rng * scale,
            reflectivity=amp * reflectivity,
        )
        for az, rng, amp in pts
    ]


def simulate_sar_raw(
    scatterers: Sequence[PointScatterer],
    sar_cfg: SARConfig,
    rng_window_half_m: float = 40.0,
    drfm_decoy_scatterers: Optional[Sequence[PointScatterer]] = None,
    drfm_jsr_db: float = 4.0,
    drfm_adc_bits: int = 8,
    drfm_blanket_jsr_db: Optional[float] = None,
    snr_db: float = 15.0,
    rng: Optional[np.random.Generator] = None,
) -> Tuple[np.ndarray, np.ndarray, float]:
    """Synthesize 2D SAR raw phase history (num_pulses x n_fast) + optional DRFM deception.

    Returns:
        (raw_cube, tx_pulse, r_start_m)
    """
    gen = rng if rng is not None else np.random.default_rng(42)
    tx_pulse = generate_lfm_chirp(sar_cfg.fs_hz, sar_cfg.pulse_width_s, sar_cfg.bandwidth_hz, up=True)
    r_start_m = sar_cfg.r0_m - rng_window_half_m
    r_span_m = 2.0 * rng_window_half_m
    n_fast = int(np.ceil((2.0 * r_span_m / C_LIGHT) * sar_cfg.fs_hz)) + len(tx_pulse) + 64

    az_pos = sar_cfg.az_positions_m
    raw = np.zeros((sar_cfg.num_pulses, n_fast), dtype=np.complex128)

    # Pre-quantize DRFM stored waveform once (coherent pulse capture)
    drfm_pulse = quantize_complex_drfm(0.95 * tx_pulse, bits=drfm_adc_bits)
    drfm_pulse = drfm_pulse / (np.max(np.abs(drfm_pulse)) + 1e-12)
    jam_scale = float(10.0 ** (drfm_jsr_db / 20.0))

    for m, x_p in enumerate(az_pos):
        row = np.zeros(n_fast, dtype=np.complex128)

        # 1. Real scene scatterers
        for sc in scatterers:
            r_inst = float(np.hypot(sar_cfg.r0_m + sc.rng_m, x_p - sc.az_m))
            delay_samp = (2.0 * (r_inst - r_start_m) / C_LIGHT) * sar_cfg.fs_hz
            if delay_samp >= 0.0:
                phase = np.exp(-1j * 4.0 * np.pi * r_inst / sar_cfg.wavelength_m)
                row += sc.reflectivity * phase * apply_fractional_delay(tx_pulse, delay_samp, out_len=n_fast)

        # 2. DRFM Coherent False-Scene / Decoy Target Injection
        if drfm_decoy_scatterers:
            for dsc in drfm_decoy_scatterers:
                r_decoy = float(np.hypot(sar_cfg.r0_m + dsc.rng_m, x_p - dsc.az_m))
                delay_samp = (2.0 * (r_decoy - r_start_m) / C_LIGHT) * sar_cfg.fs_hz
                if delay_samp >= 0.0:
                    phase = np.exp(-1j * 4.0 * np.pi * r_decoy / sar_cfg.wavelength_m)
                    row += (
                        jam_scale
                        * dsc.reflectivity
                        * phase
                        * apply_fractional_delay(drfm_pulse, delay_samp, out_len=n_fast)
                    )

        # 3. Optional DRFM Deceptive Barrage / Blanket Jamming
        if drfm_blanket_jsr_db is not None:
            b_amp = float(10.0 ** (drfm_blanket_jsr_db / 20.0))
            # Random-phase DRFM barrage across the scene window
            sigma = b_amp / np.sqrt(2.0)
            row += sigma * (gen.standard_normal(n_fast) + 1j * gen.standard_normal(n_fast))

        raw[m, :] = add_awgn(row, snr_db=snr_db, signal_power=1.0, rng=gen)

    return raw, tx_pulse, r_start_m


def sar_backprojection_image(
    raw_cube: np.ndarray,
    tx_pulse: np.ndarray,
    sar_cfg: SARConfig,
    r_start_m: float,
    az_grid_m: np.ndarray,
    rng_grid_m: np.ndarray,
) -> np.ndarray:
    """Form a 2D focused SAR image (dB) via exact Time-Domain Backprojection (TDBP).

    Returns:
        img_db of shape (len(rng_grid_m), len(az_grid_m)).
    """
    # 1. Range compression via matched filter
    rc = matched_filter(raw_cube, tx_pulse, normalize=True)
    n_pulses, n_fast = rc.shape

    # Apply azimuth Hann window for clean cross-range sidelobes
    az_win = np.hanning(n_pulses)
    az_win = az_win / np.mean(az_win)

    az_pos = sar_cfg.az_positions_m
    AZ, RNG = np.meshgrid(az_grid_m, rng_grid_m)  # shape: (n_rng, n_az)
    R_abs = sar_cfg.r0_m + RNG

    img = np.zeros_like(AZ, dtype=np.complex128)
    k_phase = 4.0 * np.pi / sar_cfg.wavelength_m
    samp_per_m = 2.0 * sar_cfg.fs_hz / C_LIGHT

    for m in range(n_pulses):
        dist = np.hypot(R_abs, az_pos[m] - AZ)
        idx_f = (dist - r_start_m) * samp_per_m
        # Linear interpolation on range-compressed profile
        idx0 = np.floor(idx_f).astype(np.int64)
        frac = idx_f - idx0
        valid = (idx0 >= 0) & (idx0 < n_fast - 1)
        idx0_c = np.clip(idx0, 0, n_fast - 2)

        row = rc[m, :]
        interp_val = (1.0 - frac) * row[idx0_c] + frac * row[idx0_c + 1]
        img += np.where(valid, az_win[m] * interp_val * np.exp(1j * k_phase * dist), 0.0)

    mag_db = 20.0 * np.log10(np.abs(img) + 1e-12)
    return mag_db - float(np.max(mag_db))
