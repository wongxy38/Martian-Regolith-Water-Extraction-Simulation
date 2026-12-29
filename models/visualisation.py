from pathlib import Path
import matplotlib.pyplot as plt
import numpy as np

# whenever the code saves something, save to folder "outputs"
OUTPUT_DIR = Path("outputs")
# create a folder and doesn't raise error if it existed
OUTPUT_DIR.mkdir(exist_ok=True)

# Setting graph appearance
plt.rcParams.update({
    "font.family": "serif", "font.size": 11,
    "axes.titlesize": 12, "axes.titleweight": "bold",
    "axes.grid": True, "grid.alpha": 0.3, "grid.linestyle": ":",
    "xtick.direction": "in", "ytick.direction": "in",
    "lines.linewidth": 2, "legend.fontsize": 9,
})

def plot_simulation(results, target_temperature):
    t = results["Time_s"] / 60
    fig, axes = plt.subplots(3, 1, figsize=(8, 10), sharex=True)
    temp_ax, ice_ax, water_ax = axes

    temp_ax.plot(t, results["Temperature_C"], color="firebrick", label="Regolith")
    temp_ax.axhline(target_temperature, color="black", ls="--", lw=1, label="Target")
    temp_ax.axhline(-20, color="gray", ls=":", lw=1.5, label="Sublimation threshold")
    temp_ax.set(title="(a) Regolith temperature", ylabel="Temperature (°C)")
    temp_ax.set_ylim(top=max(target_temperature, results["Temperature_C"].max()) + 5)

    ice_ax.plot(t, results["Ice_Remaining_kg"], color="navy")
    ice_ax.set(title="(b) Ice remaining", ylabel="Mass (kg)")

    water_ax.plot(t, results["Vapour_Produced_kg"], color="darkorange",
                  ls="--", label="Vapour produced")
    water_ax.plot(t, results["Water_Collected_kg"], color="teal", label="Water collected")
    water_ax.set(title="(c) Vapour and water", ylabel="Mass (kg)", xlabel="Time (min)")

    temp_ax.legend()
    water_ax.legend()
    water_ax.set_xlim(0, t.max())

    fig.tight_layout()
    fig.savefig(OUTPUT_DIR / "simulation_graphs.png", dpi=300, bbox_inches="tight")
    plt.show()
    plt.close(fig)

def plot_optimisation(data, best, required_water=None):
    grid = data.pivot(index="Duration_min", columns="Power_W", values="Water_Collected_kg")
    power, duration = np.meshgrid(grid.columns, grid.index)
    water = grid.to_numpy()

    # Figure 1: contour plot and energy-water trade-off
    fig, (ax, trade) = plt.subplots(1, 2, figsize=(13, 5.5))

    filled = ax.contourf(power, duration, water, levels=15, cmap="viridis")
    fig.colorbar(filled, ax=ax, label="Water collected (kg)")
    if required_water is not None and water.min() < required_water < water.max():
        ax.contour(power, duration, water, levels=[required_water], colors="red")
    ax.grid(False)
    ax.set(title="(a) Water collected", xlabel="Heating power (W)",
           ylabel="Duration (min)")

    points = trade.scatter(data["Energy_kWh"], data["Water_Collected_kg"],
                           c=data["Power_W"], cmap="plasma", s=10)
    fig.colorbar(points, ax=trade, label="Heating power (W)")
    ordered = data.sort_values(["Energy_kWh", "Water_Collected_kg"],
                               ascending=[True, False])
    trade.plot(ordered["Energy_kWh"], ordered["Water_Collected_kg"].cummax(),
               color="black", label="Most water for a given energy")
    if required_water is not None:
        trade.axhline(required_water, color="red", ls="--", label="Required water")
    trade.set(title="(b) Energy-water trade-off", xlabel="Energy used (kWh)",
              ylabel="Water collected (kg)")

    if best is not None:
        ax.scatter(best["Power_W"], best["Duration_min"], marker="*", s=220,
                   color="red", edgecolor="black", zorder=5, clip_on=False)
        trade.scatter(best["Energy_kWh"], best["Water_Collected_kg"], marker="*",
                      s=220, color="red", edgecolor="black", zorder=5,
                      label="Minimum energy")
    trade.legend()
    fig.tight_layout()
    fig.savefig(OUTPUT_DIR / "optimisation_graphs.png", dpi=300, bbox_inches="tight")

    # Figure 2: 3D surface, kept separately
    fig3d = plt.figure(figsize=(8, 6))
    ax3d = fig3d.add_subplot(projection="3d")
    efficiency = water / data.pivot(index="Duration_min", columns="Power_W",
                                    values="Energy_kWh").to_numpy()
    ax3d.plot_surface(power, duration, efficiency, cmap="viridis")
    ax3d.set(title="Water extraction efficiency", xlabel="Heating power (W)",
             ylabel="Duration (min)", zlabel="Water per energy (kg/kWh)")
    ax3d.view_init(elev=28, azim=-125)
    fig3d.savefig(OUTPUT_DIR / "surface_plot.png", dpi=300, bbox_inches="tight")
    plt.show()
    plt.close("all")
