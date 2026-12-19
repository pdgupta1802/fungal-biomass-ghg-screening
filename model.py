"""Screening-level cradle-to-gate GHG model: fungal biomass from sugar.
Functional unit: 1 kg dry biomass at the factory gate (also per kg protein).
Works on scalars or numpy arrays, so the same code runs the point estimate and Monte Carlo.

Excluded (state this in any write-up): capital goods, transport, wastewater treatment,
packaging, biogenic CO2 from the fermentation (treated as neutral), land-use change.
Simplifications: batch reactor fully occupied for the fermentation time only; inputs sampled
independently (yield and oxygen demand are physiologically linked, which this ignores).
"""
import numpy as np

O2_MASS_FRACTION_AIR = 0.2314       # kg O2 / kg air (physical constant)
NH3_PER_N = 17.031 / 14.007         # kg NH3 per kg N (stoichiometry)
KWH_PER_MJ = 1.0 / 3.6

STEPS = ["sugar", "nitrogen_source", "salts", "aeration", "agitation",
         "cooling", "sterilization", "dewatering", "drying"]

def footprint(p):
    """p: dict name -> float or array. Returns dict step -> kg CO2e per kg dry biomass."""
    broth_m3_per_kg = 1.0 / p["titer_kg_per_m3"]

    sugar = (1.0 / p["yield_xs"]) * p["ef_sugar"]
    nitrogen = p["n_fraction"] * NH3_PER_N * p["ef_nh3"]
    salts = p["salts_kg_per_kg"] * p["ef_salts"]

    air_kg = p["y_xo"] / (O2_MASS_FRACTION_AIR * p["o2_utilization"])
    aeration = air_kg * p["air_compression_kwh_per_kg"] * p["ef_electricity"]

    agitation = (p["power_per_volume_kw_per_m3"] * p["fermentation_time_h"]
                 * broth_m3_per_kg) * p["ef_electricity"]

    cooling_kwh = (p["y_xo"] * p["heat_mj_per_kg_o2"] / p["cooling_cop"]) * KWH_PER_MJ
    cooling = cooling_kwh * p["ef_electricity"]

    steam_mj = p["sterilization_mj_per_m3"] * broth_m3_per_kg
    sterilization = steam_mj / p["boiler_efficiency"] * p["ef_fuel"]

    dewatering = p["dewatering_kwh_per_m3"] * broth_m3_per_kg * p["ef_electricity"]

    s, d = p["solids_after_dewatering"], p["final_dryness"]
    water_kg = (1 - s) / s - (1 - d) / d          # kg water evaporated per kg dry biomass
    drying = np.maximum(water_kg, 0) * p["drying_mj_per_kg_water"] * p["ef_fuel"]

    return {"sugar": sugar, "nitrogen_source": nitrogen, "salts": salts,
            "aeration": aeration, "agitation": agitation, "cooling": cooling,
            "sterilization": sterilization, "dewatering": dewatering, "drying": drying}

def total(p):
    return sum(footprint(p).values())
