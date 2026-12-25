# How much axial headset slip can the overlay tolerate?

**Predict:** yesterday's 7 mm exit pupil passed at 5 mm axial offset. Will it still pass at 6 mm with the same 6 × 4 mm lateral travel and 80% minimum-field throughput?

**PhD student:** “Can a wide eyebox measured in one plane hide a tight eye-relief tolerance?”

![Synthetic ground truth: transverse and longitudinal eyebox slices, target rectangle and axial acceptance bound](results/eye_relief.png)

**Professor:** Yes. Moving axially shifts the corner-field bundles sideways. The allowed lateral region then shrinks, so a good cross-section at one plane does not guarantee a good fit volume. Here the full target fits only within about 5.168 mm of the design pupil plane. The 5 mm operating point has just 0.168 mm remaining axial margin.

## Lab 2 — 40–50 minutes

Objectives: distinguish a 2D eyebox from slices of its 3D geometric set; derive an axial tolerance in mm; use the worst target corner to make a fit decision. Prerequisites: Lab 1 disk-overlap model, trigonometry and a quadratic equation. Runtime is independent of Lab 1 outputs; both scripts use `eyebox.py`.

After installing `requirements.txt`, run this lesson alone:

```sh
MPLCONFIGDIR=/tmp/eyebox-matplotlib python3 eye_relief.py
```

Run all current labs and eight tests with `sh run_demo.sh`. The existing `--exit-radius` option to that script changes Lab 1 only; Lab 2 fixes R=7 mm. **Today's one knob is axial offset:**

```sh
MPLCONFIGDIR=/tmp/eyebox-matplotlib python3 eye_relief.py --offset 5.2 --out results/offset52
```

Spend 5 minutes predicting, 10 running, 15 deriving the bound and 15 testing your fit decision. The output includes JSON and a labeled six-panel figure. The selected offset changes the third transverse slice; the continuous bound is derived independently of that plotting choice.

| Connection | Role |
|---|---|
| Optical design / image formation | Axial displacement shifts collimated field footprints by Δz tan θ. |
| Sensor acquisition | Ideal aperture photometer scans pupil positions in x, y and z, all in mm. |
| Processing / vision | Minimum field response defines a 3D acceptance set; its slices expose corner clipping. |
| Mathematical validation | Overlap inversion and a quadratic yield the bound, checked against explicit field/position sweeps. |

## Short derivation and annotated code

Keep exit radius R=7 mm, eye radius r=2 mm, field ±20° horizontally and ±15° vertically, target half-width 3 mm and half-height 2 mm. Δz is displacement from the **design exit-pupil plane**, not the absolute eye-to-lens distance. Absolute eye relief requires a lens reference location, which this model does not supply.

Let z=|Δz|, a=tan(20°), b=tan(15°), and d80 be the disk-center distance giving overlap fraction 0.80. Throughput falls monotonically with distance, so first find d80 by bisection on [R−r,R+r]=[5,9] mm. At the farthest target/field corner:

```text
d² = (3+a z)² + (2+b z)²
A = a²+b²; B = 2(3a+2b); C = 13−d80²
z_limit = (−B + sqrt(B²−4AC))/(2A)
```

A is dimensionless, B has units mm, C has units mm². The positive root gives the maximum absolute displacement. All interior target positions and field angles have smaller separations, so the result bounds the continuous rectangle, not just a sampled grid. Symmetry in ±Δz follows only from the centered symmetric field assumed here.

Core code in `eye_relief.py`:

```python
if throughput(mid, 7., 2.) >= .8:
    lo = mid  # accepted disk separation; search farther [mm]
else:
    hi = mid  # rejected separation; search nearer [mm]
# After 60 bisections, solve the geometric quadratic above.
```

## Results and decision

| Axial displacement | Worst target throughput | 80% criterion |
|---|---:|---|
| 0 mm | 1.000000 | Pass |
| 5 mm | 0.821811 | Pass |
| ±5.168078 mm | 0.800000 | Boundary |
| 6 mm | 0.686292 | Fail |

The mathematical envelope is |Δz| ≤ 5.168078 mm. A 5 mm nominal offset leaves only 0.168078 mm further outward allowance. This is a conditional fit requirement, not a manufacturing tolerance recommendation: measured pupil geometry, illumination and uncertainty must establish a real safety margin. Today's results suggest tighter fit control if a 6 mm offset must be prevented; they do not assess mechanical feasibility.

## Validation, acquisition and limits

Eight tests pass. The three added checks bracket the derived threshold by ±0.001 mm, verify sign symmetry/monotonicity, and independently sweep bundle directions and target positions at negative, zero, boundary and failing offsets. Five retained Lab 1 tests include independent Cartesian overlap quadrature and spatial-grid refinement. The bound is not estimated from figure pixels.

Transverse display spacing is 0.04 mm over ±8 mm; longitudinal spacing is 0.04 mm over ±10 mm. Both longitudinal panels use the same throughput scale as the top row. Their red boxes show the derived allowed x/z envelope at y=0 and y=2 mm; the latter contains the limiting target corner. These are slices of a 3D geometric set, not a measured volume or a volume estimate.

Acquisition remains a continuous, noiseless photometer with a 4 mm circular aperture, unit gain and zero dark response. No camera pixels, exposure, saturation or photons are assigned; plotted grid pitch is a scan interval. No randomness or external data is used. Eye pupil size, gaze, field and pupil radius stay fixed. Uniform circular bundles, no diffraction, aberrations, chromatic shifts, waveguide replicas or physical obstructions are assumed. Negative offsets are mathematically valid but may be physically inaccessible. Simulated acceptance is not instrument accuracy or perceptual readability. Lab 3 will add noisy normalized photometry.

## Exercises

1. Predict then run offsets 5.1 and 5.2 mm. Report response and pass/fail, keeping every other parameter fixed.
2. Derive the quadratic, including units; explain why its positive root controls the full target rectangle.
3. Compare the y=0 and y=2 mm longitudinal slices. Why can centerline inspection miss failure?
4. If the intended offset is +5 mm with an additional ±0.2 mm fitting variation, does the full interval satisfy this model? Quantify the shortfall in mm.
5. Name two physical measurements needed to turn this synthetic bound into a defensible headset fit specification.

Attribution and pinned upstream review: [SOURCES.md](SOURCES.md). This daily milestone completes Lab 2 of the December 24–30 case. No weekly synthesis yet; Lab 3 is due December 26 and the figure-led weekly report December 30.
