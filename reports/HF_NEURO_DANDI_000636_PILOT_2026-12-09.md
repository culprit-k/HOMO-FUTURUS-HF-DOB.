# HF-NEURO — DANDI:000636 single-asset pilot report

> Historical first-asset snapshot. The subsequent two-asset audit and verified Allen cell/donor crosswalk supersede this report. See [the multi-asset report](HF_NEURO_DANDI_000636_MULTI_ASSET_PILOT_2026-12-09.md) and [the pseudonymised cell/donor manifest](../data/provenance/hf_neuro_dandi_cell_donor_manifest.csv).

**Audit date:** 2026-12-09  
**Repository milestone:** HF-DOB 0.4c pilot  
**Evidence class:** measured source-file metadata plus bounded, strided signal samples  
**Interpretation:** technical ingestion and sweep-reference verification only; not cohort QC, feature extraction, model fitting or biological validation.

## Dataset and asset provenance

- Dandiset: [DANDI:000636 — Human interneuron patch-seq electrophysiology](https://dandiarchive.org/dandiset/000636)
- Exact version: `0.241120.0510`
- Version DOI: https://doi.org/10.48324/dandi.000636/0.241120.0510
- Archive status: **DRAFT** at audit time
- Archive metadata: CC-BY-4.0; OpenAccess; 616 cells and 109 human subjects reported at Dandiset level. These archive totals were not independently reconstructed from files.
- Asset UUID: `b295a1cf-4148-417b-a8cf-76c09750d0d5`
- File size: 32,647,457 bytes
- SHA-256: `a817612a35b0809a31dace85829b8337a688f2f8e9898c952a164647c672bb6d`
- NWB format version: `2.3.0`

The DANDI API download redirect returned HTTP 403 in the first automated attempt. The successful run downloaded the public blob through the version-manifest-resolved S3 URL. DANDI documents direct anonymous HTTPS access for public, non-embargoed blob assets: https://docs.dandiarchive.org/user-guide-using/accessing-data/downloading/ .

The raw NWB file was held only in an ephemeral GitHub Actions runner and removed after processing. The retained artifact contains aggregate metadata and QC summaries, not the raw recording or subject identifiers.

## PyNWB structural inspection

| Item | Observed |
|---|---:|
| Current-clamp response series | 51 |
| Current-clamp stimulus series | 51 |
| Voltage-clamp response series | 10 |
| Voltage-clamp stimulus series | 10 |
| Total series | 122 |
| Legacy SweepTable rows | 122 |
| Unique sweep groups | 61 |
| Current-clamp paired sweep groups | 51 |
| Voltage-clamp paired sweep groups | 10 |

This file does not contain the modern `IntracellularRecordingsTable`, simultaneous-recording, sequential-recording, repetitions or experimental-conditions tables. It uses the deprecated NWB `SweepTable`. PyNWB's `get_series(sweep_number)` reference traversal verified:
- Current-clamp response/stimulus pairs: sweeps 4–54.
- Voltage-clamp response/stimulus pairs: sweeps 0–3 and 55–60.

Each sweep group contains two series. The table-derived current-clamp pair list agrees with the series-level sweep-number intersection. No mismatch flags were raised. The PyNWB documentation notes that SweepTable is deprecated in favour of the newer ICEphys table hierarchy: https://pynwb.readthedocs.io/en/stable/tutorials/domain/plot_icephys.html .

## Signal metadata and bounded QC

The audit applies the NWB physical-value transform:

`physical value = stored data × conversion + offset`

Observed conversion metadata:
- Current-clamp response: declared unit volts; conversion approximately 0.001.
- Current-clamp stimulus: declared unit amperes; conversion approximately (10^{-12}).
- Voltage-clamp response: declared unit amperes; conversion approximately (10^{-12}).
- Voltage-clamp stimulus: declared unit volts; conversion approximately 0.001.

Bounded strided sampling inspected 1,131,990 values across the 122 series, with at most 10,000 sampled points per series. Every sampled value was finite.

Sampled extrema across current-clamp response traces were approximately −88.2 to +31.3 mV; sampled injected-current extrema were approximately −200 to +400 pA. These are extrema of the bounded strided samples, not full-resolution extrema, protocol acceptance ranges or validated biological feature values.

The file-level QC status remains `requires_manual_review`, with no automated exclusion or eligibility decision.

## What this pilot does not establish

- It does not establish that all 616 Dandiset-level cells are present, usable or independent.
- It does not create a donor/cell manifest or verify donor overlap across Dandisets.
- It does not establish protocol equivalence across files, brain region/layer, cell subtype, temperature, access resistance, bridge balance, seal quality or other recording-quality thresholds.
- It does not establish consent/ethics or secondary-use permission beyond the archive's displayed access/licence metadata.
- It does not perform filtering, spike detection, feature extraction, model fitting or donor-held-out evaluation.
- It does not validate a human neuronal model or support cognition/consciousness claims.

## Next gates

1. Re-check for a stable published DANDI version and its exact terms.
2. Inspect a representative multi-asset sample and the dataset protocol.
3. Determine whether each NWB file maps to a distinct cell, repeated sessions, or other acquisition structure; preserve only archive-provided pseudonymous identifiers.
4. Build a versioned asset-level QC manifest and a donor/cell manifest only after the metadata supports reliable grouping.
5. Freeze protocol-specific QC and exclusion rules before feature extraction.
6. Begin passive/reduced model fitting only after cohort eligibility, donor grouping, and training/test split feasibility are established.

## Reproducibility links

- Pilot workflow: https://github.com/culprit-k/HOMO-FUTURUS-HF-DOB./actions/runs/48234808779
- Full test suite: https://github.com/culprit-k/HOMO-FUTURUS-HF-DOB./actions/runs/48234808748
- Dataset audit: [OPEN_HUMAN_NEURON_DATASET_AUDIT.md](../docs/OPEN_HUMAN_NEURON_DATASET_AUDIT.md)
- Benchmark protocol: [HF_NEURO_N2_BENCHMARK_SPEC.md](../docs/HF_NEURO_N2_BENCHMARK_SPEC.md)
