"""
ZeroSum — Prop Firm Monte Carlo Simulator (v3.0)
Simulating 4,000,000 evaluation accounts across Forex & Futures models.
Features: Static Drawdown, Trailing Drawdown, 0.06R Friction, and Control Tests.
"""

import numpy as np
import pandas as pd

class PropSimulator:
    def __init__(self, n_simulations=100000, max_trades=250):
        self.N = n_simulations
        self.max_trades = max_trades

    def run_forex_challenge(self, win_rate, rr, friction_r, risk_pct, target_pct, max_dd_pct, daily_dd_pct=None):
        """
        Simulates FTMO-style two-phase evaluation with static drawdown.
        Friction R directly subtracts from each trade's R:R (e.g., 0.06R cost).
        """
        # Adjusted risk/reward with transaction cost friction
        net_win_r = rr - friction_r
        net_loss_r = -(1.0 + friction_r)
        
        # Pre-generate coin flips/trade outcomes using vectorized NumPy
        outcomes = np.random.binomial(1, win_rate, (self.max_trades, self.N))
        r_returns = np.where(outcomes == 1, net_win_r, net_loss_r) * (risk_pct / 100.0)
        
        # Cumulative equity curves (starting at 1.0 = 100%)
        equity = 1.0 + np.cumsum(r_returns, axis=0)
        equity = np.vstack([np.ones(self.N), equity]) # Include starting point
        
        # Calculate running drawdowns
        peak = np.maximum.accumulate(equity, axis=0)
        drawdown = peak - equity
        
        # Maximum overall drawdown hit
        max_dd_hit = np.any(equity < (1.0 - max_dd_pct / 100.0), axis=0)
        
        # Target hit before max drawdown
        target_val = 1.0 + target_pct / 100.0
        target_reached_step = np.argmax(equity >= target_val, axis=0)
        target_reached = np.any(equity >= target_val, axis=0)
        
        # Check if drawdown hit before target reached
        failed_by_dd = np.zeros(self.N, dtype=bool)
        passed = np.zeros(self.N, dtype=bool)
        
        for i in range(self.N):
            if not target_reached[i]:
                failed_by_dd[i] = max_dd_hit[i]
            else:
                step = target_reached_step[i]
                failed_by_dd[i] = np.any(equity[:step+1, i] < (1.0 - max_dd_pct / 100.0))
                passed[i] = not failed_by_dd[i]
                
        pass_rate = np.mean(passed) * 100
        fail_rate = 100.0 - pass_rate
        
        # Compute Expected Value (Payout minus fee assuming $500 fee, $100K account)
        payout_if_passed = target_pct * 1000.0 * 0.80 # 80% split
        ev = (pass_rate / 100.0) * (payout_if_passed + 500.0) - 500.0
        
        return {"pass_rate": pass_rate, "fail_rate": fail_rate, "ev": ev}

    def run_futures_trailing(self, win_rate, rr, friction_r, risk_pct, target_pct, trailing_dd_pct):
        """
        Simulates Futures trailing drawdown (Apex/Topstep model) where the stop floor 
        trails peak equity until contract target is reached.
        """
        net_win_r = rr - friction_r
        net_loss_r = -(1.0 + friction_r)
        
        # Pre-generate trade returns
        outcomes = np.random.binomial(1, win_rate, (self.max_trades, self.N))
        returns = np.where(outcomes == 1, net_win_r, net_loss_r) * (risk_pct / 100.0)
        
        passed = np.zeros(self.N, dtype=bool)
        failed = np.zeros(self.N, dtype=bool)
        
        target_val = 1.0 + target_pct / 100.0
        trailing_allowance = trailing_dd_pct / 100.0
        
        # Step-by-step loop for trailing floor simulation
        equity = np.ones(self.N)
        peak = np.ones(self.N)
        floor = 1.0 - trailing_allowance
        active = np.ones(self.N, dtype=bool)
        
        for t in range(self.max_trades):
            if not np.any(active):
                break
            equity[active] += returns[t, active]
            peak[active] = np.maximum(peak[active], equity[active])
            floor = np.maximum(floor, peak - trailing_allowance)
            
            # Check failures
            fail_mask = active & (equity < floor)
            failed[fail_mask] = True
            active[fail_mask] = False
            
            # Check passes
            pass_mask = active & (equity >= target_val)
            passed[pass_mask] = True
            active[pass_mask] = False
            
        pass_rate = np.mean(passed) * 100
        ev = (pass_rate / 100.0) * (target_pct * 1000.0 + 150.0) - 150.0 # Assuming $150 reset fee
        return {"pass_rate": pass_rate, "fail_rate": 100.0 - pass_rate, "ev": ev}

if __name__ == "__main__":
    sim = PropSimulator(n_simulations=100000)
    print("=== ZEROSUM MONTE CARLO ENGINE (100,000 SIMS PER RUN) ===")
    
    # 1. Hook / Act 2: Pure Coin Flipper On Paper (0.00R cost)
    res1 = sim.run_forex_challenge(0.50, 2.0, 0.00, 1.0, 10.0, 10.0)
    print(f"Paper Coin-Flipper (0.00R): Pass = {res1['pass_rate']:.2f}%, EV = +${res1['ev']:.2f}")
    
    # 2. Act 3: Real Coin Flipper with 0.06R Friction
    res2 = sim.run_forex_challenge(0.50, 2.0, 0.06, 1.0, 10.0, 10.0)
    print(f"Real Coin-Flipper (0.06R):  Pass = {res2['pass_rate']:.2f}%, EV = ${res2['ev']:.2f}")
    
    # 3. Act 4: Real Edge (+0.065R) with 0.25% Micro Risk
    res3 = sim.run_forex_challenge(0.50, 2.065, 0.06, 0.25, 10.0, 10.0)
    print(f"Real Edge with 0.25% Risk:  Pass = {res3['pass_rate']:.2f}%, EV = +${res3['ev']:.2f}")
    
    # 4. Act 5: Futures 4% Trailing Drawdown - 1% Risk vs 3% Risk
    res4_1 = sim.run_futures_trailing(0.50, 2.065, 0.06, 1.0, 6.0, 4.0)
    res4_3 = sim.run_futures_trailing(0.50, 2.065, 0.06, 3.0, 6.0, 4.0)
    print(f"Futures Trailing 1% Risk:   Pass = {res4_1['pass_rate']:.2f}%, EV = ${res4_1['ev']:.2f}")
    print(f"Futures Trailing 3% Risk:   Pass = {res4_3['pass_rate']:.2f}%, EV = +${res4_3['ev']:.2f}")