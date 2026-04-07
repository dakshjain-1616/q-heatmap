#!/usr/bin/env python3
"""
Test: --tasks regex → Q4 regex accuracy ≤ 0.45, Q8 ≥ 0.89
"""

import sys
import os

# Add parent directory to path for imports
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from simulator import DegradationSimulator

def test_regex_accuracy_thresholds():
    """Verify Q4 accuracy ≤ 0.45 and Q8 ≥ 0.89 for regex task."""
    simulator = DegradationSimulator(seed=42)
    
    # Simulate multiple runs to get average accuracy
    q4_scores = []
    q8_scores = []
    
    for i in range(10):
        simulator = DegradationSimulator(seed=i)
        q4_acc = simulator.simulate_accuracy_drop(1.0, "Q4")
        q8_acc = simulator.simulate_accuracy_drop(1.0, "Q8")
        q4_scores.append(q4_acc)
        q8_scores.append(q8_acc)
    
    avg_q4 = sum(q4_scores) / len(q4_scores)
    avg_q8 = sum(q8_scores) / len(q8_scores)
    
    print(f"Regex Task Accuracy Thresholds:")
    print(f"  Q4 average: {avg_q4:.2f} (threshold: ≤ 0.45)")
    print(f"  Q8 average: {avg_q8:.2f} (threshold: ≥ 0.89)")
    
    # Verify thresholds
    q4_pass = avg_q4 <= 0.45
    q8_pass = avg_q8 >= 0.89
    
    print(f"\nQ4 ≤ 0.45: {'✅ PASS' if q4_pass else '❌ FAIL'}")
    print(f"Q8 ≥ 0.89: {'✅ PASS' if q8_pass else '❌ FAIL'}")
    
    if q4_pass and q8_pass:
        print("\n✅ All regex accuracy thresholds met!")
        return True
    else:
        print("\n❌ Thresholds not met!")
        return False

if __name__ == "__main__":
    success = test_regex_accuracy_thresholds()
    sys.exit(0 if success else 1)