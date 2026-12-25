"""Geometric pupil throughput; lengths mm, field angles degrees. Original code."""
import argparse
import json
from pathlib import Path
import numpy as np


def throughput(distance, exit_radius=5.0, eye_radius=2.0):
    """Two disk intersection / eye disk area, assuming uniform irradiance."""
    d = np.asarray(distance, dtype=float)
    R, r = float(exit_radius), float(eye_radius)
    if not (np.isfinite(R) and np.isfinite(r) and R > 0 and r > 0):
        raise ValueError('Pupil radii must be finite and positive')
    if np.any(~np.isfinite(d)) or np.any(d < 0):
        raise ValueError('Distances must be finite and nonnegative')
    # Containment and disjoint cases avoid the singular d=0 lens formula.
    out = np.where(d <= abs(R-r), min(R, r)**2 / r**2, 0.0)
    partial = (d > abs(R-r)) & (d < R+r)
    q = d[partial]
    # Sum the two circular sectors, then subtract their triangles.
    a = np.arccos(np.clip((q*q+r*r-R*R)/(2*q*r), -1, 1))
    b = np.arccos(np.clip((q*q+R*R-r*r)/(2*q*R), -1, 1))
    triangle = np.sqrt(np.maximum(0, (-q+r+R)*(q+r-R)*(q-r+R)*(q+r+R)))
    out[partial] = (r*r*a + R*R*b - triangle/2)/(np.pi*r*r)
    return np.clip(out, 0, 1)


def worst_field(x, y, exit_radius=5.0, eye_radius=2.0, dz=5.0):
    """Minimum throughput over continuous +/-20 by +/-15 degree field.

    At axial displacement dz from the design exit-pupil plane, a collimated
    field bundle shifts by dz*tan(theta). The farthest field corner sets
    minimum overlap; this is exact for this ideal circular-bundle model.
    """
    a, b = np.tan(np.deg2rad([20., 15.]))
    sx, sy = np.abs(dz)*a, np.abs(dz)*b
    d = np.hypot(np.abs(x)+sx, np.abs(y)+sy)
    return throughput(d, exit_radius, eye_radius)


def metrics(radius, spacing=0.02):
    axis = np.linspace(-10, 10, round(20/spacing)+1)
    x, y = np.meshgrid(axis, axis)
    v = worst_field(x, y, radius)
    center = worst_field(axis, 0, radius) >= .8
    width = float(np.ptp(axis[center])) if center.any() else 0.0
    return {'exit_radius_mm': radius, 'eye_radius_mm': 2., 'dz_mm': 5.,
            'field_degrees': [40, 30], 'threshold': .8,
            'horizontal_centerline_width_mm': width,
            'sampled_eyebox_area_mm2': float(np.sum(v >= .8)*spacing**2),
            'target_rectangle_mm': [6, 4],
            'target_worst_throughput': float(worst_field(3., 2., radius)),
            'target_pass': bool(worst_field(3., 2., radius) >= .8),
            'grid_spacing_mm': spacing}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--exit-radius', type=float, default=7., help='candidate exit pupil radius in mm')
    p.add_argument('--out', type=Path, default=Path('results'))
    args = p.parse_args()
    # Validation is shared with the physical model.
    throughput(0., args.exit_radius)
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    from matplotlib.patches import Rectangle
    args.out.mkdir(parents=True, exist_ok=True)
    radii = [5., args.exit_radius]
    records = [metrics(R) for R in radii]
    axis = np.linspace(-8, 8, 401)
    x, y = np.meshgrid(axis, axis)
    fig, axs = plt.subplots(1, 3, figsize=(14, 4.5), layout='constrained')
    for ax, R, rec in zip(axs[:2], radii, records):
        v = worst_field(x, y, R)
        im = ax.pcolormesh(x, y, v, vmin=0, vmax=1, shading='auto', cmap='viridis')
        if v.min() < .8 < v.max():
            ax.contour(x, y, v, levels=[.8], colors='white', linewidths=1.5)
        ax.add_patch(Rectangle((-3,-2), 6, 4, fill=False, edgecolor='red', linestyle='--', linewidth=1.5))
        ax.set(xlabel='Pupil x [mm]', ylabel='Pupil y [mm]', aspect='equal',
               title=f'Exit radius {R:g} mm | target {"PASS" if rec["target_pass"] else "FAIL"}')
    fig.colorbar(im, ax=axs[:2], label='Worst-field geometric throughput [fraction]')
    for R in radii:
        axs[2].plot(axis, worst_field(axis, 0, R), label=f'R={R:g} mm')
    axs[2].axhline(.8, color='black', linestyle=':', label='80% requirement')
    axs[2].axvspan(-3, 3, color='red', alpha=.08, label='Target x range')
    axs[2].set(xlabel='Pupil x at y=0 [mm]', ylabel='Worst-field throughput [fraction]', ylim=(0,1.05))
    axs[2].legend(fontsize=8)
    fig.suptitle('Synthetic ground truth: eye radius 2 mm; axial offset 5 mm; field 40° × 30°\nWhite contour: 80% eyebox boundary | Red rectangle: required 6 × 4 mm pupil travel', fontsize=11)
    fig.savefig(args.out/'visibility.png', dpi=160)
    plt.close(fig)
    (args.out/'metrics.json').write_text(json.dumps(records, indent=2)+'\n')
    print(json.dumps(records, indent=2))


if __name__ == '__main__':
    main()
