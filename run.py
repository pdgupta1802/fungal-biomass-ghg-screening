"""Run point estimate, Monte Carlo, hotspot and sensitivity.
Usage: python mini_lca/run.py --params mini_lca/parameters.csv
The script refuses to run unless every parameter has a number and a status of SOURCED or ASSUMPTION.
For a code test only: --allow-dummy with parameters_DUMMY_test_only.csv (outputs are stamped DUMMY).
"""
import argparse, csv, json, sys
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
sys.path.insert(0, str(Path(__file__).resolve().parent))
from model import footprint, total, STEPS

HERE = Path(__file__).resolve().parent

def load(path, allow_dummy):
    rows = list(csv.DictReader(open(path)))
    params, statuses = {}, set()
    for r in rows:
        st = r["status"].strip().upper()
        statuses.add(st)
        if st in ("", "TODO"):
            sys.exit(f"Parameter '{r['name']}' is still TODO. Fill value, source and status first.")
        if st == "DUMMY" and not allow_dummy:
            sys.exit("DUMMY parameters found. Use --allow-dummy only for code testing.")
        if st not in ("SOURCED", "ASSUMPTION", "DUMMY"):
            sys.exit(f"Unknown status '{st}' for '{r['name']}' (use SOURCED or ASSUMPTION).")
        if st == "SOURCED" and not r["source"].strip():
            sys.exit(f"Parameter '{r['name']}' is SOURCED but has no source text.")
        try:
            lo, mo, hi = float(r["low"]), float(r["mode"]), float(r["high"])
        except ValueError:
            sys.exit(f"Parameter '{r['name']}' needs numeric low, mode and high.")
        if not (lo <= mo <= hi):
            sys.exit(f"Parameter '{r['name']}' must satisfy low <= mode <= high.")
        params[r["name"]] = (lo, mo, hi)
    s = params["solids_after_dewatering"][2]
    d = params["final_dryness"][0]
    if s >= d:
        sys.exit("Check drying inputs: solids after dewatering must be below final dryness.")
    return params, ("DUMMY" in statuses)

def pct(a):
    return {"median": float(np.median(a)), "p5": float(np.percentile(a, 5)),
            "p95": float(np.percentile(a, 95))}

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--params", default=str(HERE / "parameters.csv"))
    ap.add_argument("--n", type=int, default=5000)
    ap.add_argument("--seed", type=int, default=42)
    ap.add_argument("--allow-dummy", action="store_true")
    ap.add_argument("--out", default=str(HERE / "results"))
    a = ap.parse_args()
    params, is_dummy = load(a.params, a.allow_dummy)
    out = Path(a.out); out.mkdir(parents=True, exist_ok=True)
    tag = "DUMMY INPUTS, NOT A RESULT" if is_dummy else "screening-level"

    # point estimate at the mode
    base = {k: v[1] for k, v in params.items()}
    point = {k: float(v) for k, v in footprint(base).items()}

    # Monte Carlo, independent triangular inputs
    rng = np.random.default_rng(a.seed)
    samples = {k: (rng.triangular(lo, mo, hi, a.n) if hi > lo else np.full(a.n, mo))
               for k, (lo, mo, hi) in params.items()}
    steps = footprint(samples)
    tot = sum(steps.values())
    per_protein = tot / samples["protein_fraction"]

    # one-at-a-time sensitivity (others at mode)
    base_total = float(total(base))
    sens = []
    for k, (lo, mo, hi) in params.items():
        if hi > lo:
            t_lo = float(total({**base, k: lo})); t_hi = float(total({**base, k: hi}))
            sens.append((k, t_lo - base_total, t_hi - base_total))
    sens.sort(key=lambda x: abs(x[2] - x[1]), reverse=True)

    summary = {
        "tag": tag, "dummy": is_dummy, "n_draws": a.n, "seed": a.seed,
        "functional_unit": "1 kg dry biomass, cradle-to-gate",
        "unit": "kg CO2e per kg",
        "point_estimate_total": base_total, "point_estimate_by_step": point,
        "total_per_kg_dry_biomass": pct(tot),
        "total_per_kg_protein": pct(per_protein),
        "by_step": {s: pct(v) for s, v in steps.items()},
        "sensitivity_top": [{"parameter": k, "delta_low": dl, "delta_high": dh} for k, dl, dh in sens[:8]],
        "note": "Per-step percentiles are not additive. Inputs sampled independently.",
    }
    (out / "summary.json").write_text(json.dumps(summary, indent=2))

    # hotspot figure
    meds = [np.median(steps[s]) for s in STEPS]
    lo_e = [np.median(steps[s]) - np.percentile(steps[s], 5) for s in STEPS]
    hi_e = [np.percentile(steps[s], 95) - np.median(steps[s]) for s in STEPS]
    fig, ax = plt.subplots(figsize=(8, 4.5))
    ax.bar(STEPS, meds, yerr=[lo_e, hi_e], capsize=3, color="#4c78a8")
    ax.set_ylabel("kg CO2e per kg dry biomass"); ax.set_title(f"Hotspots by step, median and 5-95% ({tag})")
    plt.setp(ax.get_xticklabels(), rotation=35, ha="right"); fig.tight_layout()
    fig.savefig(out / "hotspot.png", dpi=150); plt.close(fig)

    # tornado figure
    top = sens[:10][::-1]
    fig, ax = plt.subplots(figsize=(8, 4.5))
    ax.barh([t[0] for t in top], [t[2] for t in top], color="#e45756", label="parameter at high")
    ax.barh([t[0] for t in top], [t[1] for t in top], color="#4c78a8", label="parameter at low")
    ax.axvline(0, color="k", lw=0.8)
    ax.set_xlabel("change in kg CO2e per kg dry biomass vs. mode"); ax.legend()
    ax.set_title(f"One-at-a-time sensitivity ({tag})"); fig.tight_layout()
    fig.savefig(out / "tornado.png", dpi=150); plt.close(fig)

    t = summary["total_per_kg_dry_biomass"]
    print(f"[{tag}] total per kg dry biomass: median {t['median']:.2f} "
          f"(5-95%: {t['p5']:.2f} to {t['p95']:.2f}) kg CO2e")
    print("Top sensitivity:", ", ".join(s["parameter"] for s in summary["sensitivity_top"][:3]))
    print("Wrote:", out)

if __name__ == "__main__":
    main()
