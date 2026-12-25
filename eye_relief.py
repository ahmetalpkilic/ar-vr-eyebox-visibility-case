"""Lab 2: axial fit tolerance of the fixed 7 mm exit pupil; lengths mm."""
import argparse
import json
from pathlib import Path
import numpy as np
from eyebox import throughput, worst_field


def axial_limit():
    """Continuous bound for all points in the 6 x 4 mm target rectangle."""
    # Invert overlap first; 60 bisections make numerical error negligible.
    lo, hi = 5., 9.
    for _ in range(60):
        mid = (lo + hi)/2
        if throughput(mid, 7., 2.) >= .8:
            lo = mid
        else:
            hi = mid
    d80 = (lo + hi)/2
    a, b = np.tan(np.deg2rad([20., 15.]))
    # (3+a*z)^2 + (2+b*z)^2 = d80^2, z=abs(axial offset).
    A, B, C = a*a+b*b, 2*(3*a+2*b), 13-d80*d80
    return float((-B+np.sqrt(B*B-4*A*C))/(2*A))


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--offset', type=float, default=6., help='axial fit offset [mm]')
    p.add_argument('--out', type=Path, default=Path('results'))
    args = p.parse_args()
    if not np.isfinite(args.offset):
        p.error('offset must be finite')
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    from matplotlib.patches import Rectangle
    args.out.mkdir(parents=True, exist_ok=True)
    limit = axial_limit()
    offsets = [0., 5., args.offset]
    records = [{'offset_mm': z, 'target_worst_throughput': float(worst_field(3, 2, 7, dz=z)),
                'target_pass': bool(worst_field(3, 2, 7, dz=z) >= .8)} for z in offsets]
    result = {'exit_radius_mm': 7., 'eye_radius_mm': 2., 'field_degrees': [40, 30],
              'target_rectangle_mm': [6, 4], 'threshold': .8,
              'maximum_absolute_offset_mm': limit, 'slices': records,
              'assumption': 'ideal geometry, not measured fit or visual performance'}
    xy = np.linspace(-8, 8, 401)
    x, y = np.meshgrid(xy, xy)
    fig, axs = plt.subplots(2, 3, figsize=(13, 8), layout='constrained')
    for ax, rec in zip(axs[0], records):
        z = rec['offset_mm']
        v = worst_field(x, y, 7, dz=z)
        im = ax.pcolormesh(x, y, v, vmin=0, vmax=1, cmap='viridis', shading='auto')
        if v.min() < .8 < v.max():
            ax.contour(x, y, v, [.8], colors='white')
        ax.add_patch(Rectangle((-3,-2), 6, 4, fill=False, color='red', linestyle='--'))
        ax.set(title=f"Offset {z:g} mm: target {'PASS' if rec['target_pass'] else 'FAIL'}",
               xlabel='Pupil x [mm]', ylabel='Pupil y [mm]', aspect='equal')
    fig.colorbar(im, ax=list(axs[0]), label='Worst-field throughput [fraction]')
    z = np.linspace(-10, 10, 501)
    xx, zz = np.meshgrid(xy, z)
    for ax, yy in zip(axs[1,:2], [0., 2.]):
        v = worst_field(xx, yy, 7, dz=zz)
        ax.pcolormesh(xx, zz, v, vmin=0, vmax=1, cmap='viridis', shading='auto')
        ax.contour(xx, zz, v, [.8], colors='white')
        ax.add_patch(Rectangle((-3,-limit), 6, 2*limit, fill=False, color='red', linestyle='--'))
        ax.set(title=f'3D set slice at y={yy:g} mm', xlabel='Pupil x [mm]', ylabel='Axial offset [mm]')
    ax = axs[1,2]
    ax.plot(z, worst_field(3, 2, 7, dz=z), label='Target corner (3,2) mm')
    ax.axhline(.8, color='black', linestyle=':', label='80% criterion')
    ax.axvspan(-limit, limit, alpha=.15, color='green', label=f'Bound ±{limit:.3f} mm')
    ax.set(xlabel='Axial offset [mm]', ylabel='Worst target throughput [fraction]', ylim=(0,1.05))
    ax.legend(fontsize=8)
    fig.suptitle('Synthetic ground truth: fixed R=7 mm, eye radius=2 mm, field=40° × 30°\nWhite: 80% boundary; red: required travel / derived axial envelope')
    fig.savefig(args.out/'eye_relief.png', dpi=150)
    plt.close(fig)
    (args.out/'eye_relief.json').write_text(json.dumps(result, indent=2)+'\n')
    print(json.dumps(result, indent=2))


if __name__ == '__main__':
    main()
