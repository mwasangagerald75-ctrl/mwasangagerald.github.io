import random
import time

def simulate_production_line(batches=10):
    print("Starting MiniSense-2 Production Line Simulation...")
    
    for batch in range(1, batches+1):
        # Simulate stages and metrics
        reflow_temp = random.uniform(230.0, 265.0)
        boards_processed = random.randint(45, 55)
        boards_failed = random.randint(0, 5)  # Anomaly injection
        
        boards_passed = boards_processed - boards_failed
        first_pass_yield_pct = (boards_passed / boards_processed) * 100
        
        status = "NOMINAL" if first_pass_yield_pct >= 90 else "YIELD ALERT"
        
        print(f"Batch {batch:02d}: Yield={first_pass_yield_pct:.1f}% | Temp={reflow_temp:.1f}°C | Status={status}")
    print("Simulation complete.")

simulate_production_line()
