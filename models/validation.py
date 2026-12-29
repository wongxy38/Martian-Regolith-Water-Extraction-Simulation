import numpy as np
from scipy.integrate import cumulative_simpson


def validate_simulation(results, summary, collection_efficiency):

    initial_ice = summary["Initial ice (kg)"]

    ice = results["Ice_Remaining_kg"].to_numpy()
    vapour = results["Vapour_Produced_kg"].to_numpy()
    water = results["Water_Collected_kg"].to_numpy()

    time = results["Time_s"].to_numpy()
    power = results["Heater_Power_W"].to_numpy()
    vapour_rate = results["Vapour_Rate_kg_s"].to_numpy()

    # Traditional calculations
    energy_traditional = (
        summary["Electrical energy input (kWh)"] * 3.6e6
    )

    water_traditional = summary["Water collected (kg)"]

    # Simpson's numerical integration (used for validation only)
    # Integrating power data over time
    energy_simpson = cumulative_simpson(
        power, x=time, initial=0
    )[-1]

    # Integrating vapour production rate over time
    water_simpson = collection_efficiency * cumulative_simpson(
        vapour_rate, x=time, initial=0
    )[-1]

    # Compare the two methods
    energy_difference = abs(
        energy_traditional - energy_simpson
    )

    water_difference = abs(
        water_traditional - water_simpson
    )

    print("\n---- VALIDATION CHECK ----")
    print(f"{'Value':<22}{'Traditional':>13}{'Simpson':>13}{'Difference':>13}")
    print(f"{'Energy input (kWh)':<22}{energy_traditional / 3.6e6:>13.6f}"
          f"{energy_simpson / 3.6e6:>13.6f}{energy_difference / 3.6e6:>13.6f}")
    print(f"{'Water collected (kg)':<22}{water_traditional:>13.6f}"
          f"{water_simpson:>13.6f}{water_difference:>13.6f}")
    print()
    
    # Physical validation
    checks = {
        "Mass balance": np.allclose(
            ice + vapour, initial_ice, atol=1e-9
        ),
        "Collection efficiency": np.all(
            water <= collection_efficiency * vapour + 1e-9
        ),
        "Ice never negative": np.all(ice >= -1e-9),
        "Ice never increases": np.all(np.diff(ice) <= 1e-9),
        "Finite temperatures": np.all(
            np.isfinite(results["Temperature_C"])
        ),
    }

    for name, passed in checks.items():
        print(f"{name}: {'PASS' if passed else 'FAIL'}")
    print()

    return all(checks.values())