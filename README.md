# Mini-LCA: GHG footprint of fungal biomass from sugar (screening level)

This repository contains a small, transparent model of the climate impact of producing fungal biomass by continuous airlift fermentation on sugar, cradle-to-gate, per kg dry biomass. It was built to practise inventory modelling, uncertainty analysis and FAIR-oriented data storage for microbial foods.

Result: 5.9 kg CO2e per kg dry biomass (5th to 95th percentile: 4.78 to 7.11). The largest contributors are sugar feedstock, medium sterilization and drying; the most sensitive inputs are sterilization energy, the sugar emission factor and the solids content after dewatering.

What is included: a mass and energy balance model (mini_lca/model.py), a Monte Carlo and sensitivity runner (mini_lca/run.py), a parameter table with a source and status for every input (mini_lca/parameters_DRAFT_filled.csv), and a SQLite schema for storing results with their uncertainty and provenance (sql/schema.sql).

Limitations: inputs come from the literature and own calculations, and some are assumptions (marked ASSUMPTION in the parameter table). Inputs are sampled independently, which ignores physiological links such as yield and oxygen demand. The model is not validated against plant data. Excluded: capital goods, transport, wastewater treatment, packaging, land-use change.
