# E01 — Hodgkin–Huxley Numerical Reproduction

Objective: verify qualitative behaviour and time-step stability of the classical Hodgkin–Huxley squid giant-axon reference model. This is not a human neuronal model.

Protocol: initial voltage −65 mV; current density 10 µA/cm²; rectangular stimulus 5–20 ms; duration 30 ms; compare dt 0.01, 0.005 and 0.0025 ms. Record maximum voltage, upward zero-crossing count, gating-variable bounds and full trace. Run a no-current control.

Acceptance: no-current control remains near rest with no spike; stimulus causes an action potential; gating variables remain in [0,1]; peak voltage and spike count remain stable under time-step refinement within a predeclared tolerance.

Reference: Hodgkin AL, Huxley AF. *J Physiol*. 1952;117(4):500–544. DOI: 10.1113/jphysiol.1952.sp004764.

Interpretation: this verifies implementation against a canonical model and numerical expectations. Independent comparison with reference code and experimental traces remains outstanding. It does not validate human-neuron physiology, cognition or consciousness.
