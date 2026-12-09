# Prop Firm Monte Carlo Simulator (4,000,000 Accounts)

Official Python simulation engine behind the **ZeroSum** documentary:  
📺 **Watch the full breakdown:** [I Simulated 4,000,000 Prop Accounts to Find the Hidden Edge](https://www.youtube.com/@ZeroSum-en)

## Overview
This repository contains the vectorized NumPy Monte Carlo engine (`prop_simulation_v3.py`) used to stress-test **4,000,000 simulated evaluation accounts** across:
- **Static-Drawdown Forex Challenges** (FTMO-style 10% target / 10% max drawdown / 5% daily limit)
- **4% Trailing-Drawdown Futures Evaluations** (Apex/Topstep-style intraday trailing floor)

## Key Empirical Findings
| Scenario | Risk / Trade | Post-Friction Edge | Pass Rate | Expected Value (EV) |
| :--- | :---: | :---: | :---: | :---: |
| **Paper Coin-Flipper (0.00R cost)** | 1.00% | `0.000R` | 20.64% | **+$449** |
| **Real Coin-Flipper (0.06R friction)** | 1.00% | `-0.060R` | 4.88% | **-$301** |
| **Coin-Flipper + Micro Sizing** | 0.25% | `-0.060R` | 0.01% | **-$499.62** |
| **Genuine Retail Edge + Micro Sizing** | 0.25% | `+0.065R` | 91.30% | **+$2,996** |
| **Futures 4% Trailing (Disciplined)** | 1.00% | `+0.065R` | ~18.4% | **Negative / Dead Zone** |
| **Futures 4% Trailing (High Variance)** | 3.00% | `+0.065R` | ~38.2% | **Positive (U-Curve Peak)** |

## How to Run
1. Install dependencies:
   ```bash
   pip install numpy pandas

2. Run the simulator:
   ```bash
   python prop_simulation_v3.py
Disclaimer
For educational and statistical research purposes only. Not financial advice.
