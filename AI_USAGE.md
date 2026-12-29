# AI Tool Usage Record AI 工具使用紀錄

## (1) 使用工具與用途 (Tools and Purposes)

| AI tool | Purpose |
|---|---|
| ChatGPT (OpenAI) | Project planning, scientific concepts, numerical methods, optimisation, troubleshooting and visualisation ideas. |
| Claude (Anthropic) | Initial code generation, debugging, validation module development, code refinement, Streamlit interface and documentation. |

## (2) 重要互動紀錄 (Important Interactions)

These are summaries of important interactions during development.

### ChatGPT (OpenAI)

#### 1. Scientific model and project planning

> How should I develop my Martian water extraction simulation? What processes and equations should I include?

- **AI assistance:** Suggested the main processes (heating, sublimation, vapour collection and water recovery) and explained the relationship between energy consumption and recovered water.
- **My contribution:** I selected the processes to include and built the project structure around water recovery and energy efficiency.

#### 2. Numerical methods

> How can I use Simpson's rule to calculate cumulative energy and water in my programme?

- **AI assistance:** Explained how numerical integration calculates cumulative quantities from simulation data and how it differs from time-step calculations.
- **My contribution:** I used this to understand the reasoning behind numerical validation and put Simpson's rule in a separate validation module.

#### 3. Optimisation

> How does grid search work, and how can I use it to find the optimal operating conditions?

- **AI assistance:** Explained how grid search evaluates combinations of operating parameters.
- **My contribution:** I used it in my optimiser to investigate heating conditions and balance water recovery with energy consumption.

#### 4. Simulation calculations

> How should I calculate the heating process and water recovery in my simulation? What does collection efficiency actually represent?

- **AI assistance:** Explained the relationship between heating energy, sublimation and collection efficiency.
- **My contribution:** I used this to better understand the model parameters and their effects on water recovery.

#### 5. Simulation time steps

> Why is my simulation time not reaching the exact duration I set? How should I fix the time steps?

- **AI assistance:** Explained how the arrangement of time steps affects the endpoint and cumulative calculations.
- **My contribution:** I used this to understand how the time steps affected my results.

### Claude (Anthropic)

#### 6. Simpson's rule validation

> How can I move my Simpson's rule calculation into the separate validation module? It keeps giving me errors. Can you check what is wrong?

- **AI assistance:** Found that the validation module was accessing data columns the simulator did not save, and suggested saving the heater power and vapour production data.
- **My contribution:** I decided to keep Simpson's rule in a separate module and modified the data exchange between modules.

#### 7. Optimisation results

> Why does my optimiser keep choosing the longest duration and high heating power? How can I make the optimal point appear inside the search range instead of at the edge?

- **AI assistance:** Explained how the maximum condensation rate affected the results and compared them with and without this limit.
- **My contribution:** I introduced a maximum condensation rate to represent limited collection capacity, so extra vapour does not automatically increase recovered water.

#### 8. Graph improvements

> Why is my target temperature line not showing clearly on the graph? Can you help me make my graphs easier to read?

- **AI assistance:** Identified the scaling issue and suggested new plotting limits.
- **My contribution:** I improved the visibility of reference lines and checked that the graphs still matched the data.

#### 9. Code refinement

> Can you check my whole programme for repeated or unnecessary code? I want to simplify it while keeping all my existing functions and graphs the same.

- **AI assistance:** Identified unnecessary code and helped correct a validation condition that failed at certain heating powers.
- **My contribution:** I reviewed the changes, preserved the original functions and graphs, and investigated the validation failure at 800 W.

#### 10. Developing a GUI

> I'm thinking of adding an interactive page to my programme. What can I use to make a GUI, and how can I connect it to my existing simulation?

- **AI assistance:** Recommended Streamlit and helped create the initial `app.py` using the existing modules.
- **My contribution:** I decided to add the interface and determined its main functions and information.

#### 11. Dashboard design

> I want the dashboard to look more like a Mars mission control system. Can you improve the design and include more interesting graphs, gauges and interactive features?

- **AI assistance:** Redesigned the interface and helped implement the requested visual elements.
- **My contribution:** I provided design references, requested several changes and directed the layout, Mars theme and interactive features.

Links to conversation:
ChatGPT: https://chatgpt.com/share/6b336fb4-c0cc-83ec-b91c-a17c787ecd45
Claude: https://claude.ai/share/f8e0ed7b-8f9e-42e3-b46f-be51702072fc

## (3) 採用與驗證 (Adoption and Verification)

| Item | AI assistance | My decisions | Verification |
|---|---|---|---|
| Initial programme | Generated initial files and functions | Reviewed and modified to fit project requirements | Ran the programme and examined outputs |
| Scientific model | Explained equations and concepts | Reviewed parameters and their physical meaning | Tested different operating conditions |
| Optimisation | Investigated the edge-of-range optimum | Introduced a maximum condensation rate | Compared results with and without the limit |
| Simpson's rule | Explained and restructured validation | Kept it in a separate module | Compared energy and water from both methods |
| Physical validation | Identified problems with conditions | Accounted for the condensation limit in the efficiency check | Tested different powers, including 800 W |
| Code refinement | Identified repeated code | Reviewed changes, preserving functions and graphs | Ran the programme and checked outputs |
| GUI development | Generated the initial interface | Directed layout and visual design | Tested the interface and its features |
| Documentation | Drafted the README and records | Reviewed and modified descriptions | Checked against the final programme |

## (4) 修改或拒絕的建議 (Suggestions Modified or Rejected)

- **Simpson's rule:** I requested a separate validation module instead of mixing it into the simulation.
- **Optimisation:** I investigated the boundary results and introduced a maximum condensation rate.
- **Dashboard design:** The first interface was too plain, so I provided references and requested several changes.
- **Programme integration:** Some generated code did not fit my structure, so I investigated the errors and modified the data exchange.

## (5) AI 內容的限制 (Limitations of AI-Generated Content)

- Some code did not match my existing structure and needed changes.
- Certain suggestions caused errors when integrated with other modules.
- The initial dashboard design did not meet my expectations.
- Some installation instructions did not work on my computer.
- Some scientific parameters were assumptions that still need references or experimental evidence.

AI-generated code and explanations cannot always be applied directly. I needed to understand the programme, examine suggestions and test results before using them.

## (6) 結論 (Conclusion)

AI tools were useful for understanding scientific concepts, programming, debugging and building the interactive interface.

I was responsible for deciding which improvements were necessary, investigating unexpected results and checking whether suggestions suited my simulation. Through this, I learned to use AI as a programming assistant while better understanding my own code and the science behind it.
