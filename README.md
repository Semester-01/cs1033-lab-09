# Lab 09 - Voltages and Chemicals

CS1033 Programming Fundamentals  
Department of Computer Science and Engineering, University of Moratuwa

## Overview

Two evaluated exercises combining optimization, plotting, regex parsing, and multi-file output:

1. **L9.E1** - Optimal voltage-divider resistor selection and loaded-output curve (`src/voltage_divider.py`)
2. **L9.E2** - Chemical contamination classifier using regex (`src/contamination_analysis.py`)

## Repository Layout

```text
.
├── data/
│   ├── input.txt                   # L9.E1 voltage divider parameters & resistors
│   ├── output.txt                  # L9.E1 selected R1, R2 pair
│   ├── contamination_analysis.txt  # L9.E2 input chemicals
│   └── levels/                     # L9.E2 Level_0.txt .. Level_4.txt outputs
├── plots/
│   └── voltage_vs_resistance.svg
├── src/
│   ├── voltage_divider.py
│   └── contamination_analysis.py
├── requirements.txt
└── README.md
```

---

## Exercise L9.E1 - Voltage Divider Selection & Load Curve

Part 1 searches all ordered pairs $(R_1, R_2)$ from `input.txt` satisfying $|V_{\text{out}} - V_{\text{target}}| \le t$, picks the pair with minimal power dissipation $P = V_{\text{in}}^2 / (R_1 + R_2)$, and writes `R1, R2` to `output.txt`.  
Part 2 sweeps load resistance $R_L$ from `10` to `1000` ohms (step `10`) and plots $V_{\text{new}}$ against $R_L$.

```mermaid
flowchart TD
    A([Start]) --> B[/Read Vin, Vtarget, tolerance, resistors from input.txt/]
    B --> C["min_power = None, best_pair = None"]
    C --> D{"For each ordered pair (R1, R2) with i != j"}
    D -- Done --> H[/Write best R1, R2 to output.txt/]
    D -- Next pair --> E["Vout = Vin * R2 / (R1 + R2)"]
    E --> F{"|Vout - Vtarget| <= tolerance?"}
    F -- No --> D
    F -- Yes --> G["P = Vin^2 / (R1 + R2)<br/>Update best_pair if P < min_power"]
    G --> D
    H --> I["For RL = 10 to 1000 step 10:<br/>Rpar = (R2*RL)/(R2+RL)<br/>Vnew = Vin * Rpar / (R1 + Rpar)"]
    I --> J[/Plot Vnew vs RL/]
    J --> Z([Stop])
```

### Voltage vs. Load Resistance Plot (`R1 = 204`, `R2 = 150`)

![Voltage vs Resistance](plots/voltage_vs_resistance.svg)

---

## Exercise L9.E2 - Contamination Analysis

Parses each molecular formula with a regex (`([A-Z][a-z]*)(\d*)`) summing repeated element symbols, then checks criteria in strict priority order (`Level_1` -> `Level_2` -> `Level_3`), subtracting matched atoms before testing subsequent levels. Chemicals matching zero levels go to `Level_0.txt`; more than one level go to `Level_4.txt`.

```mermaid
flowchart TD
    A([Start]) --> B[/Read contamination_analysis.txt/]
    B --> C{More chemical lines?}
    C -- No --> K[/Write Level_0.txt .. Level_4.txt/]
    K --> Z([Stop])
    C -- Yes --> D["Parse element counts via regex"]
    D --> E["matched = []"]
    E --> F{"Has S>=1, O>=4, Na>=1?"}
    F -- Yes --> F1["Consume S:1, O:4, Na:1<br/>Add Level_1 to matched"]
    F -- No --> G
    F1 --> G{"Remaining has S>=1, O>=3, Mg>=1?"}
    G -- Yes --> G1["Consume S:1, O:3, Mg:1<br/>Add Level_2 to matched"]
    G -- No --> H
    G1 --> H{"Remaining has O>=2, Cl>=3?"}
    H -- Yes --> H1["Consume O:2, Cl:3<br/>Add Level_3 to matched"]
    H -- No --> I
    H1 --> I{"len(matched)"}
    I -- "0" --> J0["Assign Level_0"]
    I -- "1" --> J1["Assign matched[0]"]
    I -- ">= 2" --> J4["Assign Level_4"]
    J0 --> C
    J1 --> C
    J4 --> C
```

### Sample Categorization (`data/contamination_analysis.txt`)

| Output File | Chemicals |
| --- | --- |
| `Level_0.txt` | `ABC/D/12`, `AL/2T/B` |
| `Level_1.txt` | `DE/W/45` |
| `Level_2.txt` | `MLI/85/9` |
| `Level_3.txt` | `QT/36/X` |
| `Level_4.txt` | `PP/L2/28` |
