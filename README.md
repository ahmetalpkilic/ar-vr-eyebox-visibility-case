# Can an AR overlay stay visible as the headset slips?

**Predict before running:** with a 4 mm eye pupil, a 40° × 30° field and a 5 mm axial fitting error, will increasing exit-pupil radius from 5 to 7 mm keep every image location above 80% geometric throughput throughout 6 × 4 mm of pupil travel?

**PhD student:** “The image center looks fine. Why can the corner disappear when my eye moves?”

![Synthetic ground truth, worst-field throughput maps, required pupil travel and centerline slices](results/visibility.png)

**Professor:** Each image direction sends a bundle through the exit pupil. Away from its design plane, those bundles shift in different directions. Your eye can collect the central bundle while clipping a corner bundle. A larger exit pupil gives the bundles more room, but this calculation assumes the same irradiance and says nothing about the power needed to supply it.

**December 25 — [Lab 2: axial fit tolerance](LAB2.md):** the fixed 7 mm design accepts |Δz| ≤ 5.168078 mm; at 6 mm the target throughput falls to 0.686292. Independently run `python3 eye_relief.py`.

## Case brief — December 24–30, 2026

**Field problem:** a worker using a near-eye maintenance overlay loses peripheral instructions when the glasses shift. **Stakeholder:** the display optical engineer and headset fit engineer. This is an illustrative engineering brief motivated by published near-eye vignetting research, not a measured customer incident or commercial product specification.

**End task:** choose an exit-pupil radius and fit tolerance that preserve the entire rectangular field over pupil centers x ∈ [−3,3] mm and y ∈ [−2,2] mm. **Acceptance:** minimum normalized geometric throughput ≥0.80 for every field angle and target pupil position, with 2 mm eye radius and axial offset Δz=5 mm. This deliberately chosen teaching threshold is not a perceptual standard or a claim of complete absence of clipping.

**Failure hypotheses:** small exit pupil; axial fitting error shifting field bundles; pupil decenter/rotation; nonuniform pupil illumination; detector threshold or ambient contrast hiding dim regions. **Candidate approaches:** enlarge the exit pupil, improve eye-relief/fit control, reduce field angle, or use pupil expansion with an efficiency budget. Today isolates only exit-pupil radius.

Application source: Cholewiak et al., [A perceptual eyebox for near-eye displays](https://doi.org/10.1364/OE.408404), Optics Express 28, 38008–38028 (2020); [accessible abstract](https://pubmed.ncbi.nlm.nih.gov/33379623/). The paper motivates criterion-based eyebox evaluation and the distinction between optical and perceptual quality. This lab uses original synthetic geometry, not the paper's data, model or fitted thresholds.

## Lab 1 — 40–50 minutes

Objectives: map pupil displacement to image visibility; measure an eyebox in mm and mm²; justify a pupil-size decision using a worst-case requirement.

Prerequisites: Python/NumPy arrays, disk area and trigonometry. The [OCT case](https://github.com/ahmetalpkilic/oct-two-reflector-ascan-lab) introduces forward models and optical versus numerical resolution. The [phase-step metrology case](https://github.com/ahmetalpkilic/phase-step-height-metrology-case) introduces acceptance criteria and synthetic uncertainty. Neither repository is required at runtime.

Install once in a virtual environment with `python3 -m pip install -r requirements.txt`. From this repository, run:

```sh
sh run_demo.sh
```

This runs eight tests and regenerates both completed labs’ figures and JSON. Tested with Python 3.9, NumPy 2.0.2, Matplotlib 3.9.4. No network, random seed, external data or credentials are needed after installation.

**Change one knob:** `sh run_demo.sh --exit-radius 6 --out results/radius6`. Compare the minimum target throughput and centerline width with the 7 mm candidate. Spend 5 minutes predicting, 10 running/reading, 15 changing the radius and 15 explaining your decision.

| Connection | What this lab measures |
|---|---|
| Optical design / image formation | Exit-pupil radius controls clipping of collimated field bundles. |
| Sensor acquisition | An ideal aperture-scanned photometer integrates irradiance over a 4 mm pupil; normalized unvignetted response is 1. |
| Processing / vision | Minimum response over the field becomes a binary visibility acceptance mask. |
| Mathematical validation | Analytic disk intersection is checked against independent Cartesian area integration and grid refinement. |

## Geometry and short derivation

All lengths are **mm**, input angles **degrees** (converted to radians for `tan`), and response is dimensionless. Positive Δz moves the eye plane beyond the nominal exit-pupil plane. For a field direction (θx,θy), a parallel ray bundle translates by c=(Δz tan θx, Δz tan θy). Its circular footprint has radius R. The eye aperture has radius r and center p=(x,y). We idealize the footprint as circular in the transverse plane at all angles.

The captured fraction is T=A(d;R,r)/(πr²), where d=|p−c| and A is the area shared by the two disks. If d≥R+r, A=0; if d≤|R−r|, A=π min(R,r)². Otherwise two circular sectors minus their triangles give:

```text
alpha = acos((d²+r²−R²)/(2dr))
beta  = acos((d²+R²−r²)/(2dR))
A = r² alpha + R² beta
    − 0.5 sqrt((−d+r+R)(d+r−R)(d−r+R)(d+r+R))
```

T decreases with distance. Over a continuous rectangular angular field, the farthest bundle center is a corner opposite the eye position. Therefore the exact worst-field distance in this model is

```text
d_max = sqrt((|x|+|Δz|tan(20°))² + (|y|+|Δz|tan(15°))²).
```

The target rectangle's worst point is any corner (|x|,|y|)=(3,2) mm. Acceptance uses this analytic bound, not just the plotted samples. The eyebox here is a **2D cross-section** of the ≥80% set at a specified Δz; it is not a full 3D perceptual eyebox.

Core annotated code in [eyebox.py](eyebox.py):

```python
sx, sy = abs(dz)*np.tan(np.deg2rad([20., 15.]))  # field-bundle shifts [mm]
d = np.hypot(np.abs(x)+sx, np.abs(y)+sy)         # farthest corner [mm]
return throughput(d, exit_radius, eye_radius)    # disk overlap / eye area
```

## Expected results and design decision

| Exit radius | Worst target response | Width at y=0 | Sampled area | Requirement |
|---|---:|---:|---:|---|
| 5 mm | 0.206149 | 3.68 mm | 9.8060 mm² | Fail |
| 7 mm | 0.821811 | 7.92 mm | 46.4796 mm² | Pass |

The 7 mm candidate passes this idealized geometry with only 0.0218 response margin. A centerline width alone does not prove that the target rectangle fits; its corners decide. Increasing radius also increases illuminated exit-pupil area by 1.96×. Maintaining equal irradiance would require that much more total flux in this model. This is a conditional geometric result, not a complete optical design recommendation.

Metrics use a 0.02 mm grid spanning ±10 mm; the figure uses 0.04 mm spacing spanning ±8 mm. Reported width is the distance between accepted grid endpoints, not a fitted continuous boundary; area uses accepted samples times grid-cell area. Tests halve the metric spacing and require area change <0.15 mm² and width change ≤0.041 mm. The area quadrature test checks overlap within 8×10⁻⁵ absolute fraction. Exact containment, tangency, equal-radius overlap, field extremum, monotonicity and invalid radii are also tested.

## Acquisition assumptions and limits

The simulated acquisition is an ideal continuous photometer, with circular 4 mm entrance aperture at each scanned position, unit gain, zero dark signal, no read/shot noise, no quantization or saturation, and linear integration. There is no pixelated camera, so pixel pitch, exposure time and full-well capacity are not assigned. Sampling refers to pupil-position scans, not image sensor pixels. Absolute photons, display luminance and ambient contrast are unspecified; they cannot be inferred from normalized response.

Uniform circular exit-pupil footprints, fixed pupil size, fixed gaze and collimated bundles are assumed. No lens prescription, pupil aberration, diffraction, MTF, chromatic effects, eye rotation, binocular perception, waveguide replicas, radiance/étendue feasibility or real instrument calibration is modeled. Bigger pupils are treated as feasible design inputs. Simulated throughput is not instrument accuracy, visual acuity, or a guarantee that text is readable. In contrast to OCT axial coherence resolution or lateral focusing, this lab concerns geometric light admission.

## Exercises

1. Predict and measure the result for R=6 mm; explain why center visibility cannot establish acceptance.
2. Find the smallest passing radius to 0.1 mm using only `--exit-radius`; report target response and width in mm.
3. Use d_max to calculate the target's worst corner separation. Explain why all intermediate field directions are bounded.
4. After completing the one-knob experiment, set Δz=0 in a separate script. Derive the radius of the region with **100%** throughput and compare to the 80% definition.
5. State which result would change if total emitted flux, rather than exit-pupil irradiance, were fixed. Propose a physical measurement needed before approving hardware.

## Bounded weekly sequence

This repository holds one case and three independently runnable 30–60 minute lessons. Daily verification remains within this case; the weekly synthesis is due December 30.

| Local date | Milestone | Status |
|---|---|---|
| Dec 24 | Lab 1: pupil position → visibility; exit-pupil radius | Complete |
| Dec 25 | [Lab 2: eye-relief tolerance and 3D eyebox slices](LAB2.md) | Complete |
| Dec 26 | Lab 3: noisy photometric threshold versus known geometry | Planned |
| Dec 27–29 | Same-case sampling, fit-tolerance and acceptance checks | Planned |
| Dec 30 | Figure-led weekly investigation, limitations and professor answer | Pending |

End point: a conditional pupil-radius/fit-tolerance recommendation supported by the three lessons. Next weekly application: an optical neural-network classifier versus a digital baseline under detector noise and alignment errors. Source and license review: [SOURCES.md](SOURCES.md). No weekly synthesis is released on day one.
