import numpy as np
import pandas as pd
from models.simulator import simulate_extraction

def optimise_extraction(base_params, power_values, duration_values, energy_limit_kwh=2.0, dt=10):
    """
    Grid search: test every heating-power/duration pair and select the
    feasible case that collects the most water.
    meshgrid() creates all combinations of the two input ranges.
    """
    power_grid, duration_grid = np.meshgrid(power_values, duration_values)
    rows = []

    #zip() pairs corresponding elements from two arrays
    #ravel() converts a multidimensional array into one-dimensional array
    for power, duration in zip(power_grid.ravel(), duration_grid.ravel()):
        params = dict(base_params) #creates a copy of original input
        params["heating_power"] = float(power)
        params["duration_min"] = float(duration)

        #**params passes dictionary values
        _, summary = simulate_extraction(**params, dt=dt)
        energy = summary["Electrical energy input (kWh)"]
        rows.append({
            "Power_W": power,
            "Duration_min": duration,
            "Water_Collected_kg": summary["Water collected (kg)"],
            "Energy_kWh": energy,
            "Final_Temperature_C": summary["Final temperature (°C)"],
            "Efficiency_kg_kWh": summary["Water efficiency (kg/kWh)"]
        })

    data = pd.DataFrame(rows)
    # Pandas filtering to obtain best combination to satisfy energy limit
    # With maximum water collected
    feasible = data[data["Energy_kWh"] <= energy_limit_kwh]
    best = None if feasible.empty else feasible.loc[feasible["Water_Collected_kg"].idxmax()]
    return data, best

def minimise_energy(data, required_water_kg):
    # Pandas filtering to obtain best combination to satisfy water collected
    # With minimum energy required
    feasible = data[data["Water_Collected_kg"] >= required_water_kg]
    if feasible.empty:
        return None
    return feasible.loc[feasible["Energy_kWh"].idxmin()]