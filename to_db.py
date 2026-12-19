"""Write the finished mini-LCA result into the project SQLite database.
Refuses dummy results. Run only after run.py on real (SOURCED/ASSUMPTION) parameters.
"""
import json, sqlite3, subprocess, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DB = ROOT / "data" / "processed" / "food_impact.db"
SUMMARY = Path(__file__).resolve().parent / "results" / "summary.json"

def main():
    s = json.loads(SUMMARY.read_text())
    if s.get("dummy"):
        sys.exit("Summary is from DUMMY inputs. Not writing to the database.")
    if not DB.exists():
        subprocess.check_call([sys.executable, str(ROOT / "src" / "init_db.py")])
    con = sqlite3.connect(DB)
    cur = con.cursor()
    cur.execute("INSERT INTO source(name, url, version, licence, accessed_on, notes) VALUES (?,?,?,?,?,?)",
                ("Own screening-level fungal biomass model", "this repository", None, "own work", None,
                 "Literature-based inputs, see mini_lca/parameters.csv"))
    sid = cur.lastrowid
    cur.execute("INSERT INTO food(name, category, is_microbial, notes) VALUES (?,?,1,?)",
                ("Fungal biomass (dry), generic", "microbial food", "Screening-level, not a measured product"))
    fid = cur.lastrowid
    cur.execute("INSERT INTO lca_record(source_id, source_name, category, system_boundary, functional_unit, notes) "
                "VALUES (?,?,?,?,?,?)",
                (sid, "Fungal biomass from sugar", "microbial food", "cradle-to-gate",
                 "1 kg dry biomass", "Excludes capital goods, transport, wastewater, packaging"))
    lid = cur.lastrowid
    t = s["total_per_kg_dry_biomass"]
    cur.execute("INSERT INTO impact(lca_id, indicator, value, unit, low, high, method, method_version, year, uncertainty_note) "
                "VALUES (?,?,?,?,?,?,?,?,?,?)",
                (lid, "GHG footprint", t["median"], "kg CO2e / kg dry biomass", t["p5"], t["p95"],
                 "Monte Carlo, triangular inputs", None, None,
                 f"5th-95th percentile, {s['n_draws']} draws, independent inputs"))
    cur.execute("INSERT INTO link(food_id, lca_id, method, score, is_gold, reviewed) VALUES (?,?,?,?,1,1)",
                (fid, lid, "gold", 1.0))
    con.commit(); con.close()
    print("Wrote microbial record to", DB)

if __name__ == "__main__":
    main()
