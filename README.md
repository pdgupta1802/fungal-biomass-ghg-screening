# Mini-LCA: GHG footprint of fungal biomass from sugar (screening level)

Functional unit: 1 kg dry biomass, cradle-to-gate (also reported per kg protein).
Boundary: sugar feedstock, nitrogen source, salts, aeration, agitation, cooling, medium sterilization, harvest and dewatering, drying.
Excluded: capital goods, transport, wastewater treatment, packaging, land-use change. Biogenic CO2 treated as neutral.

## Workflow
1. Fill `parameters.csv`: low, mode, high, source, status for every row. Status is SOURCED (cite where the number came from) or ASSUMPTION (say why).
2. `python mini_lca/run.py` runs point estimate, 5000-draw Monte Carlo, hotspot and sensitivity. It refuses to run with TODO or DUMMY rows.
3. `python mini_lca/to_db.py` stores the record in the project database.
4. `parameters_DUMMY_test_only.csv` exists only to test the code (`--allow-dummy`). Its numbers are fake and its outputs are stamped DUMMY.

## Limitations (keep these in the write-up)
- Screening level, literature-based, not validated against plant data.
- Inputs sampled independently; yield on sugar and oxygen demand are physiologically linked.
- Per-step percentiles are not additive.
- Triangular distributions are an assumption, not a fitted result.
- Reactor treated as fully occupied for the fermentation time only.

## Draft parameter file
`parameters_DRAFT_filled.csv` holds a first full set of values with sources and SOURCED/ASSUMPTION flags.
Open every cited source yourself before you keep a SOURCED flag; change the flag to ASSUMPTION if you cannot confirm the number.
Reference system for the draft: continuous Quorn-type airlift fermentation of a filamentous fungus on glucose.
Run: `python mini_lca/run.py --params mini_lca/parameters_DRAFT_filled.csv`
