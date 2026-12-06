# CIV-GOATS-Bridge-Sim
The winning team for the UofT first-year engineering science Bridge Design contest.

CIV102 (University of Toronto) bridge project, **Team 809**. This repository contains:
1. A Python bridge simulator (`algorithm.py`) that predicts the failure load and failure mode of a matboard box-girder bridge under the CIV102 train loading.
2. Two driver scripts that use it: `calc.py` (Design 0 under LC1) and `calcsfinal.py` (Our final design under base LC2).
3. The LaTeX source of all four project documents: Deliverable 1, Design Report, Engineering Assembly and Design Calculations.

## Table of Contents
- [Repository Structure](#repository-structure)
- [Running the Simulator](#running-the-simulator)
- [How the Simulator Works](#how-the-simulator-works)
- [Describing a Bridge (Input Format)](#describing-a-bridge-input-format)
- [Results](#results)
- [Documents](#documents)
- [Necessary information for building the sim](#necessary-information-for-building-the-sim)
- [Project Constraints and Inputs](#project-constraints-and-inputs)

## Repository Structure
```mermaid
flowchart LR
    repo["CIV-GOATS-Bridge-Sim"]

    repo --> alg["algorithm.py<br/><i>the simulator</i>"]
    repo --> calc["calc.py<br/><i>Design 0, Load Case 1</i>"]
    repo --> final["calcsfinal.py<br/><i>Final design, Load Case 2</i>"]
    repo --> report["DESIGN-REPORT.pdf<br/><i>Design Report</i>"]
    repo --> docs["documents/"]

    calc -. uses .-> alg
    final -. uses .-> alg

    docs --> d1["1-deliverable-one/"]
    docs --> d2["2-design-report/"]
    docs --> d3["3-engineering-assembly/"]
    docs --> d4["4-design-calculations/"]

    d1 --> t1["CIV102 Project Team 809 Deliverable 1.tex"]
    d2 --> t2["CIV102 Project Team 809 Design Report.tex"]
    d3 --> t3["CIV102 Project Team 809 Engineering Assembly.tex"]
    d4 --> t4["CIV102 Project Team 809 Design Calculations.tex"]
```
> Remark: this is so much nicer to use than tikz

## Running the Simulator
**Requirements:** Python 3 with `numpy` and `matplotlib`.
```bash
pip install numpy matplotlib
```

**Run from the repository root** (both scripts import `algorithm.py` from the same folder):
```bash
python calc.py         # Design 0, Load Case 1
python calcsfinal.py   # Our final design, Load Case 2 base case
```

Each script prints:
1. The governing shear force $`V`$ and bending moment $`M`$, and where they occur
2. A table of every failure mode, its factor of safety, and more
3. The minimum factor of safety, the failure mode that controls it, and the predicted failure load

Each script also saves a figure in the current folder (`design0_LC1.png` or `v1s_LC2.png`). The figure shows the **shear force** and **bending moment envelopes**.

> The plot panel titles say "Diagram" because they are hard-coded in `algorithm.py` to match the ones shown in the example output. The curves plotted are the envelopes.

## How the Simulator Works
`algorithm.py` follows the course's MATLAB skeleton, section by section.

| Sec. | Function(s) | What it does |
|---|---|---|
| 0 | constants | Declare constants such as the span $`L = 1200\,\text{mm}`$. |
| 1 | `train_loads`, `wheel_positions`, `reactions`, `sfd`, `bmd`, `envelopes` | Moves the train across the bridge in $`1\,\text{mm}`$ steps, and creates an SFD and BMD for every position. The **SFE** and **BME** are then created from those. |
| 2 | `bridge_parameters` | Sample cross-section parameters at various locations $x$ along the bridge. |
| 3 | `sectional_properties` | Compute $`\bar y`$, $`y_\text{top}`$, $`y_\text{bot}`$, $`I`$, $`Q_\text{cent}`$, $`Q_\text{glue}`$.|
| 4 | `applied_stress` | Compute flexural stresses, shear stress, and glue shear stress. |
| 5 | `capacities` | Compute plate buckling capacities and declare material limits. |
| 6 | `factors_of_safety` | Compute factors of safety for every failure mode. |
| 7 | `failure_load` | Find the minimum factor of safety across all failure modes. |
| 8 | `failure_envelopes` | Convert stress capacities into failure shear forces and moments. |
| 9 | `shear_subplot`, `moment_subplot`, `output_plots` | Plots all required plots. |

**Failure modes checked:**
1. Matboard tension ($`\sigma_t = 30\,\text{MPa}`$)
2. Matboard compression ($`\sigma_c = 6\,\text{MPa}`$)
3. Matboard shear ($`\tau = 4\,\text{MPa}`$)
4. Glue shear ($`\tau_g = 2\,\text{MPa}`$)
5. Top flange buckling between the webs: $`\sigma_\text{crit} = \dfrac{4\pi^2 E}{12(1-\nu^2)} = 3426.946\,\text{MPa}\left(\tfrac{t}{b}\right)^2`$
6. Top flange tip buckling (overhangs): $`\sigma_\text{crit} = \dfrac{0.425\pi^2 E}{12(1-\nu^2)} = 3426.946\,\text{MPa}\left(\tfrac{t}{b}\right)^2`$
7. Web flexural buckling: $`\sigma_\text{crit} = \dfrac{6\pi^2 E}{12(1-\nu^2)} = 3426.946\,\text{MPa}\left(\tfrac{t}{h}\right)^2`$
8. Web shear buckling: $`\tau_\text{crit} = \dfrac{5\pi^2 E}{12(1-\nu^2)} = 3426.946\,\text{MPa}\left[\left(\tfrac{t}{h}\right)^2 + \left(\tfrac{t}{a}\right)^2\right]`$

**Load cases** (`train_loads`):
- `"LC1"`: 400 N split evenly over 6 axles.
- `"LC2_base"`: locomotive 182 N, freight cars 135 N each (452 N total).
- `"LC2_pass"`: a later Load Case 2 pass, built from the freight-car weight using the ratios below.

Use `loco_leading=False` to put the locomotive at the back. `calcsfinal.py` runs both directions, as required. 

## Describing a Bridge (Input Format)
A bridge is described by the `param` table in `bridge_parameters`. Each row is a breakpoint along the bridge. Between rows, every column is **linearly interpolated**. Hence, if you wanted a sudden change, it would be written as two rows $`1\,\text{mm}`$ apart.

| Column | Meaning |
|---|---|
| `xc` | Location $`x`$ of the breakpoint (mm from the left support) |
| `bft`, `tft` | Top flange (deck) width and thickness |
| `bfb`, `tfb` | Bottom flange width and thickness |
| `hw`, `tw` | Web height (between the flanges) and web thickness |
| `bg`, `tg` | Glue tab width and thickness |
| `sw` | Spacing between the webs (centre to centre) |
| `a` | Diaphragm spacing |

`algorithm.py` holds **Design 0**, the baseline bridge. `calcsfinal.py` replaces `bridge_parameters` with our **final design's** table (14 breakpoints). Our final design has:
- a $`104\,\text{mm}`$ deck and a $`64\,\text{mm}`$ bottom flange
- a web height that tapers from about $`97\,\text{mm}`$ at the supports to about $`131\,\text{mm}`$ through the middle
- a double-thickness deck from $`x = 80`$ to $`1120\,\text{mm}`$
- diaphragms at $`100`$ to $`150\,\text{mm}`$ spacing

To test a different bridge, copy `calcsfinal.py` and edit only its `param` table.

## Results
| Design | Load case | Min. FoS | Governing mode | Predicted failure load |
|---|---|---|---|---|
| Design 0 (baseline) | LC1 | $`0.617`$ | Top flange buckling | $`246.7\,\text{N}`$ |
| **Our final design** | LC2 base | $`2.864`$ | Compression (top flange, $`x \approx 871\,\text{mm}`$) | $`\mathbf{1294.6\,N}`$ |

Both numbers were checked through hand calculations at $`V_\text{max}`$ and $`M_\text{max}`$ (in the Design Calculations document) and match the code output.

## Documents
All documents are written in LaTeX. Figures come from `documents/images/`.

>Note: compiled PDFs are not committed (see `.gitignore`).

| Folder | Document | Contents |
|---|---|---|
| `1-deliverable-one/` | Deliverable 1 | Basic calculations for design 0 |
| `2-design-report/` | Design Report | Our design process |
| `3-engineering-assembly/` | Engineering Assembly | Engineering drawings, construction process, time log |
| `4-design-calculations/` | Design Calculations | Hand calculations and code output for design 0 and our final design |

## Project Constraints and Inputs
These are the values from the project handout that the simulator is built on. The matching constants are in section 0 of `algorithm.py`.

### Bridge
These constrain the design. The simulator doesn't check them; we checked them by hand for every design.
1. **Bridge length:** $`1250\text{–}1270\,\text{mm}`$
2. **Distance between supports:** $`1200\,\text{mm}`$ (`L`)
3. **Height of deck above supports:** $`<200\,\text{mm}`$, and an integer multiple of $`20\,\text{mm}`$
4. **Bridge width (at any point):** $`>100\,\text{mm}`$
5. **Both ends:** a $`60\,\text{mm}`$ long flat portion under the bottom of each end

### Train
The train is 1 locomotive (at the front or back, never in the middle) and 2 freight cars. It can reverse at any time, so the simulator runs it in both directions.

**Dimensions**
1. Train height (bottom of wheels to top): $`85\,\text{mm}`$
2. Train width: $`75\,\text{mm}`$
3. Wheel thickness: $`10\,\text{mm}`$
4. Centre of front wheel to front of train: $`52\,\text{mm}`$
5. Between wheel centres on one car: $`176\,\text{mm}`$
6. Between wheel centres on connected cars: $`164\,\text{mm}`$

Together these give wheel positions of $`0, 176, 340, 516, 680, 856\,\text{mm}`$ from the leading wheel (`WHEEL_OFFSETS`).

### Load Cases
1. **Load Case 1** (`"LC1"`): the unloaded train, $`400\,\text{N}`$ in total, split evenly across the 6 axles.
2. **Load Case 2**
    - **Base case** (`"LC2_base"`): locomotive $`182\,\text{N}`$, freight cars $`135\,\text{N}`$ each, $`452\,\text{N}`$ in total.
    - **Later passes** (`"LC2_pass"`): weight is added between passes. The handout gives ratios rather than values:
        - The freight car furthest from the locomotive is the heavier one, at $`\sim 1.1\times`$ the lighter car.
        - The locomotive is $`\sim 1.39\times`$ the heavier freight car.

### Materials
- **Matboard**
    1. Sheet size: $`813\,\text{mm}\times 1016\,\text{mm}\times 1.27\,\text{mm}`$, mass $`750\,\text{g}`$
    2. Tensile strength: $`30\,\text{MPa}`$ (`SIGMA_T`)
    3. Compressive strength: $`6\,\text{MPa}`$ (`SIGMA_C`)
    4. Shear strength: $`4\,\text{MPa}`$ (`TAU_M`)
    5. Young's modulus: $`4000\,\text{MPa}`$ (`E_MAT`)
    6. Poisson's ratio: $`0.2`$ (`NU_MAT`)
- **Contact cement**
    1. Shear strength: up to $`2\,\text{MPa}`$ (`TAU_GLUE`), only if properly cured (more than 3 days)
