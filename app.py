import base64
import io
from contextlib import redirect_stdout
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import streamlit as st

from models.simulator import simulate_extraction
from models.validation import validate_simulation
from models.optimiser import optimise_extraction, minimise_energy

st.set_page_config(page_title="ARES | Mars Resource Operations",
                   page_icon="🔴", layout="wide")


def html(code):
    """Show HTML. Joining the lines stops Markdown treating it as code."""
    st.markdown(" ".join(line.strip() for line in code.splitlines()),
                unsafe_allow_html=True)


html("""
<style>
.stApp {background:#15181d; color:#e6e8ec;}
header[data-testid="stHeader"] {background:#15181d;}
.block-container {max-width:1100px; padding-top:3.5rem;}
[data-testid="stSidebar"] {background:#1c2027;}
h1,h2,h3,p,label {color:#e6e8ec !important;}
.flow {display:grid; grid-template-columns:repeat(5,1fr); gap:8px;}
.stage {background:#20242b; border:1px solid #353c47; border-radius:10px; padding:12px; text-align:center; opacity:.5;}
.stage.on {opacity:1; border-color:#f28c55; box-shadow:0 0 14px #f28c5566; animation:pulse 2s infinite;}
.icon {font-size:28px;}
@keyframes pulse {50% {box-shadow:0 0 3px #f28c5533;}}
.gauges {display:flex; gap:28px; align-items:center; flex-wrap:wrap; margin-top:16px; text-align:center;}
.tank {width:80px; height:150px; margin:auto; border:2px solid #69727f; border-radius:14px; display:flex; flex-direction:column; justify-content:flex-end; overflow:hidden;}
.liquid {background:linear-gradient(#5fd0f5,#1769aa);}
.lava {background:linear-gradient(#ffb347,#c0392b);}
.log {flex:1; min-width:260px; text-align:left; background:#0f1115; border-left:3px solid #3ddc84; border-radius:8px; padding:14px; font-family:monospace; line-height:2;}
.stDownloadButton button {background:#252a31; color:#e6e8ec; border:1px solid #444c58;}
.stButton button p, .stFormSubmitButton button p {color:white !important;}
.top {display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; margin-bottom:10px;}
.brand {color:#f28c55; font-size:32px; font-weight:800;}
.online {background:#0f3320; color:#3ddc84; font-size:13px; font-weight:700; border-radius:20px; padding:3px 10px; margin-left:12px;}
.muted {color:#9ca5b1; font-size:14px;}
.banner {display:block; width:100%; height:300px; box-sizing:border-box; border-radius:28px; background-size:cover; background-position:center;}
.fallback {background:linear-gradient(170deg,#c9784a 0%,#a84f2c 45%,#5c2a1c 100%);}
.title {font-size:27px; font-weight:800; margin-top:14px;}
.cards {display:grid; grid-template-columns:repeat(auto-fit,minmax(170px,1fr)); gap:10px; margin:14px 0 24px;}
.card {background:#252a31; border-radius:9px; padding:12px;}
.value {color:#f28c55; font-size:24px; font-weight:750;}
.label {color:#aab2bc; font-size:12px;}
.heading {font-size:21px; font-weight:800; margin:22px 0 10px;}
.opt {background:#2b261f; border-radius:10px; padding:20px; margin:26px 0 12px;}
.stButton button, .stFormSubmitButton button {background:#d96b3f; color:white; border:none;}
/* Mars theme: stars, dusty sky and red horizon */
.stApp {background:
  radial-gradient(1.5px 1.5px at 20px 30px, #fff9, transparent),
  radial-gradient(1px 1px at 130px 90px, #fff7, transparent),
  radial-gradient(1px 1px at 200px 170px, #ffd9b399, transparent),
  radial-gradient(ellipse 130% 45% at 50% 108%, #c4572b 0%, #7a2e1b 45%, transparent 72%),
  linear-gradient(180deg, #0b0910 0%, #1c0f12 45%, #3a1710 100%);
  background-size: 230px 230px, 230px 230px, 230px 230px, 100% 100%, 100% 100%;
  background-attachment: fixed;}
header[data-testid="stHeader"] {background:transparent;}
[data-testid="stSidebar"] {background:linear-gradient(180deg,#1a0e0e,#3b1a12); border-right:1px solid #8a3f27;}
.card, .stage {background:#2a1512cc; border:1px solid #7d3a25;}
.stage.on {border-color:#ff9a5c;}
.opt {background:#3a1d13cc; border:1px solid #8a3f27;}
.log {background:#140a0acc;}
</style>
""")

# ---------- Sidebar inputs ----------
with st.sidebar.form("inputs"):
    st.subheader("Mission Controls")
    params = {
        "regolith_mass": st.number_input("Regolith mass (kg)", 1.0, value=110.0),
        "water_content": st.slider("Water content (%)", 0.0, 20.0, 5.0) / 100,
        "heating_power": st.slider("Heating power (W)", 200, 1200, 500, 50),
        "target_temperature": st.number_input("Target temperature (°C)", value=20.0),
        "duration_min": st.slider("Duration (min)", 30, 360, 180, 5),
        "initial_temperature": st.number_input("Initial temperature (°C)", value=-60.0),
        "environment_temperature": st.number_input("Environment temperature (°C)", value=-60.0),
        "heat_loss_coefficient": st.number_input("Heat-loss coefficient UA (W/K)", 0.0, value=1.0),
        "collection_efficiency": st.slider("Collection efficiency (%)", 0, 100, 80) / 100,
    }
    required = st.number_input("Required water (kg)", 0.0, value=0.3)
    st.form_submit_button("▶ RUN SIMULATION")

results, summary = simulate_extraction(**params, dt=5)
minutes = results["Time_s"] / 60

# ---------- Header, picture and key numbers ----------
# Accept any picture whose name starts with "mars", next to app.py
folder = Path(__file__).parent
photos = [f for f in folder.iterdir() if f.name.lower().startswith("mars")
          and f.suffix.lower() in (".jpg", ".jpeg", ".png", ".webp", ".avif")]
if photos:
    kind = photos[0].suffix.lower()[1:].replace("jpg", "jpeg")
    data_url = base64.b64encode(photos[0].read_bytes()).decode()
    banner = f'<div class="banner" style="background-image:url(data:image/{kind};base64,{data_url})"></div>'
else:
    banner = '<div class="banner fallback"></div>'
    st.caption(f"No picture found. Put mars.jpg in: {folder}")

cards = [
    (f"{summary['Initial ice (kg)']:.2f} kg", "ICE INVENTORY"),
    (f"{summary['Water collected (kg)']:.3f} kg", "WATER RECOVERED"),
    (f"{summary['Electrical energy input (kWh)']:.2f} kWh", "ENERGY INPUT"),
    (f"{summary['Water recovery (%)']:.2f}%", "RECOVERY RATE"),
]
card_html = "".join(
    f'<div class="card"><div class="value">{v}</div><div class="label">{n}</div></div>'
    for v, n in cards)

html(f"""
<div class="top">
<div><span class="brand">ARES</span><span class="online">SYSTEM ONLINE</span></div>
<div class="muted">MARS RESOURCE OPERATIONS / 01</div>
</div>
{banner}
<div class="title">WATER EXTRACTION CONTROL</div>
<div class="muted">THERMAL PROCESSING AND RESOURCE RECOVERY</div>
<div class="cards">{card_html}</div>
""")


def style(ax, title):
    ax.set_facecolor("#1c0f0f")
    ax.set_title(title, color="white", fontsize=10)
    ax.tick_params(colors="#c0c6ce", labelsize=8)
    ax.grid(alpha=0.15)
    for spine in ax.spines.values():
        spine.set_color("#6b6428")


def panel(column, title, y, colour, unit):
    fig, ax = plt.subplots(figsize=(4, 2.6), facecolor="#1c0f0f")
    ax.plot(minutes, y, color=colour)
    style(ax, title)
    ax.set_xlabel("Time (min)", color="#c0c6ce", fontsize=8)
    ax.set_ylabel(unit, color="#c0c6ce", fontsize=8)
    fig.tight_layout()
    column.pyplot(fig)
    plt.close(fig)


# ---------- Mission replay ----------
html('<div class="heading">MISSION REPLAY</div>')
end = int(params["duration_min"])
now = st.slider("Drag to move through the mission (min)", 0, end, end, key=f"replay{end}")
row = results.iloc[(minutes - now).abs().idxmin()]
temp, water = row["Temperature_C"], row["Water_Collected_kg"]
heating = now > 0 and temp < params["target_temperature"]
subliming = row["Vapour_Produced_kg"] > 0

stages = [("⛏️", "REGOLITH", "LOADED", True),
          ("🔥", "HEATER", "HEATING" if heating else "STANDBY", heating),
          ("💨", "SUBLIMATION", "ACTIVE" if subliming else "WAITING", subliming),
          ("❄️", "CONDENSER", "CAPTURING" if water > 0 else "WAITING", water > 0),
          ("💧", "WATER TANK", f"{water:.3f} kg", water > 0)]
html('<div class="flow">' + "".join(
    f'<div class="stage {"on" if on else ""}"><div class="icon">{icon}</div>'
    f'<div class="label">{name}</div><b>{state}</b></div>'
    for icon, name, state, on in stages) + "</div>")

fill = min(water / required, 1.0) * 100 if required > 0 else 100
heat = max(0, min((temp + 60) / 80, 1)) * 100  # scale: -60 to 20 °C
html(f"""
<div class="gauges">
<div><div class="tank"><div class="liquid" style="height:{fill:.0f}%"></div></div>
<div class="label">WATER TARGET {fill:.0f}%</div></div>
<div><div class="tank"><div class="lava" style="height:{heat:.0f}%"></div></div>
<div class="label">TEMPERATURE {temp:.1f} °C</div></div>
<div class="log"><b>MISSION LOG</b><br>
🟢 0 min: system started<br>
{"🟠" if subliming else "⚪"} Sublimation threshold (-20 °C): {"reached" if subliming else "not reached"}<br>
{"🔵" if water > 0 else "⚪"} Water captured: {water * 1000:.0f} g (about {water:.2f} L)<br>
{"✅" if water >= required else "⏳"} Requirement of {required:.2f} kg: {"met" if water >= required else "not yet met"}
</div></div>
""")

# ---------- Telemetry grid ----------
html('<div class="heading">THERMAL SYSTEM TELEMETRY</div>')
a, b, c = st.columns(3)
panel(a, "Regolith temperature", results["Temperature_C"], "#ff2e55", "°C")
panel(b, "Heat loss", results["Heat_Loss_W"], "#f5c518", "W")
panel(c, "Ice remaining", results["Ice_Remaining_kg"], "#22a7f0", "kg")

html('<div class="heading">RESOURCE MONITORING</div>')
a, b, c = st.columns(3)
panel(a, "Vapour produced", results["Vapour_Produced_kg"], "#f28c55", "kg")
panel(b, "Water collected", results["Water_Collected_kg"], "#2ee59d", "kg")
with c:
    done = min(summary["Water collected (kg)"] / required, 1.0) if required > 0 else 1.0
    st.metric("Final temperature", f"{summary['Final temperature (°C)']:.1f} °C")
    st.metric("Water per energy", f"{summary['Water efficiency (kg/kWh)']:.3f} kg/kWh")
    st.progress(done, text=f"Water requirement: {done:.0%}")

with st.expander("VALIDATION CHECK"):
    output = io.StringIO()
    with redirect_stdout(output):
        passed = validate_simulation(results, summary, params["collection_efficiency"])
    st.code(output.getvalue(), language="text")
    if not passed:
        st.error("Validation failed")

st.download_button("Download simulation data", results.to_csv(index=False),
                   "simulation_results.csv", "text/csv")

# ---------- Optimisation centre ----------
html("""
<div class="opt">
<div class="value" style="font-size:18px">OPTIMISATION CENTRE</div>
<div class="title">MINIMUM ENERGY SEARCH</div>
<div class="muted">POWER × DURATION × WATER RECOVERY</div>
</div>
""")

key = str((params, required))
if st.button("EXECUTE GRID SEARCH"):
    st.session_state.searched = key
if st.session_state.get("searched") == key:
    with st.spinner("Searching..."):
        out = optimise_extraction(params, np.arange(200, 1201, 50), np.arange(30, 361, 5))
        data = out[0] if isinstance(out, tuple) else out  # works with either optimiser version
        best = minimise_energy(data, required)

    if best is None:
        st.warning("The required water cannot be collected in these ranges.")
    else:
        st.success(f"{best['Power_W']:.0f} W for {best['Duration_min']:.0f} min: "
                   f"{best['Water_Collected_kg']:.3f} kg using {best['Energy_kWh']:.3f} kWh")

    grid = data.pivot(index="Duration_min", columns="Power_W", values="Water_Collected_kg")
    fig, ax = plt.subplots(figsize=(10, 4.5), facecolor="#1c0f0f")
    filled = ax.contourf(grid.columns, grid.index, grid.to_numpy(), levels=15, cmap="inferno")
    bar = fig.colorbar(filled, ax=ax)
    bar.ax.tick_params(colors="#c0c6ce")
    if best is not None:
        ax.scatter(best["Power_W"], best["Duration_min"], marker="*", s=250,
                   color="#55e5d0", edgecolor="black", zorder=5)
    style(ax, "Water collected (kg)")
    ax.grid(False)
    ax.set_xlabel("Heating power (W)", color="#c0c6ce")
    ax.set_ylabel("Duration (min)", color="#c0c6ce")
    st.pyplot(fig)
    plt.close(fig)
    left, right = st.columns(2)
    fig, ax = plt.subplots(figsize=(6, 5), facecolor="#1c0f0f")
    ax.scatter(data["Energy_kWh"], data["Water_Collected_kg"], c=data["Power_W"], cmap="plasma", s=8)
    ax.axhline(required, color="#55bbd8", ls="--")
    style(ax, "Energy-water trade-off")
    ax.set_xlabel("Energy (kWh)", color="#c0c6ce")
    ax.set_ylabel("Water (kg)", color="#c0c6ce")
    left.pyplot(fig)
    plt.close(fig)

    energy = data.pivot(index="Duration_min", columns="Power_W", values="Energy_kWh")
    fig = plt.figure(figsize=(6, 5), facecolor="#1c0f0f")
    ax = fig.add_subplot(projection="3d")
    ax.set_facecolor("#1c0f0f")
    x, y = np.meshgrid(grid.columns, grid.index)
    ax.plot_surface(x, y, grid.to_numpy() / energy.to_numpy(), cmap="inferno")
    ax.set_title("Water per energy (kg/kWh)", color="white", fontsize=10)
    ax.set_xlabel("Power (W)", color="#c0c6ce")
    ax.set_ylabel("Duration (min)", color="#c0c6ce")
    ax.tick_params(colors="#c0c6ce", labelsize=8)
    ax.view_init(elev=28, azim=-125)
    right.pyplot(fig)
    plt.close(fig)

    st.download_button("Download optimisation data", data.to_csv(index=False),
                       "optimisation_results.csv", "text/csv")