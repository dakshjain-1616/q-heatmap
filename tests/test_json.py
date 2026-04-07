#!/usr/bin/env python3
"""
Test: --tasks json → JSON-parse success drops at ~6% for Q4
"""

import sys
import os
import json

# Add parent directory to path for imports
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from simulator import DegradationSimulator

def test_json_parse_degradation():
    """Verify JSON parsing success rate drops appropriately at Q4."""
    simulator = DegradationSimulator(seed=42)
    
    # Test JSON parsing with perturbed outputs
    valid_json = '{"id": 1, "name": "test", "email": "test@example.com", "preferences": {"theme": "dark", "notifications": true}}'
    expected_keys = ["id", "name", "email", "preferences"]
    
    # Run multiple simulations
    total_runs = 50
    q4_successes = 0
    q8_successes = 0
    
    for i in range(total_runs):
        simulator = DegradationSimulator(seed=i)
        
        # Q4 perturbation
        perturbed_q4 = simulator.perturb_output(valid_json, "Q4")
        try:
            parsed = json.loads(perturbed_q4)
            if isinstance(parsed, dict) and all(k in parsed for k in expected_keys):
                q4_successes += 1
        except (json.JSONDecodeError, TypeError):
            pass
        
        # Q8 perturbation
        perturbed_q8 = simulator.perturb_output(valid_json, "Q8")
        try:
            parsed = json.loads(perturbed_q8)
            if isinstance(parsed, dict) and all(k in parsed for k in expected_keys):
                q8_successes += 1
        except (json.JSONDecodeError, TypeError):
            pass
    
    q4_success_rate = q4_successes / total_runs
    q8_success_rate = q8_successes / total_runs
    
    # Expected: Q4 drops to ~6% (around 0.06), Q8 stays high
    print(f"JSON Parse Success Rates:")
    print(f"  Q4: {q4_success_rate:.2f} ({q4_successes}/{total_runs} successful)")
    print(f"  Q8: {q8_success_rate:.2f} ({q8_successes}/{total_runs} successful)")
    print(f"  Drop: {(q8_success_rate - q4_success_rate):.2f}")
    
    # Verify Q4 is around 6% (allowing some variance: 0.0-0.15)
    q4_acceptable = 0.0 <= q4_success_rate <= 0.15
    
    print(f"\nQ4 ~6% (0.0-0.15 range): {'✅ PASS' if q4_acceptable else '❌ FAIL'}")
    
    if q4_acceptable:
        print("\n✅ JSON degradation test passed!")
        return True
    else:
        print("\n❌ JSON degradation test failed!")
        return False

if __name__ == "__main__":
    success = test_json_parse_degradation()
    sys.exit(0 if success else 1)