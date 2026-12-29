# Development Record 開發歷程紀錄

## (1) 專案構想與規劃 (Concept and Planning)

**Goal.** Simulate water extraction from ice-bearing Martian regolith by heating, and investigate how heating power, operating duration and initial water content affect water recovery and energy consumption.

**Processes to represent**

- Thermal energy supplied by the heater to raise the regolith temperature
- Heat transfer and energy consumption during heating
- Water release through ice sublimation
- Vapour collection and water recovery efficiency
- Energy and water mass balance throughout the simulation
- Optimisation of operating conditions to maximise water recovery while minimising energy consumption

**Structure.** I planned separate Python modules for the scientific simulation, optimisation, validation, visualisation and main execution. This allowed individual components to be modified and tested without unnecessarily changing the entire programme.

## (2) 開發時程 (Development Timeline)

| Day | Date | Development process |
|---|---|---|
| 1 | 12/26 | Researched the principles of thermal water extraction (heat transfer, mass balance, numerical integration). Established the programme structure and initial simulation functions. |
| 2 | 12/27 | Refined the scientific model and parameters. Improved the visualisation, examined the relationship between calculated data and graphs, and investigated problems with the optimisation results. |
| 3 | 12/28 | Developed a separate validation module using Simpson's rule. Tested physical constraints and improved the optimisation and validation functions. Designed and integrated an interactive Streamlit interface. |
| 4 | 12/29 | Conducted final debugging and testing, refined the dashboard layout and visuals, checked the consistency of outputs and prepared the demonstration video. |

## (3) 問題與解決方法 (Problems and Solutions)

### Problem 1: Unrealistic initial parameters (12/27)

**Issue.** The initial parameters needed refinement to better represent a Martian water extraction scenario.

**Solution.** I reviewed NASA-related reference materials, reconsidered the operating conditions and adjusted the default parameters. I then examined how changes in heating power, target temperature, operating duration and water content affected the results.

**Result.** A more meaningful baseline for testing and optimisation.

### Problem 2: Optimisation kept selecting boundary conditions (12/27)

**Issue.** The optimum repeatedly appeared at the edge of the search range, particularly at the longest duration and relatively high heating power.

**Cause.** The model did not sufficiently account for limits in water collection. More heating power produced more vapour, but the collection system could not capture all of it.

**Solution.** I introduced a maximum condensation rate (`max_condense_rate = 5e-5`). Vapour produced above this capacity does not add to the recovered water.

**Result.** An interior optimum emerged. The capture rate is still a model assumption and needs experimental or literature-based justification.

### Problem 3: Verifying numerical accuracy and consistency (12/28)

**Issue.** I wanted the results to be mathematically consistent, not only visually reasonable.

**Solution.** I developed a separate validation module that uses Simpson's rule to independently calculate cumulative energy consumption and water production. I also added physical constraint checks, such as negative quantities or recovered water exceeding the vapour available.

**Result.** Comparing the time-step and Simpson's rule totals gives an estimate of numerical consistency. It does not prove that the scientific assumptions represent real Martian conditions.

### Problem 4: Validation failed after introducing Simpson's rule

**Issue.** The validation function required heater power and vapour production data that the simulator did not store.

**Solution.** I investigated the relationship between the modules and modified the simulation output to keep these variables.

**Result.** The validation module can access the data without duplicating the simulation calculations.

### Problem 5: Physical validation failed at 800 W

**Issue.** The original validation condition did not properly account for the maximum collection rate.

**Solution.** I modified the condition to consider collection efficiency and the available vapour quantity.

**Result.** The validation criteria now reflect the limits implemented in the model.

### Problem 6: Graph readability

**Issue.** Some graphs contained overlapping information or hid important features. For example, the target temperature line was hard to see near the top of the graph.

**Solution.** I refined the axis limits, adjusted the presentation and removed unnecessary repetition between graphs.

**Result.** Clearer graphs, which I also checked against the underlying simulation data.

### Problem 7: Streamlit integration

**Issue.** I encountered incorrect module paths, installation problems and HTML displayed as plain text.

**Solution.** I reorganised the programme structure so the interface could access the existing modules, and set up a separate virtual environment to resolve the installation issue.

**Result.** The interactive interface works alongside the original simulation.

## (4) 原創貢獻 (Original Contributions)

AI tools assisted with parts of the implementation. I was responsible for the overall project direction, scientific modelling decisions and iterative development.

| Area | My contributions |
|---|---|
| Planning and modelling | Selected the topic, identified the physical processes, determined the inputs and outputs, set the objective of balancing water recovery and energy, and identified model limitations. |
| Structure and integration | Planned the module separation and data transfer, modified outputs for validation, and integrated the model with the Streamlit interface. |
| Problem analysis | Investigated the boundary optimum, introduced the maximum condensation rate, identified missing validation data, corrected validation conditions and tested different operating conditions. |
| Numerical validation | Decided to use Simpson's rule, designed a separate validation process, compared cumulative energy and water, and checked that validation conditions matched the model assumptions. |
| Visualisation and interface | Chose what to present, improved graph readability, and directed the Mars-themed design, layout and interactive elements through several revisions. |
| Testing and refinement | Ran different inputs, checked outputs against plots, investigated module errors, reviewed AI-generated changes and conducted final debugging. |

## (5) 功能改進 (Functional Enhancements)

| Enhancement | Purpose |
|---|---|
| Modular programme structure | Separates simulation, optimisation, validation and visualisation. |
| Maximum condensation rate | Represents limited collection capacity and improves the physical meaning of the optimisation results. |
| Simpson's rule validation | Checks cumulative results with an independent integration method. |
| Physical validation checks | Tests whether results satisfy the model's physical constraints. |
| Improved graphs | Shows the links between operating conditions, temperature, water recovery and energy more clearly. |
| Interactive Streamlit dashboard | Lets users change parameters without editing Python code. |
| Mission replay and gauges | Shows simulation progress and key operating quantities interactively. |
| Optimisation visualisation | Makes the optimal conditions and parameter effects easier to interpret. |
| Mars-themed interface | Improves presentation and coherence. |

## (6) AI 協助 (AI Assistance)

| AI tool | Assistance provided |
|---|---|
| Claude (Anthropic) | Initial code generation, debugging, restructuring the validation module, Simpson's rule implementation, code refinement, Streamlit development and documentation. |
| ChatGPT (OpenAI) | Initial programme development, explaining numerical methods, discussing modelling decisions, troubleshooting calculations, and visualisation and interface ideas. |

AI was used mainly to speed up implementation and provide technical explanations. Choosing the project direction, evaluating model behaviour, deciding on additional features and final testing were part of my development process. See `ai_usage.md` for details.

## (7) 學習心得 (What I Learned)

Developing a scientific simulation involves more than implementing equations and obtaining numbers. It requires understanding the physical meaning of each parameter, identifying model limitations and checking that results are consistent with the assumptions.

I also learned the importance of modular programming, numerical integration and independent validation. A programme can produce visually reasonable results while still containing errors in its calculations or physical constraints.

The process strengthened my ability to debug, interpret unexpected outputs and improve the model instead of simply accepting the first implementation.

## (8) 未來改進方向 (Future Improvements)

- Add a more detailed sublimation model that depends on temperature and pressure.
- Find reliable references for the assumed sublimation fraction and maximum condensation rate.
- Compare results with experimental data or published research.
- Improve the representation of heat losses and other environmental effects.
- Study how sensitive the optimum is to different model assumptions.

## (9) 參考資料 (References)

The equations are based on course knowledge and reference materials, including NASA-related materials and Python library documentation. Sources are listed in `README.md`.

AI-generated code was not treated as an established scientific reference. Model assumptions and calculations were reviewed against their intended physical meaning and tested through the simulation.
