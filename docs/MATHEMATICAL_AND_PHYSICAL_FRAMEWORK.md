# Mathematical, Physical and Thermodynamic Framework

There is no single equation that can represent an organism from ion channels to evolution. Use scale-appropriate models and explicit interfaces.

## Core mathematical forms

Dynamical system:
\[
\frac{d\mathbf{x}}{dt}=\mathbf{f}(\mathbf{x},\mathbf{u},\boldsymbol{\theta},t)+\boldsymbol{\eta}(t)
\]

Reaction network:
\[
\frac{d\mathbf{c}}{dt}=\mathbf{S}\mathbf{v}(\mathbf{c},\boldsymbol{\theta})
\]

Membrane electrophysiology:
\[
C_m\frac{dV}{dt}=I_{ext}-\sum_i g_i(\mathbf{q})(V-E_i)
\]

Open-system energy balance:
\[
\frac{dU}{dt}=\dot Q_{in}-\dot Q_{out}+\dot W_{in}-\dot W_{out}
\]

Population genetics may use Wright–Fisher, coalescent, diffusion or individual-based models depending on demographic and genetic assumptions.

## Thermodynamic requirements
- Define whether the model is open, closed or isolated.
- Identify matter, heat and work flows across its boundary.
- Distinguish internal energy, heat and work.
- Check mass, charge and energy conservation when claimed.
- Treat living organisms as open, driven, non-equilibrium systems, not systems automatically at global equilibrium.
- Entropy and free-energy statements require a defined state space and assumptions.

## Multidimensional modelling
Spatial dimensions (1D/2D/3D), time scales, biological hierarchy and parameter spaces are different dimensions. State which are actually resolved. A 3D visualisation does not imply spatially resolved physiology.
