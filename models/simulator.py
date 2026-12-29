import numpy as np
import pandas as pd

LATENT_HEAT = 2.83e6  # J/kg, approximate latent heat of sublimation of water ice

def simulate_extraction(
    regolith_mass,
    water_content,
    heating_power,
    target_temperature,
    duration_min,
    initial_temperature=-60,
    environment_temperature=-60,
    heat_loss_coefficient=1.0,
    collection_efficiency=0.80,
    dt=5
):
    """
    Simple time-step model.
    A fixed fraction of the power remaining after heat loss is allocated to sublimation
    once the regolith reaches the assumed sublimation threshold (-20 °C).
    Heating stops when the target temperature is reached.
    """
    if regolith_mass <= 0 or not 0 <= water_content <= 1:
        raise ValueError("Mass must be positive and water content must be between 0 and 1.")
    if heating_power < 0 or duration_min <= 0 or dt <= 0:
        raise ValueError("Power must be non-negative; duration and dt must be positive.")
    if heat_loss_coefficient < 0 or not 0 <= collection_efficiency <= 1:
        raise ValueError("Invalid heat-loss coefficient or collection efficiency.")

    cp = 800.0  # J/(kg K), simplified assumed bulk specific heat
    sublimation_threshold = -20.0  # °C, simplified model threshold
    sublimation_power_fraction = 0.30

    initial_ice = regolith_mass * water_content
    remaining_ice = initial_ice
    temperature = initial_temperature
    total_vapour = 0.0
    total_collected = 0.0

    loss_j = 0.0
    power_log = []
    vapour_rate_log = []
    energy_j=0.0

    duration_s = duration_min * 60
    time = np.arange(0, duration_s, dt, dtype=float)
    if len(time) == 0 or time[-1] < duration_s:#to add missing time
        time = np.append(time, duration_s)

    rows = [{
        "Time_s": 0.0,
        "Temperature_C": temperature,
        "Ice_Remaining_kg": remaining_ice,
        "Vapour_Produced_kg": total_vapour,
        "Water_Collected_kg": total_collected,
        "Heat_Loss_W": heat_loss_coefficient * (temperature - environment_temperature)
    }]

    for i in range(len(time) - 1):
        step = time[i + 1] - time[i]
        # Making sure heat loss is not negative
        heat_loss = max(0.0, heat_loss_coefficient * (temperature - environment_temperature))
        heater_power = heating_power if temperature <= target_temperature else 0.0
        available_power = max(0.0, heater_power - heat_loss)

        sublimation_power = 0.0
        vapour=0.0
        if temperature >= sublimation_threshold and remaining_ice > 0:
            sublimation_power = sublimation_power_fraction * available_power
            possible_vapour = sublimation_power * step / LATENT_HEAT
            # Making sure vapour produced doesn't exceed remaining ice
            vapour = min(possible_vapour, remaining_ice)
            sublimation_power = vapour * LATENT_HEAT / step
        else:
            vapour = 0.0

        # Energy balance: heating power - heat loss - energy used for sublimation
        net_power = heater_power - heat_loss - sublimation_power
        temperature += (net_power / (regolith_mass * cp)) * step
        # Prevent temperature from exceeding target
        # Calculates the power needed to reach target exactly
        if heater_power > 0 and temperature > target_temperature:
            surplus = (temperature - target_temperature) * regolith_mass * cp / step
            heater_power = max(0.0, heater_power - surplus) # Reduces heater power by deducting excess power responsible for overshoot
            temperature = target_temperature
        
        energy_j += heater_power*step
        loss_j += heat_loss * step
        power_log.append(heater_power)

        remaining_ice -= vapour
        total_vapour += vapour
        
        max_condense_rate = 5e-5   # kg/s, placeholder: replace with a justified value
        captured = min(vapour, max_condense_rate * step)
        total_collected += captured * collection_efficiency
        vapour_rate_log.append(captured / step)

        rows.append({
            "Time_s": time[i + 1],
            "Temperature_C": temperature,
            "Ice_Remaining_kg": remaining_ice,
            "Vapour_Produced_kg": total_vapour,
            "Water_Collected_kg": total_collected,
            "Heat_Loss_W": heat_loss
        })

    frame = pd.DataFrame(rows)
    # Store the rates so that validation.py can integrate them.
    # Repeat the last value so there is one value per time point.
    frame["Heater_Power_W"] = power_log + [power_log[-1]]
    frame["Vapour_Rate_kg_s"] = vapour_rate_log + [vapour_rate_log[-1]]

    sensible_j = regolith_mass * cp * (temperature - initial_temperature)
    latent_j = total_vapour * LATENT_HEAT
    # Calculates difference between supplied energy and sum of energy accounted
    balance_error = energy_j - (sensible_j + latent_j + loss_j)

    energy_kwh = energy_j / 3.6e6
    recovery = (total_collected / initial_ice * 100) if initial_ice > 0 else 0.0
    summary = {
        "Initial ice (kg)": initial_ice,
        "Final temperature (°C)": temperature,
        "Water vapour produced (kg)": total_vapour,
        "Water collected (kg)": total_collected,
        "Water recovery (%)": recovery,
        "Electrical energy input (kWh)": energy_kwh,
        "Water efficiency (kg/kWh)": total_collected / energy_kwh if energy_kwh > 0 else 0.0,
        "Energy balance error (J)": balance_error
    }
    return frame, summary