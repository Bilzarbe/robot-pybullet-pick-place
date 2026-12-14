# Derived PSM collision model

Derived from the pinned SurRoL Classic dVRK PSM in `../dvrk_psm/`. Preserve the upstream authors, license (`LICENSE.SurRoL`) and commit recorded in its `PROVENANCE.json`. This is not a Xi or da Vinci 5 model.

The upstream directory is unchanged. `scripts/build_psm_shaft_model.py` adds one collision cylinder to the tool-roll link and redirects mesh paths to the original files. `PROVENANCE.json` records exact input/output hashes and dimensions. Native joint limits, mass and inertia are retained; the added geometry and inertial assumptions are engineering approximations, not hardware calibration. The extension covers the shaft, not the entire patient-side cart or collision-free docking.
