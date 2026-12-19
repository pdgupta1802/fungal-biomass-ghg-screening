# Food impact database (screening level)

Small, FAIR-oriented database linking nutrition records to life-cycle assessment (LCA) records, with ML-assisted linking and gap-filling, plus one microbial food record.

Status: work in progress. Screening-level, small-scale, literature and open-data based.

## Layout
- `sql/schema.sql`: database schema (source, food, nutrition, lca_record, impact, link)
- `src/init_db.py`: creates the empty SQLite database
- `sources.md`: source log (licence, version, boundary, functional unit)
- `data/raw/`: downloaded source files (not edited)
- `data/processed/`: database and cleaned tables
- `notebooks/`: linking evaluation, gap-filling
- `mini_lca/`: screening-level GHG model of fungal biomass (Monte Carlo, hotspot, sensitivity); see `mini_lca/README.md`

## Quick start
```
pip install -r requirements.txt
python src/init_db.py
```

## Limitations
To be completed as the work proceeds.
