# HF-ORGANISM N5.4 — Renal solute mass-balance reference

## Purpose and status

This component provides a minimal accounting layer for one explicitly declared solute. It separates filtered load from urinary excretion and reports the residual net tubular handling.

Implementation: `backend/renal.py`  
API: `POST /api/renal/solute-balance`

Scientific status: bookkeeping reference, not a nephron transport model or clinical estimator.

## Equations and units

For a solute with plasma concentration `Psolute`, urine concentration `Usolute`, glomerular filtration rate `GFR` and urine flow `Vurine`:

- Filtered load = `GFR[mL/min] × Psolute[mmol/L] / 1000` in mmol/min.
- Urinary excretion = `Vurine[mL/min] × Usolute[mmol/L] / 1000` in mmol/min.
- Net tubular reabsorption = filtered load − urinary excretion.
- Fractional excretion = `100 × urinary excretion / filtered load`, only when filtered load is positive.

A positive net residual indicates net reabsorption. A negative residual indicates net secretion. Fractional excretion may exceed 100% when urinary excretion exceeds the filtered load, for example when net secretion is present. When filtered load is zero, fractional excretion is undefined and returned as null.

## Default synthetic fixture

- GFR: 120 mL/min.
- Plasma solute concentration: 140 mmol/L.
- Urine flow: 1 mL/min.
- Urine solute concentration: 100 mmol/L.

Outputs:
- Filtered load: 16.8 mmol/min.
- Urinary excretion: 0.1 mmol/min.
- Net tubular reabsorption: 16.7 mmol/min.
- Fractional excretion: approximately 0.595238%.

These values are illustrative arithmetic fixtures, not normal values or a patient example. The solute is generic unless the caller explicitly names it.

## Assumptions and limitations

- Plasma and urine concentrations refer to the same declared solute.
- GFR and urine flow are supplied inputs; this component does not estimate them.
- Inputs are assumed to represent a compatible measurement interval.
- Net tubular handling is an accounting residual and does not localise transport to a nephron segment.
- No glomerular filtration-barrier physics, renal blood-flow autoregulation, tubuloglomerular feedback, segmental transporter kinetics, medullary concentration gradient, acid-base handling, RAAS or vasopressin dynamics.
- No clinical reference ranges, diagnostic interpretation or treatment recommendations.

## Shared organism state schema

Added renal plasma flow, filtration fraction and urine sodium concentration. Existing GFR, plasma sodium and urine flow variables remain available. These variables are interface definitions only; no model calculates their dynamics yet.

## Verification

Tests cover filtered-load and excretion arithmetic, net reabsorption, net secretion, fractional excretion above 100%, zero filtered-load handling, invalid input domains and API/schema behaviour.

## Evidence context

Layton AT. *Mathematical modeling of kidney transport*. WIREs Systems Biology and Medicine. 2013;5(5):557–573. DOI: 10.1002/wsbm.1232.

This review describes modelling approaches for glomerular filtration, renal blood-flow regulation, tubular transport, urine concentration and renal oxygen transport. It supports the decision to treat filtration, tubular transport and whole-kidney regulation as distinct model layers. The simple bookkeeping equations in this module are not a reproduction of a published nephron model.
