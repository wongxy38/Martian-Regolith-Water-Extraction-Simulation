from models.simulator import simulate_extraction
from models.optimiser import optimise_extraction
from models.visualisation import plot_simulation, plot_optimisation
from models.validation import validate_simulation
from pathlib import Path
import numpy as np
from models.optimiser import optimise_extraction, minimise_energy

def get_float(prompt, default):
    raw = input(f"{prompt} [{default}]: ").strip()
    return float(raw) if raw else float(default)

def main():
    print("\nMARTIAN REGOLITH WATER EXTRACTION SIMULATOR")
    print("Press Enter to use the suggested default values.\n")

    params = {
        "regolith_mass": get_float("Regolith mass (kg)", 110),
        "water_content": get_float("Initial water content (%)", 5) / 100,
        "heating_power": get_float("Heating power (W)", 500),
        "target_temperature": get_float("Target temperature (°C)", -5),
        "duration_min": get_float("Operating duration (min)", 180),
        "initial_temperature": get_float("Initial regolith temperature (°C)", -60),
        "environment_temperature": get_float("Environment temperature (°C)", -60),
        "heat_loss_coefficient": get_float("Heat-loss coefficient UA (W/K)", 1),
        "collection_efficiency": get_float("Collection efficiency (%)", 80) / 100,
    }

    results, summary = simulate_extraction(**params, dt=5)

    #Simulation result
    print("\n--- SIMULATION RESULTS ---")
    for key, value in summary.items():
        print(f"{key}: {value:.4f}")

    #Validation check
    if not validate_simulation(results, summary, params["collection_efficiency"]):
        raise SystemExit("Validation failed - check the model before using results.")
    
    Path("outputs").mkdir(exist_ok=True)
    results.to_csv("outputs/simulation_results.csv", index=False)

    #Optimisation
    required_water = get_float("Required water (kg)", 0.3)

    print("\nRunning grid-search optimisation...")
    optimisation, _ = optimise_extraction(
        base_params=params,
        power_values=np.arange(200, 1201, 50),
        duration_values=np.arange(30, 361, 5),
        dt=10
    )
    best = minimise_energy(optimisation, required_water)
    optimisation.to_csv("outputs/optimisation_results.csv", index=False)

    print("\n--- MINIMUM-ENERGY OPERATING CONDITION ---")
    if best is None:
        print("The required water cannot be collected within these power and time ranges.")
    else:
        print(best.to_string())

    plot_simulation(results, params["target_temperature"])
    plot_optimisation(optimisation, best, required_water)

    print("\nFinished. Graphs and CSV files are saved in the outputs folder.")


if __name__ == "__main__":
    main()