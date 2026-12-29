# Martian Regolith Water Extraction Simulation
**In one sentence:** this Python program simulates heating icy Martian soil to get water, then finds the heating power and time that use the least energy.

## (1) 程式功能與目的 (Purpose and Functions)

**The problem.** Astronauts on Mars would need water. Some Martian soil (called *regolith*) contains ice. Heating the soil releases the water, but energy is limited. So we ask: **how much water can we get, and what is the cheapest way (in energy) to get it?**

**What the program does**

1. **Simulates** the heating, a few seconds at a time
2. **Checks** its own calculations
3. **Searches** many power and time combinations for the one using the least energy
4. **Shows** the results as graphs and tables

There is also an optional web page (`app.py`) that makes the results easier to see and compare. The main program is `main.py`.

> **Please note:** this is a simplified model. It leaves out air pressure, uneven heating, dust, vapour movement through the soil and equipment performance, so real results could be very different. The aim is to show **how to find an optimum**: build a model, check it, then search for the best setting.

## (2) 主要原理與理論依據 (Principles and Equations)

Icy soil is heated, the ice sublimates, a condenser captures the vapour, and water is stored. The program solves the equations below in time steps of length $\Delta t$ (5 s, or 10 s in the search).

| No. | Principle | Code |
|---|---|---|
| P1 | Conservation of mass | `simulate_extraction` |
| P2 | Heat loss | `simulate_extraction` |
| P3 | Sublimation and latent heat | `simulate_extraction` |
| P4 | Conservation of energy | `simulate_extraction` |
| P5 | Condenser capture | `simulate_extraction` |
| P6 | Numerical methods | `simulate_extraction`, `validate_simulation` |
| P7 | Optimisation | `optimise_extraction`, `minimise_energy` |

### P1. Conservation of mass

$$m_{ice,0} = m\,w = m_{ice} + m_v$$

The initial ice mass $m_{ice,0}$ equals the soil mass $m$ (110 kg) times the ice mass fraction $w$ (0.05), giving 5.5 kg. At any time it is split between remaining ice $m_{ice}$ and vapour produced $m_v$.

### P2. Heat loss

$$\dot Q_{loss} = UA\,(T - T_{env})$$

The rate of heat loss $\dot Q_{loss}$ (W) is proportional to the temperature difference between the soil $T$ and the surroundings $T_{env}$ (−60 °C). The constant $UA$ is assumed to be 1 W/K. The soil never falls below $T_{env}$ here, so the loss is never negative.

### P3. Sublimation and latent heat

Sublimation is the change from solid directly to gas: $\mathrm{H_2O(s)} \rightarrow \mathrm{H_2O(g)}$. It absorbs energy called the latent heat of sublimation, $L = 2.83\times10^6$ J/kg.

When $T \ge -20$ °C and ice remains:

$$\dot Q_{sub} = 0.30\,(P_h - \dot Q_{loss}) \qquad\qquad \Delta m_v = \frac{\dot Q_{sub}\,\Delta t}{L}$$

Otherwise, $\dot Q_{sub} = 0$. Here $P_h$ is the heater power and $\Delta m_v$ is the vapour made in one step, which cannot exceed the ice remaining. The −20 °C threshold and 0.30 fraction are model assumptions.

### P4. Conservation of energy

$$P_h = \dot Q_{loss} + \dot Q_{sub} + m c_p \frac{\Delta T}{\Delta t}$$

Heater power is shared between heat loss, sublimation and warming the soil. $c_p$ is the specific heat capacity, assumed to be 800 J/(kg·K), and $\Delta T$ is the temperature rise in one step. The total energy used is $E = \sum P_h\,\Delta t$.

$P_h$ equals the rated power $P$ until the soil reaches the **target temperature** (default 20 °C). If a time step would overshoot the target, the heater power for that step is reduced to hold the temperature there. This is a simplified numerical limit, not a full temperature-control system. A more advanced model could use a feedback controller to adjust heater power. The target is a user-set limit and is not optimised.

### P5. Condenser capture

$$\Delta m_w = \eta\,\Delta m_c$$

The water stored in one step, $\Delta m_w$, is the captured vapour $\Delta m_c$ times the collection efficiency $\eta$ (0.80). $\Delta m_c$ equals $\Delta m_v$, but is limited to $\dot m_{max}\,\Delta t$, where $\dot m_{max} = 5\times10^{-5}$ kg/s. Any extra vapour is lost.

$$\text{Recovery} = \frac{m_w}{m_{ice,0}}\times100\% \qquad\qquad \text{Water efficiency} = \frac{m_w}{E_{kWh}}$$

Here $m_w$ is the total water collected and $E_{kWh}$ is the energy used in kWh.

### P6. Numerical methods

**Euler's method** assumes the rates stay constant during each short step:

$$T_{new} = T_{old} + \frac{(P_h - \dot Q_{loss} - \dot Q_{sub})\,\Delta t}{m c_p}$$

**Simpson's rule** checks the totals by fitting curves through the data points. For three points spaced $h$ apart:

$$\int f(t)\,dt \approx \frac{h}{3}\,(f_0 + 4f_1 + f_2)$$

The program also checks that energy used equals soil warming, sublimation and heat loss combined.

### P7. Optimisation

The goal is to minimise the energy $E$ while collecting at least the required water:

$$m_w \ge m_{req} = 0.3\ \text{kg}$$

A **grid search** simulates every power from 200 to 1200 W with every duration from 30 to 360 min, then picks the qualifying run with the lowest energy.

### Worked example (one 5 s step, 500 W, soil at −10 °C)

| Quantity | Result |
|---|---|
| Heat loss | 50 W |
| Sublimation power | 0.30 × 450 = 135 W |
| Vapour made | 135 × 5 ÷ 2,830,000 = 0.24 g |
| Water stored | 0.80 × 0.24 = 0.19 g |
| Temperature rise | 315 × 5 ÷ (110 × 800) = 0.018 °C |

### Limits of the model

In reality, sublimation gets faster as ice warms rather than starting suddenly at −20 °C. The model also ignores melting and boiling, so results above 0 °C are less reliable.

| Assumption | How the model treats it |
|---|---|
| Heater power | Constant at $P$ until the target temperature is reached |
| Specific heat capacity | Fixed at 800 J/(kg·K) |
| Sublimation threshold | Starts at −20 °C |
| Sublimation power | 30% of heater power left after heat loss |
| Heat loss | Linear in temperature difference, $UA$ = 1 W/K |
| Condenser | Captures at most 5×10⁻⁵ kg/s of vapour, then stores 80% of it |
| Temperature limit | Heater power is reduced to prevent overshoot |

## (3) 安裝與使用方式 (Installation and Usage)

**Environment:** Python 3.9 or newer

**Packages:** NumPy, pandas, SciPy (1.12 or newer), Matplotlib, Streamlit (for the interactive page)

```bash
pip install numpy pandas "scipy>=1.12" matplotlib streamlit
```

**Windows: if Streamlit fails to install or import** (for example `No module named 'streamlit.proto'`, which can happen with Microsoft Store Python because of long folder paths), use a virtual environment in a short folder:

```powershell
python -m venv C:\mars
C:\mars\Scripts\python.exe -m pip install streamlit numpy pandas scipy matplotlib
C:\mars\Scripts\python.exe -m streamlit run app.py
```

Run the last command from the project folder. The first two are needed only once.

**Folder layout**

```
martian_regolith_project/
├── .vscode/
│   └── settings.json          (editor settings)
├── images/                    (graphs shown in this README)
│   ├── optimisation_graphs.png
│   ├── simulation_graphs.png
│   └── surface_plot.png
├── models/
│   ├── __init__.py            (makes the folder a Python package)
│   ├── optimiser.py           (grid search)
│   ├── simulator.py           (heating and extraction model)
│   ├── validation.py          (checks the calculations)
│   └── visualisation.py       (graphs)
├── outputs/                   (saved results)
├── AI_USAGE.md                (notes on AI use)
├── app.py                     (interactive page)
├── DEVELOPMENT.md             (development notes)
├── main.py                    (main program: run this)
├── mars.jpg                   (banner picture)
└── README.md
```

**Run** from the project folder:

```bash
python main.py
```

1. Type each input, or press Enter to use the default. Percentages are typed as numbers (5 means 5 %).
2. Read the simulation results and the validation check.
3. Enter the required water (default 0.3 kg).
4. Close the graph windows to finish. Files are saved in `outputs/`.

### Interactive page (additional)

```bash
python -m streamlit run app.py
```

The page opens in a web browser. Change the inputs in the sidebar and click **RUN SIMULATION**. It offers:

- Key numbers for ice, water, energy and recovery
- A mission replay slider with process stages, gauges and a mission log
- Charts of temperature, heat loss, ice, vapour and water
- The validation check and CSV downloads
- **EXECUTE GRID SEARCH** for the minimum-energy condition, the energy-water trade-off and the efficiency surface

## (4) 執行成果展示 (Results)

### Program output (default inputs)

```
--- SIMULATION RESULTS ---
Initial ice (kg): 5.5000
Final temperature (°C): -7.4986
Water vapour produced (kg): 0.1664
Water collected (kg): 0.1331
Water recovery (%): 2.4206
Electrical energy input (kWh): 1.5000
Water efficiency (kg/kWh): 0.0888
Energy balance error (J): 0.0000

---- VALIDATION CHECK ----
Value                   Traditional      Simpson   Difference
Energy input (kWh)         1.500000     1.500000     0.000000
Water collected (kg)       0.133135     0.133197     0.000062

Mass balance: PASS
Collection efficiency: PASS
Ice never negative: PASS
Ice never increases: PASS
Finite temperatures: PASS
Energy balance: PASS
```

### Optimisation result (required water 0.3 kg)

| Power | Duration | Water | Energy | Final temperature | Efficiency |
|---|---|---|---|---|---|
| 500 W | 255 min | 0.3009 kg | 2.125 kWh | 8.24 °C | 0.142 kg/kWh |

### Application case: 500 W and 800 W for 180 min

| Power | Energy | Water collected | Water per kWh |
|---|---|---|---|
| 500 W | 1.5 kWh | 0.133 kg | 0.089 kg |
| 800 W | 2.4 kWh | 0.251 kg | 0.105 kg |

Over the same time, 800 W collects more water because the regolith reaches the sublimation temperature sooner. The minimum-energy search, which can also change the duration, selects 500 W for 0.3 kg.

### Graphs

**Graph 1: what happens over time** (default run: 500 W, 180 min)

![Temperature, ice and water over time](images/simulation_graphs.png)

- **Temperature** rises from −60 °C and ends at about −7.5 °C.
- **Ice** stays at 5.5 kg until the soil reaches −20 °C (after about two hours), then slowly falls.
- **Water** stays at zero during that warm-up, then rises to about 0.133 kg. Most of the run is spent heating the soil before any water appears.

**Graph 2: comparing power and time (the trade-off)**

![Water contour map and energy-water trade-off](images/optimisation_graphs.png)

**Default settings for this graph:**

| Setting | Default |
|---|---|
| Required water (the star) | 0.3 kg |
| Power searched | 200–1200 W, steps of 50 W |
| Duration searched | 30–360 min, steps of 5 min |
| Target temperature | 20 °C |
| Regolith mass, ice fraction | 110 kg, 5 % |
| Starting and environment temperature | −60 °C |
| Collection efficiency | 80 % |
| Time step in the search | 10 s |

The other values are the defaults listed in section (2).

The **contour map** shows how much water each pair of power and duration collects. Every pair along the 0.3 kg line meets the requirement, but they do not use the same energy. The star marks the one that uses the least.

The **trade-off graph** compares the two things we care about: water (we want more) and energy (we want less). The key question is: *for a given amount of water, what is the least energy needed?*

| Required water | Least energy | Power | Duration |
|---|---|---|---|
| 0.1 kg | 1.40 kWh | 400 W | 210 min |
| 0.2 kg | 1.75 kWh | 500 W | 210 min |
| **0.3 kg** | **2.13 kWh** | **500 W** | **255 min** |
| 0.4 kg | 2.54 kWh | 500 W | 305 min |
| 0.5 kg | 2.72 kWh | 550 W | 320 min |
| 0.6 kg | 2.95 kWh | 600 W | 355 min |

- **More water costs more energy.** A combination that uses more energy but collects no more water than another is a poor choice.
- **The first water is the most expensive.** 0.1 kg needs 1.40 kWh, but raising this to 0.6 kg (six times the water) needs only about twice the energy, because the warm-up cost is largely shared.
- **Power has to be balanced.** Low power takes longer, so more heat leaks away. High power can make vapour faster than the condenser can catch it, which wastes energy.
- **The time limit matters.** For larger amounts, the best power rises partly because the search stops at 360 minutes.
- Within the search range, the most water any combination collects is about 0.74 kg.

**Graph 3: water per unit of energy**

![Extraction efficiency surface](images/surface_plot.png)

The height of the surface is the water collected per kWh, for each power and duration. Higher is better. Short runs are near zero because the soil is still warming up.

The highest point (about 0.21 kg/kWh, at 600 W for 360 min) is **not** the same as the star in Graph 2. That point gets the most water from each kWh, but uses more energy in total. If only 0.3 kg is needed, 500 W for 255 min uses the least.

**What the graphs leave out:** in reality, sublimation gets faster as the ice heats up. In this model it switches on at −20 °C and does not speed up with temperature. So on real soil, the water curve in Graph 1 would rise gradually and get steeper as the soil warms, and the best power and duration in Graphs 2 and 3 could be different.

### Are the results correct?

The Simpson and time-step results agree closely. The small water difference comes mainly from the sudden start of vapour production at −20 °C. These checks show the calculations are consistent with each other. They do not prove that the model matches real Martian conditions.

## (5) 程式架構說明 (Program Structure)

**Flow:** `main.py` → simulate (P1–P6) → print results → validate (P6) → optimise (P7) → plot

`app.py` uses the same model functions and shows the results on a web page.

| Module | Function | What it does | How it uses the theory |
|---|---|---|---|
| `main.py` | `get_float`, `main` | Read inputs, run all steps, save CSV files | Passes the variables into the model |
| `simulator.py` | `simulate_extraction` | Calculates each time step | P1: updates ice and vapour. P2: `heat_loss`. P3: `sublimation_power`, `vapour`. P4: updates `temperature`, `energy_j`. P5: `captured`. P6: Euler time loop |
| `validation.py` | `validate_simulation` | Compares two methods and prints PASS/FAIL | P6: `cumulative_simpson`. P1: ice + vapour = initial ice. P4: energy error near zero. P5: water ≤ η × vapour |
| `optimiser.py` | `optimise_extraction` | Simulates every power and time pair | P7: builds the grid with `meshgrid` |
| `optimiser.py` | `minimise_energy` | Chooses the best case | P7: keeps cases with enough water, then takes the lowest energy |
| `visualisation.py` | `plot_simulation` | Graphs against time | Shows P1–P5 |
| `visualisation.py` | `plot_optimisation` | Contour, trade-off and 3D graphs | Shows P7 and water per energy |
| `app.py` | `html`, `style`, `panel` | Web page layout and charts | Displays the results of P1–P7 |

## (6) 參考資料來源 (References)

1. Murphy, D. M., & Koop, T. (2005). Review of the vapour pressures of ice and supercooled water for atmospheric applications. *Quarterly Journal of the Royal Meteorological Society*, 131, 1539–1565. https://doi.org/10.1256/qj.04.94 (latent heat of sublimation)
2. SciPy documentation, `scipy.integrate.cumulative_simpson`. https://docs.scipy.org/doc/scipy/reference/generated/scipy.integrate.cumulative_simpson.html
3. Harris, C. R., et al. (2020). Array programming with NumPy. *Nature*, 585, 357–362.
4. Virtanen, P., et al. (2020). SciPy 1.0: Fundamental algorithms for scientific computing in Python. *Nature Methods*, 17, 261–272.
5. McKinney, W. (2010). Data structures for statistical computing in Python. *Proceedings of the 9th Python in Science Conference*.
6. Hunter, J. D. (2007). Matplotlib: A 2D graphics environment. *Computing in Science & Engineering*, 9(3), 90–95.
7. Streamlit documentation. https://docs.streamlit.io
8. Claude (Anthropic), AI assistant used for creating program files, debugging, clean-up, the interactive page and drafting this README.
9. ChatGPT (OpenAI), AI assistant used for creating the initial program files.

**Model assumptions without a literature source:** $c_p$ = 800 J/(kg·K), the −20 °C threshold, the 0.30 sublimation power fraction, the 5×10⁻⁵ kg/s capture limit, $UA$ = 1 W/K and 80 % collection efficiency.
