# Martian Regolith Water Extraction Simulation
This project aims to develop a Python-based simulation of water extraction system from  ice-bearing Martian regolith by modelling thermal heating, ice sublimation, vapour collection,  and to optimise operating conditions to maximise water recovery while minimising energy  consumption.

## (1) 程式功能與目的 (Purpose and Functions)

**Problem.** Water ice in Martian regolith could supply a future mission, but heating it costs energy. This program estimates how much water can be extracted by heating a batch of icy regolith, and which heating power and duration reach a required amount of water with the least energy.

**Main functions**

- Time-step simulation of temperature, remaining ice, vapour produced and water collected
- Validation: comparison with Simpson's rule, plus physical checks
- Grid search for the minimum-energy operating condition
- Graphs (PNG) and data tables (CSV)

**Additional interactive page.** A Streamlit page (`app.py`) is included as an additional, more readable way to visualise and compare the data in a straightforward way. It uses the same model files as `main.py`, which remains the main program.

**Scope and limitations.** The practical results of this simulation might be far from a realistic situation, because many factors are simplified or left out, such as Martian atmospheric pressure, uneven temperature inside the regolith, vapour transport through the soil, dust, and equipment performance. The point of this project is **the process of finding an optimum**: building a model, checking the calculations, and searching for the operating condition that meets the water target with the least energy. The model has not been validated against experiments, so the optimum applies only to this model and its assumptions.

## (2) 主要原理與理論依據 (Principles and Equations)

### Variables

| Symbol | Meaning | Unit | Value / default |
|---|---|---|---|
| $m$ | Regolith mass | kg | 110 |
| $w$ | Water (ice) mass fraction | – | 0.05 |
| $P$ | Rated heating power | W | 500 |
| $P_h$ | Heater power actually used in a step | W | calculated |
| $T$ | Regolith temperature | °C | starts at −60 |
| $T_{env}$ | Environment temperature | °C | −60 |
| $T_{target}$ | Target temperature | °C | 20 |
| $UA$ | Heat-loss coefficient | W/K | 1 |
| $c_p$ | Specific heat of bulk regolith | J/(kg·K) | 800 (assumed) |
| $L$ | Latent heat of sublimation of ice | J/kg | 2.83×10⁶ |
| $\eta$ | Collection efficiency | – | 0.80 |
| $\Delta t$ | Time step | s | 5 (10 in optimisation) |
| $t_d$ | Operating duration | min | 180 |

### Equations

**Initial ice**

$$m_{ice,0} = m\,w$$

**Heat loss** (lumped model: the whole batch has one temperature)

$$\dot Q_{loss} = \max\left(0,\; UA\,(T - T_{env})\right)$$

**Power for sublimation.** When $T \ge -20$ °C and ice remains, 30 % of the available power is used to sublimate ice (assumed). Otherwise it is zero.

$$\dot Q_{sub} = 0.30\,\max(0,\; P_h - \dot Q_{loss})$$

**Vapour produced in one step**

$$\Delta m_v = \min\left(\frac{\dot Q_{sub}\,\Delta t}{L},\; m_{ice}\right)$$

**Energy balance and temperature update** (explicit Euler method)

$$T^{n+1} = T^n + \frac{(P_h - \dot Q_{loss} - \dot Q_{sub})\,\Delta t}{m\,c_p}$$

The heater gives $P_h = P$ while $T \le T_{target}$. If a step would overshoot the target, $P_h$ is reduced and $T$ is held at $T_{target}$.

**Water collected.** The condenser captures at most 5×10⁻⁵ kg/s (placeholder assumption).

$$\Delta m_w = \eta\,\min(\Delta m_v,\; 5\times10^{-5}\,\Delta t)$$

**Energy, recovery and efficiency**

$$E = \sum P_h\,\Delta t \qquad R = \frac{m_w}{m_{ice,0}}\times 100\% \qquad \text{efficiency} = \frac{m_w}{E\ (\text{kWh})}$$

**Energy balance error**

$$\varepsilon = E - \left[m c_p (T_{end} - T_0) + L\,m_v + \sum \dot Q_{loss}\,\Delta t\right]$$

where $T_0$ and $T_{end}$ are the first and final temperatures, and $m_v$ and $m_w$ are the total vapour produced and water collected.

**Simpson's rule** (used for validation). For equally spaced points with spacing $h$:

$$\int_{t_0}^{t_2} f(t)\,dt \approx \frac{h}{3}\left(f_0 + 4f_1 + f_2\right)$$

It is applied to heater power (giving energy) and to the captured vapour rate (multiplied by $\eta$, giving water), using SciPy's `cumulative_simpson`.

**Optimisation**

$$\min_{P,\,t_d} E(P,t_d) \quad \text{subject to} \quad m_w(P,t_d) \ge m_{required}$$

The search covers $P$ = 200 to 1200 W (step 50 W) and $t_d$ = 30 to 360 min (step 5 min). No energy limit is applied.

### Detailed explanation of the principles

**Why sublimation.** Mars has a very low air pressure (about 600 Pa on average), close to the triple point of water (about 612 Pa). With little water vapour in the surroundings, warmed ice tends to turn directly into vapour, which is then condensed and collected.

**Sensible and latent heat.** Heating energy does two jobs. Sensible heat raises the temperature:

$$Q = m c_p \Delta T = 110 \times 800 \times 40 = 3.52\ \text{MJ}$$

This takes the batch from −60 °C to −20 °C, which needs about 122 minutes at 500 W with heat loss, so no water is produced before then. Latent heat ($Q = mL$) turns ice into vapour. Sublimating all 5.5 kg of ice would need about 15.6 MJ (4.3 kWh).

**Heat loss.** $\dot Q_{loss} = UA(T - T_{env})$ grows as the batch gets hotter, so long runs lose more energy.

**Why there is an optimum power.** Vapour production reaches the capture limit when the available power is

$$P_{available} = \frac{5\times10^{-5} \times 2.83\times10^{6}}{0.30} \approx 472\ \text{W}$$

After adding heat loss, heater power above roughly 500–550 W produces vapour that cannot be captured. Too little power spends a long time warming and losing heat. The balance gives an optimum near 500 W in this model.

**Numerical methods.** The Euler method holds the power constant over each small time step and updates the temperature step by step. Simpson's rule fits curves through neighbouring points to integrate power and vapour rate. Close agreement shows numerical consistency, not physical accuracy.

**Main weaknesses.**

- Real sublimation increases gradually with temperature and vapour pressure instead of starting suddenly at −20 °C.
- The 30 % sublimation fraction and the capture limit are assumptions that strongly affect the result.
- The model ignores melting and boiling, so results for temperatures above 0 °C (including the default 20 °C target) are less reliable.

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
├── main.py
├── README.md
├── images/             (graphs shown in this README)
├── app.py              (interactive page)
├── mars.jpg            (optional banner picture)
├── models/
│   ├── simulator.py
│   ├── validation.py
│   ├── optimiser.py
│   └── visualisation.py
└── outputs/            (created automatically)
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

![Temperature, ice and water over time](images/simulation_graphs.png)

![Water contour map and energy-water trade-off](images/optimisation_graphs.png)

![Extraction efficiency surface](images/surface_plot.png)

### Correctness

The Simpson and time-step results agree closely. The small water difference comes mainly from the sudden start of vapour production at −20 °C. These checks show the calculations are consistent with each other. They do not prove that the model matches real Martian conditions.

## (5) 程式架構說明 (Program Structure)

**Flow:** `main.py` → simulate → print results → validate → optimise → plot

`app.py` follows the same model steps and shows the results on a web page.

| Module | Function | What it does | Theory used |
|---|---|---|---|
| `main.py` | `get_float` | Reads one input, or uses the default | – |
| `main.py` | `main` | Runs all steps and saves CSV files | – |
| `simulator.py` | `simulate_extraction` | Checks inputs, then steps through time | Heat loss, sublimation, Euler energy balance, capture limit |
| `validation.py` | `validate_simulation` | Prints the comparison and PASS/FAIL checks | Simpson's rule, mass and energy conservation |
| `optimiser.py` | `optimise_extraction` | Simulates every power and duration pair | Grid search (`meshgrid`) |
| `optimiser.py` | `minimise_energy` | Picks the lowest-energy case that meets the water target | Constrained minimisation |
| `app.py` | `html`, `style`, `panel` | Page layout and charts for the interactive page | Visual comparison of model results |
| `visualisation.py` | `plot_simulation` | Temperature, ice and water graphs | Time histories |
| `visualisation.py` | `plot_optimisation` | Contour, trade-off and 3D graphs | Energy-water trade-off |

## (6) 參考資料來源 (References)

1. Murphy, D. M., & Koop, T. (2005). Review of the vapour pressures of ice and supercooled water for atmospheric applications. *Quarterly Journal of the Royal Meteorological Society*, 131, 1539–1565. https://doi.org/10.1256/qj.04.94 (latent heat of sublimation)
2. SciPy documentation, `scipy.integrate.cumulative_simpson`. https://docs.scipy.org/doc/scipy/reference/generated/scipy.integrate.cumulative_simpson.html
3. Harris, C. R., et al. (2020). Array programming with NumPy. *Nature*, 585, 357–362.
4. Virtanen, P., et al. (2020). SciPy 1.0: Fundamental algorithms for scientific computing in Python. *Nature Methods*, 17, 261–272.
5. McKinney, W. (2010). Data structures for statistical computing in Python. *Proceedings of the 9th Python in Science Conference*.
6. Hunter, J. D. (2007). Matplotlib: A 2D graphics environment. *Computing in Science & Engineering*, 9(3), 90–95.
7. Streamlit documentation. https://docs.streamlit.io
8. Claude (Anthropic), AI assistant used for code debugging, clean-up, the interactive page and drafting this README.

**Model assumptions without a literature source:** $c_p$ = 800 J/(kg·K), the −20 °C threshold, the 0.30 sublimation power fraction, the 5×10⁻⁵ kg/s capture limit, $UA$ = 1 W/K and 80 % collection efficiency.
