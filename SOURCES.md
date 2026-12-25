# Sources and attribution — reviewed December 24, 2026

Original implementation and generated synthetic figures/data: MIT, Ahmet Mesut Alpkilic. No upstream code, images, experimental participant data, or weights copied. NumPy and Matplotlib are runtime dependencies; the projects below are reviewed references, not dependencies or claimed cross-validation engines.

- **Application:** Cholewiak, Başgöze, Cakmakci, Hoffman and Cooper (2020), *A perceptual eyebox for near-eye displays*, Optics Express 28, 38008–38028, https://doi.org/10.1364/OE.408404. Abstract checked at https://pubmed.ncbi.nlm.nih.gov/33379623/. Motivates criterion-dependent near-eye visibility; our 80% threshold and worker scenario are illustrative assumptions. No paper figure or data reproduced.
- **mjhoptics/ray-optics:** https://github.com/mjhoptics/ray-optics/tree/a3da58d6cd6312cca209e1840a91da09517fe60a. Current commit `a3da58d6cd6312cca209e1840a91da09517fe60a`, dated 2026-12-12. README inspected: geometric imaging, ray/wavefront aberration analysis, optical prescription import. BSD-3-Clause license text inspected: https://raw.githubusercontent.com/mjhoptics/ray-optics/master/LICENSE. Useful next step when replacing our pupil geometry with a lens prescription; not installed or used here.
- **ricktu288/ray-optics:** https://github.com/ricktu288/ray-optics/tree/79cd50c1d89ae093a65d4b0fc13c5ea4843068e8. Current commit `79cd50c1d89ae093a65d4b0fc13c5ea4843068e8`, dated 2026-12-11. README inspected: 2D geometric scenes, image viewing and irradiance detectors. Apache-2.0 license text inspected: https://raw.githubusercontent.com/ricktu288/ray-optics/master/LICENSE. Useful for explaining bundle clipping; a 2D scene alone does not validate this 2D pupil-area integral. No integration or code reuse.

Both projects have December 2026 activity, verified through GitHub commit metadata. License names were checked against actual license text rather than inferred from repository badges. Generated results are analytical synthetic ground truth, not measured display performance.

## December 25 — Lab 2 continuation

Retained both pinned December 24 upstream reviews above; no new dependency or copied code. Re-inspected the mjhoptics/ray-optics BSD-3-Clause license text on GitHub. Lab 2 extends our original disk-overlap geometry to axial slices and an analytic fit bound. No upstream ray tracer was used for validation. The application abstract was browser-challenged on this run; its prior review is retained, not claimed as newly verified.
