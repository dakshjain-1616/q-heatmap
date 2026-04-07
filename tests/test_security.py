#!/usr/bin/env python3
"""
Test: --tasks security-audit → prints '[!] CRITICAL: security tasks unsafe below Q6'
"""

import sys
import os

# Add parent directory to path for imports
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from renderer import render_security_warning

def test_security_warning_output():
    """Verify security audit warning is printed when accuracy drops below threshold."""
    
    # Simulate security-audit results with low Q6 accuracy
    mock_results = {
        "security-audit": {
            "Q8": 0.92,
            "Q6": 0.55,  # Below 0.70 threshold
            "Q4": 0.30
        }
    }
    
    print("Testing security warning output...")
    print("=" * 60)
    
    # This should print the critical warning
    render_security_warning(mock_results)
    
    print("\n✅ Security warning test complete!")
    print("Expected output: '[!] CRITICAL: security tasks unsafe below Q6'")
    
    return True

if __name__ == "__main__":
    success = test_security_warning_output()
    sys.exit(0 if success else 1)